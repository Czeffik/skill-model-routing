"""Plan, run and grade the pinned Codex CLI pilot. Default to an offline preview."""

import argparse
import fcntl
import signal
import shutil
import subprocess
import sys
import tempfile
import uuid
from decimal import Decimal
from pathlib import Path

from grading import capture, grade_saved, load_grade, save, self_checks, skill_hashes
from profiles import HERE, ROOT, PROFILES, ROUTER, inputs, profile_dir, read, sha, signature
from report import summary
from review import template, verdict


def schedule(phase, winner, config, manifest, cases):
    models = config['models']
    ids = manifest['calibration' if phase == 'calibration' else 'held_out']
    repeats = config['repetitions']
    if type(repeats) is not int or repeats != len(ids):
        raise ValueError('Each case must appear once per start and condition')
    blocks = [(cases[ids[i % len(ids)]], models) for i in range(repeats)]
    arms = ('direct',)
    if phase == 'evaluation':
        if winner not in models:
            raise ValueError('Evaluation requires a tested recommendation')
        arms = ('ordinary', 'C-present', 'C-absent')
        other = next(model for model in models if model != winner)
        blocks.extend((case, [winner if i % 2 == 0 else other])
                      for i, case in enumerate(config['controls']))

    rows = []
    for block, (case, starts) in enumerate(blocks):
        # Rotate both the first model and the first condition across repetitions.
        # Each sweep visits every participating start before the next condition.
        offset = block % len(starts)
        order = list(enumerate(starts))
        for sweep in range(len(arms)):
            for position, model in order[offset:] + order[:offset]:
                step = -sweep if block % 2 else sweep
                arm = arms[(step + block + position) % len(arms)]
                if arm == 'ordinary':
                    arm = 'B' if model == winner else 'A'
                profile = manifest['profile']
                target = profile if 'id' in case else None
                starter = case.get('starter')
                artifact = case.get('artifact', 'answer.txt')
                source = (profile_dir(profile) / starter / artifact).read_text() if starter else None
                rows.append({
                    'id': f'{phase[:3]}-{len(rows) + 1:02}', 'phase': phase, 'arm': arm,
                    'profile': profile, 'split': case.get('split', 'control'), 'case': case['name'],
                    'repeat': block + 1 if target else 1, 'group': profile if target else 'control',
                    'artifact': artifact, 'starter': starter, 'starter_source': source,
                    'grader': ('Python unittest' if artifact == 'solution.py' else 'TypeScript 5.9.3 strict assertions')
                              if target else 'Complete answer parser',
                    'checks': case.get('checks', ['exact-answer']), 'function': case.get('function'),
                    'expected_skill': target, 'model': model, 'effort': config['effort'],
                    'recommended': None if arm == 'C-absent' else winner,
                    'prompt': case['prompt'],
                    'message': ('$' + profile + '\n\n' if phase == 'calibration' else '') + case['prompt'],
                })
    return rows


def prompt(row):
    if 'message' in row:
        return row['message']
    if row['phase'] == 'calibration':
        return '$' + row['expected_skill'] + '\n\n' + row['prompt']
    return row['prompt']


def preview(rows):
    print(f'# Planned top-level requests: {len(rows)}\n')
    print('Each ID is one new session. Children and retries belong to that ID.\n')
    print('## Exact user messages\n')
    for case, message in dict((row['case'], prompt(row)) for row in rows).items():
        print(f'{case}\n\n```text\n{message}\n```\n')
    print('## Evidence expected for each attempted ID\n')
    print('`plan.json` pins the inputs and expected route. `answer.txt` records the final message. `capture.json` and `grade.json` support the task grade. '
          '`trace.jsonl`, `stderr.txt`, linked rollouts and `evidence.json` support skill order, spawn arguments, '
          'observed configurations, elapsed seconds, per-response input size, cache reuse and whole-team USD. '
          'Unavailable observations remain unknown.\n')
    print(summary([dict(row, task='planned', route='planned') for row in rows]), end='', flush=True)


def setup_workspace(workspace, row, manifest):
    profile = manifest['profile']
    skills = workspace / '.agents/skills'
    shutil.copytree(ROOT / manifest['root'] / manifest['skill_dir'], skills / profile)
    if row['starter']:
        shutil.copytree(profile_dir(profile) / row['starter'], workspace, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        if profile == 'typescript-advanced-types':
            from workload.grade_typescript import install_workspace
            install_workspace(workspace)
        else:
            (workspace / 'tests').mkdir(exist_ok=True)
    if row['arm'].startswith('C-'):
        router = skills / ROUTER
        shutil.copytree(ROOT / 'skills' / ROUTER, router)
        references = router / 'references'
        references.mkdir(exist_ok=True)
        recommendations = {}
        if row['recommended'] is not None:
            recommendations[profile] = {'profile': profile, 'revision': manifest['revision'],
                                        'model': row['recommended'], 'reasoning_effort': row['effort']}
        save(references / 'recommendations.json', {
            'tool': 'codex-cli', 'current': {'model': row['model'], 'reasoning_effort': row['effort']},
            'recommendations': recommendations,
        })


def collect(stage):
    plan = read(stage / 'plan.json')
    rows = []
    for item in plan['attempts']:
        directory = stage / item['id']
        row = dict(item, task='planned', route='planned')
        if directory.exists():
            evidence = read(directory / 'evidence.json') if (directory / 'evidence.json').exists() else {}
            review = read(directory / 'review.json') if (directory / 'review.json').exists() else {}
            if (review.get('attempt_id') != item['id'] or
                    ('batch_id' in item and (review.get('batch_id'), review.get('profile')) !=
                     (item['batch_id'], item['profile']))):
                review = {}
            if 'artifact' in item:
                cap, grade = load_grade(directory, item, plan['signatures'])
                row.update(capture=cap, grade=grade)
                if cap and cap['completion'] != completion_status(evidence):
                    grade = row['grade'] = dict(grade, verdict='unverified', reason='Client completion disagrees with capture')
                row['task'], row['route'] = verdict(item, [], review, evidence, grade)
                exposure = review.get('grader_exposure') or {}
                if exposure.get('value') is True and str(exposure.get('evidence') or '').strip():
                    row['exposure'] = exposure
                if item['profile'] == 'test-driven-development' and item['group'] != 'control':
                    from tdd import observe
                    row['tdd'] = observe(directory, item, review, evidence)
            else:
                row['task'], row['route'] = verdict(item, item['expectations'], review, evidence)
                answer = directory / 'answer.txt'
                if row['task'] == 'pass' and (not answer.is_file() or not answer.read_text().strip()):
                    row['task'] = 'unverified'
            row['observations'] = {'evidence': evidence, 'routing': review.get('routing', {})}
            row.update({key: evidence.get(key) for key in ('elapsed_seconds', 'tokens', 'cost_usd', 'client_version',
                                                          'cache_hit', 'peak_input_tokens', 'cost_no_cache_usd')})
        rows.append(row)
    return rows


def decision(stage):
    plan = read(stage / 'plan.json')
    rows = collect(stage)
    if any(row['task'] in ('planned', 'unverified') or row['route'] != 'hit' or
           row['client_version'] != plan['client_version'] for row in rows):
        raise ValueError('Calibration incomplete: verify every answer, direct skill use and client configuration')
    candidates = []
    for model in plan['config']['models']:
        trials = [row for row in rows if row['model'] == model]
        if len(trials) == 3 and all(row['task'] == 'pass' for row in trials):
            if any(row['cost_usd'] is None for row in trials):
                raise ValueError(f'Cannot rank {model}: missing whole-attempt cost')
            candidates.append((sum(Decimal(row['cost_usd']) for row in trials) / len(trials), model))
    if not candidates:
        raise ValueError('No recommendation: no tested configuration passed every calibration attempt')
    mean, model = min(candidates)
    sources = [stage / 'plan.json']
    for row in rows:
        directory = stage / row['id']
        sources.extend(directory / name for name in ('review.json', 'evidence.json'))
        sources.extend(p for p in (directory / 'answer.txt', directory / 'trace.jsonl') if p.is_file())
        sources.extend(sorted((directory / 'rollouts').glob('*.jsonl')))
        sources.extend(directory / name for name in ('capture.json', 'grade.json'))
        sources.extend(p for p in sorted((directory / 'submission').rglob('*')) if p.is_file())
    return {'model': model, 'effort': plan['config']['effort'], 'mean_usd_per_pass': str(mean),
            'tool': plan['config']['tool'], 'client_version': plan['client_version'],
            'profile': plan['manifest']['profile'], 'revision': plan['manifest']['revision'],
            'signatures': plan['signatures'], 'inputs': {str(p.relative_to(stage.parent)): sha(p) for p in sources}}


def verify_calibration(batch, config, manifest, cases):
    stage = batch / 'calibration'
    plan = read(stage / 'plan.json')
    expected = build_plan('calibration', batch_identity(batch, manifest['profile']), config, manifest, cases,
                          version=plan['client_version'])
    if plan != expected:
        raise ValueError('Protocol, profile or inputs changed since calibration. Use a new batch for this version.')
    return decision(stage)


def immutable(path, data):
    try:
        save(path, data)
    except FileExistsError:
        if data != read(path):
            raise ValueError(f'A different record already exists: {path}')


def batch_identity(batch, profile, create=False):
    path = batch / 'batch.json'
    if create:
        batch.mkdir(parents=True, exist_ok=True)
        try:
            save(path, {'profile': profile, 'batch_id': uuid.uuid4().hex})
        except FileExistsError:
            pass
    record = read(path)
    if record['profile'] != profile:
        raise ValueError('Batch belongs to a different profile')
    return record['batch_id']


def build_plan(phase, batch_id, config, manifest, cases, version=None, frozen=None, hypothetical=None):
    rows = []
    if phase in ('preparation', 'calibration'):
        rows.extend(schedule('calibration', None, config, manifest, cases))
    if phase in ('preparation', 'evaluation'):
        rows.extend(schedule('evaluation', hypothetical or frozen['model'], config, manifest, cases))
    return dict(batch_id=batch_id, phase=phase, config=config, manifest=manifest, signatures=signature(manifest),
                client_version=version, recommendation=frozen, hypothetical_winner=hypothetical,
                attempts=[dict(r, batch_id=batch_id) for r in rows])


def completion_status(evidence):
    if evidence.get('completion'):
        return evidence['completion']
    code = evidence.get('exit_code')
    return 'completed' if code == 0 else 'participant-error' if code is not None else 'interrupted'


def launch(stage, plan, cases):
    from codex_client import run_codex
    stage.mkdir(exist_ok=True, parents=True)
    immutable(stage / 'plan.json', plan)
    config, manifest = plan['config'], plan['manifest']
    pending = []
    for row in plan['attempts']:
        directory = stage / row['id']
        if not directory.exists():
            pending.append(row)
        elif (directory / 'grade.json').is_file():
            cap, grade = load_grade(directory, row, plan['signatures'])
            if not cap or 'grader_signature' not in grade:
                raise ValueError(f"Saved grade or submission changed for {row['id']}: {grade['reason']}")
    print(f'Launching {len(pending)} previously unstarted requests. Raw evidence: {stage}', flush=True)
    for row in pending:
        with tempfile.TemporaryDirectory(prefix='coding-task-') as scratch:
            workspace = Path(scratch)
            setup_workspace(workspace, row, manifest)
            initial = skill_hashes(workspace)
            directory = stage / row['id']
            try:
                directory.mkdir()
            except FileExistsError:
                continue
            save(directory / 'review.json', template(row, []))
            print(f"Starting {row['id']}  {row['case']}  {row['arm']}  {row['model']}", flush=True)
            evidence = {}
            try:
                evidence = run_codex(directory, workspace, prompt(row), row['model'], row['effort'], config['prices'],
                                     client_version=plan['client_version'])
            except Exception as exc:
                if not (directory / 'evidence.json').exists():
                    evidence = dict(completion='infrastructure-error', exit_code=None, client_version=plan['client_version'],
                                    client_error=str(exc))
                    save(directory / 'evidence.json', evidence)
                raise
            finally:
                if (directory / 'evidence.json').is_file():
                    evidence = read(directory / 'evidence.json')
                capture(directory, workspace, row, initial, completion_status(evidence))
                grade_saved(directory, row, cases[row['case']], plan['signatures'])
    print(summary(collect(stage)), end='')


def regrade(batch, profile, attempt, config, manifest, cases, all_cases):
    batch_id = batch_identity(batch, profile)
    for stage in ('calibration', 'evaluation'):
        path = batch / stage / 'plan.json'
        if not path.is_file():
            continue
        plan = read(path)
        row = next((r for r in plan['attempts'] if r['id'] == attempt), None)
        if row:
            if stage == 'calibration' and (batch / 'recommendation.json').exists():
                raise ValueError('Calibration grades are frozen')
            if plan != build_plan(stage, batch_id, config, manifest, cases, plan['client_version'], plan['recommendation']):
                raise ValueError('Cannot regrade with changed inputs')
            directory = path.parent / row['id']
            if not (directory / 'capture.json').is_file():
                raise ValueError('No saved capture for this attempt')
            print(grade_saved(directory, row, all_cases[row['case']], plan['signatures'])['verdict'])
            return
    raise ValueError('Unknown attempt in this batch')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command')
    for name in ('plan', 'verify-evals', 'calibrate', 'freeze', 'evaluate', 'regrade', 'report'):
        cmd = commands.add_parser(name)
        cmd.add_argument('--batch', type=Path, required=name != 'plan')
        if name != 'report':
            cmd.add_argument('--profile', choices=PROFILES, required=True)
        if name == 'plan':
            cmd.add_argument('--if-winner', help='conditional evaluation preview only')
        if name in ('calibrate', 'evaluate'):
            cmd.add_argument('--live', action='store_true', help='execute the displayed stage')
        if name == 'regrade':
            cmd.add_argument('--attempt', required=True, help='saved attempt ID in this batch')
    args = parser.parse_args()
    if args.command is None:
        print('Offline coding pilots. Preview either profile with:')
        for profile in PROFILES:
            print(f'  python3 pilot/run.py plan --profile {profile}')
        return
    batch = args.batch.resolve() if args.batch else None
    if args.command == 'report':
        from report import markdown
        print(markdown(batch))
        return
    profile = args.profile
    config, manifest, cases = inputs(profile)
    if batch and (batch / 'batch.json').exists():
        batch_identity(batch, profile)
    if batch and not (batch / 'batch.json').exists() and any(
            (batch / path).exists() for path in ('calibration/plan.json', 'evaluation/plan.json', 'recommendation.json')):
        raise ValueError('Use a new batch for a coding profile')
    if args.command == 'plan':
        winner = args.if_winner or config['models'][-1]
        print(f'Offline preview. Evaluation assumes {winner} qualifies and wins. '
              'If none qualifies, this profile stops after calibration.\n')
        rows = schedule('calibration', None, config, manifest, cases) + schedule('evaluation', winner, config, manifest, cases)
        if batch:
            batch_id = batch_identity(batch, profile, create=True)
            directory = batch / 'preparation'
            directory.mkdir(exist_ok=True)
            plan = build_plan('preparation', batch_id, config, manifest, cases, hypothetical=winner)
            save(directory / 'plan.json', plan, replace=True)
        preview(rows)
        return
    if args.command == 'verify-evals':
        batch_id = batch_identity(batch, profile)
        plan = read(batch / 'preparation/plan.json')
        if build_plan('preparation', batch_id, config, manifest, cases, hypothetical=plan['hypothetical_winner']) != plan:
            raise ValueError('Preparation inputs changed. Refresh the offline plan before verifying.')
        self_checks(batch, plan, cases)
        return
    all_cases = {**cases, **{c['name']: c for c in config['controls']}}
    if args.command == 'regrade':
        with (batch / 'batch.json').open() as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            regrade(batch, profile, args.attempt, config, manifest, cases, all_cases)
        return
    frozen = None
    freeze_file = batch / 'recommendation.json'
    if args.command in ('freeze', 'evaluate') or freeze_file.exists():
        # A regrade and a freeze cannot publish different snapshots of one calibration.
        with (batch / 'batch.json').open() as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            frozen = verify_calibration(batch, config, manifest, cases)
            if args.command == 'freeze':
                immutable(freeze_file, frozen)
                print(f"Frozen {frozen['model']} at {frozen['effort']} effort in {freeze_file}")
                return
            if not freeze_file.is_file() or read(freeze_file) != frozen:
                raise ValueError('Calibration evidence differs from the frozen recommendation')
    phase = 'calibration' if args.command == 'calibrate' else 'evaluation'
    stage = batch / phase
    winner = frozen['model'] if phase == 'evaluation' else None
    rows = schedule(phase, winner, config, manifest, cases)
    preview([row for row in rows if not (stage / row['id']).exists()])
    if args.live:
        from codex_client import preflight
        batch_id = batch_identity(batch, profile, create=True)
        version = preflight()
        if frozen and version != frozen['client_version']:
            raise ValueError('Codex CLI version differs from calibration')
        plan = build_plan(phase, batch_id, config, manifest, cases, version, frozen if phase == 'evaluation' else None)
        launch(stage, plan, all_cases)
    else:
        print('Preview only. Add --live to launch this stage.')


if __name__ == '__main__':
    def terminate(signum, frame):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, terminate)
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f'Pilot: {exc}')
