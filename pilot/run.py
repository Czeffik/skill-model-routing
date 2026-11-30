"""Plan, run and grade the pinned Codex CLI pilot. Default to an offline preview."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from report import summary
from review import template, verdict

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ROUTER = 'check-model-recommendations'
TARGET = 'redis-core'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, data):
    # Publish a complete new artifact once, including across simultaneous launches.
    with tempfile.NamedTemporaryFile('w', dir=path.parent, encoding='utf-8', delete=False) as out:
        temporary = Path(out.name)
        json.dump(data, out, indent=2)
        out.write('\n')
    try:
        os.link(temporary, path)
    finally:
        temporary.unlink()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs():
    config = read(HERE / 'config.json')
    manifest = read(HERE / 'workload/redis-core.json')
    upstream = ROOT / manifest['root']
    for name, digest in manifest['sha256'].items():
        if sha(upstream / name) != digest:
            raise ValueError(f'Pinned upstream file changed: {name}')
    skill = upstream / manifest['skill_dir']
    actual = {p.relative_to(upstream).as_posix() for p in skill.rglob('*') if p.is_file()}
    pinned = {p for p in manifest['sha256'] if p.startswith(manifest['skill_dir'] + '/')}
    if actual != pinned:
        raise ValueError('The installed skill would differ from the pinned file set')
    cases = {item['id']: item for item in read(upstream / manifest['evals_file'])['evals']}
    return config, manifest, cases


def schedule(phase, winner, config, manifest, cases):
    models = config['models']
    ids = manifest['calibration' if phase == 'calibration' else 'held_out']
    repeats = config['repetitions']
    if type(repeats) is not int or repeats < len(ids):
        raise ValueError('Set repetitions high enough to cover every case in the split')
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
                target = TARGET if 'id' in case else None
                rows.append({
                    'id': f'{phase[:3]}-{len(rows) + 1:02}', 'phase': phase, 'arm': arm,
                    'case': case['name'], 'repeat': block + 1 if target else 1, 'group': 'redis' if target else 'control',
                    'expected_skill': target, 'model': model, 'effort': config['effort'],
                    'recommended': None if arm == 'C-absent' else winner,
                    'prompt': case['prompt'], 'expectations': case['expectations'],
                })
    return rows


def prompt(row):
    if row['phase'] == 'calibration':
        return '$redis-core\n\n' + row['prompt']
    return row['prompt']


def preview(rows):
    print(f'# Planned top-level requests: {len(rows)}\n')
    print('Each ID is one new session. Children and retries belong to that ID.\n')
    print('## Exact user messages\n')
    for case, message in dict((row['case'], prompt(row)) for row in rows).items():
        print(f'{case}\n\n```text\n{message}\n```\n')
    print('## Evidence expected for each attempted ID\n')
    print('`plan.json` pins the inputs and expected route. `answer.txt` and `review.json` support the task grade. '
          '`trace.jsonl`, `stderr.txt`, linked rollouts and `evidence.json` support skill order, spawn arguments, '
          'observed configurations, elapsed seconds, per-response input size, cache reuse and whole-team USD. '
          'Unavailable observations remain unknown.\n')
    print(summary([dict(row, task='planned', route='planned') for row in rows]), end='', flush=True)


def signature():
    paths = ['PROTOCOL.md', 'pilot/config.json', 'pilot/workload/redis-core.json',
             f'skills/{ROUTER}/SKILL.md', 'pilot/run.py', 'pilot/review.py', 'pilot/codex_client.py']
    return {path: sha(ROOT / path) for path in paths}


def setup_workspace(workspace, row, manifest):
    skills = workspace / '.agents/skills'
    shutil.copytree(ROOT / manifest['root'] / manifest['skill_dir'], skills / TARGET)
    if row['arm'].startswith('C-'):
        router = skills / ROUTER
        router.mkdir()
        shutil.copyfile(ROOT / 'skills' / ROUTER / 'SKILL.md', router / 'SKILL.md')
        references = router / 'references'
        references.mkdir(exist_ok=True)
        recommendations = {}
        if row['recommended'] is not None:
            recommendations[TARGET] = {'profile': manifest['profile'], 'revision': manifest['revision'],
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
        if all(row['task'] == 'pass' for row in trials):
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
    return {'model': model, 'effort': plan['config']['effort'], 'mean_usd_per_pass': str(mean),
            'tool': plan['config']['tool'], 'client_version': plan['client_version'],
            'profile': plan['manifest']['profile'], 'revision': plan['manifest']['revision'],
            'signatures': plan['signatures'], 'inputs': {str(p.relative_to(stage.parent)): sha(p) for p in sources}}


def verify_calibration(batch, config, manifest, cases):
    stage = batch / 'calibration'
    plan = read(stage / 'plan.json')
    if (plan['attempts'] != schedule('calibration', None, config, manifest, cases) or
            plan['config'] != config or plan['manifest'] != manifest or plan['signatures'] != signature()):
        raise ValueError('Protocol or inputs changed since calibration. Use a new batch for this version.')
    return decision(stage)


def launch(stage, rows, config, manifest, version, frozen=None):
    from codex_client import run_codex
    plan = {'config': config, 'manifest': manifest, 'signatures': signature(), 'client_version': version,
            'recommendation': frozen, 'attempts': rows}
    stage.mkdir(exist_ok=True, parents=True)
    plan_path = stage / 'plan.json'
    if plan_path.exists():
        if plan != read(plan_path):
            raise ValueError('A different plan already exists in this batch')
    else:
        save(plan_path, plan)
    pending = [row for row in rows if not (stage / row['id']).exists()]
    print(f'Launching {len(pending)} previously unstarted requests. Raw evidence: {stage}', flush=True)
    for row in pending:
        with tempfile.TemporaryDirectory(prefix='redis-task-') as scratch:
            workspace = Path(scratch)
            setup_workspace(workspace, row, manifest)
            directory = stage / row['id']
            directory.mkdir()  # Claim the attempt before the first potentially billable action.
            save(directory / 'review.json', template(row, row['expectations']))
            print(f"Starting {row['id']}  {row['case']}  {row['arm']}  {row['model']}", flush=True)
            run_codex(directory, workspace, prompt(row), row['model'], row['effort'], config['prices'],
                      client_version=version)
    print(summary(collect(stage)), end='')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command')
    plan = commands.add_parser('plan', help='preview without reading credentials or running Codex')
    plan.add_argument('--if-winner', help='conditional evaluation preview only')
    for name in ('calibrate', 'freeze', 'evaluate', 'report'):
        cmd = commands.add_parser(name)
        cmd.add_argument('--batch', type=Path, required=True)
        if name in ('calibrate', 'evaluate'):
            cmd.add_argument('--live', action='store_true', help='execute the displayed stage')
    args = parser.parse_args()
    if args.command == 'report':
        stages = [args.batch / p for p in ('calibration', 'evaluation') if (args.batch / p / 'plan.json').exists()]
        if not stages:
            raise ValueError('No recorded plan in this batch')
        plan = read(stages[-1] / 'plan.json')
        print(f"# {plan['manifest']['profile']} on {plan['client_version']}\n")
        print(f"Skill revision `{plan['manifest']['revision']}`. "
              f"Estimates use {plan['config']['prices']['basis']}.\n")
        if plan['recommendation']:
            selected = plan['recommendation']
            print(f"Calibration selected {selected['model']} at {selected['effort']} effort.\n")
        print(summary([row for stage in stages for row in collect(stage)]), end='')
        return
    config, manifest, cases = inputs()
    if args.command in (None, 'plan'):
        winner = getattr(args, 'if_winner', None) or config['models'][-1]
        if winner not in config['models']:
            raise ValueError('Choose a preview winner from ' + ', '.join(config['models']))
        print(f'Offline preview. Evaluation assumes {winner} qualifies and wins. '
              'If none qualifies, the experiment stops after calibration.\n')
        preview(schedule('calibration', None, config, manifest, cases) +
                schedule('evaluation', winner, config, manifest, cases))
        return
    batch = args.batch.resolve()
    frozen = None
    if args.command in ('freeze', 'evaluate'):
        frozen = verify_calibration(batch, config, manifest, cases)
        freeze_file = batch / 'recommendation.json'
        if args.command == 'freeze' and not freeze_file.exists():
            save(freeze_file, frozen)
        if read(freeze_file) != frozen:
            raise ValueError('Calibration evidence differs from the frozen recommendation')
        if args.command == 'freeze':
            print(f"Frozen {frozen['model']} at {frozen['effort']} effort in {freeze_file}")
            return
    phase = 'calibration' if args.command == 'calibrate' else 'evaluation'
    rows = schedule(phase, frozen['model'] if frozen else None, config, manifest, cases)
    stage = batch / phase
    preview([row for row in rows if not (stage / row['id']).exists()])
    if args.live:
        from codex_client import preflight
        version = preflight()
        if frozen and version != frozen['client_version']:
            raise ValueError('Codex CLI version differs from calibration')
        launch(stage, rows, config, manifest, version, frozen)
    else:
        print('Preview only. Add --live to launch this stage.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f'Pilot: {exc}')
