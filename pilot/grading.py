"""Capture declared deliverables, grade their saved bytes, and replay verifier controls."""

import hashlib
import json
import os
import shutil
import stat
import tempfile
from pathlib import Path

from isolation import execute
from profiles import profile_dir, read, sha
from workload.grade_control import grade as grade_control

MAX_FILE = 1024 * 1024
MAX_TESTS = 100


def save(path, data, *, replace=False):
    """Publish complete records atomically. Immutable records have one writer."""
    with tempfile.NamedTemporaryFile('w', dir=path.parent, encoding='utf-8', delete=False) as out:
        temporary = Path(out.name)
        json.dump(data, out, indent=2)
        out.write('\n')
    try:
        if replace:
            os.replace(temporary, path)
        else:
            os.link(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def identity(row):
    return {key: row[key] for key in ('batch_id', 'profile', 'case', 'id')}


def _regular(root, rel):
    """Avoid links in the file and every ancestor below the trusted root."""
    path = Path(rel)
    if path.is_absolute() or '..' in path.parts:
        raise ValueError(f'Invalid artifact path: {rel}')
    current = root
    for part in path.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError(f'Symbolic link in submitted path: {rel}')
    info = current.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError(f'Expected a regular, unlinked file: {rel}')
    if info.st_size > MAX_FILE:
        raise OSError(f'File exceeds the capture limit of {MAX_FILE} bytes: {rel}')
    return current


def skill_hashes(workspace):
    root = workspace / '.agents' / 'skills'
    if any(p.is_symlink() for p in (workspace / '.agents', root)):
        raise ValueError('Participant skill catalog contains a symbolic link')
    files = {}
    for path in root.rglob('*'):
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError('Participant skill catalog contains a nonregular entry')
        if path.is_file():
            rel = str(path.relative_to(workspace))
            files[rel] = sha(_regular(workspace, rel))
    return files


def capture(directory, workspace, row, expected_skills, completion):
    dest = directory / 'submission'
    dest.mkdir()
    record = dict(identity(row), completion=completion, artifact=row['artifact'], files=[], state='captured',
                  expected_skills=expected_skills)
    try:
        record['final_skills'] = skill_hashes(workspace)
        if record['final_skills'] != expected_skills:
            record.update(state='invalid', reason='Installed skill or mapping files changed')
    except (ValueError, OSError) as exc:
        record.update(state='unknown', reason=str(exc))

    def copy_artifact(root, rel):
        source = _regular(root, rel)
        saved = dest / rel
        saved.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, saved)
        record['files'].append(dict(path=rel, sha256=sha(saved), bytes=saved.stat().st_size))

    # Capture the deliverable even if a separate skill or test artifact is unavailable.
    try:
        copy_artifact(directory if row['group'] == 'control' else workspace, row['artifact'])
    except FileNotFoundError:
        pass
    except ValueError as exc:
        record.update(state='invalid', reason=str(exc))
    except OSError as exc:
        record.update(state='unknown', reason=str(exc))
    if row['profile'] == 'test-driven-development' and row['group'] != 'control':
        warnings = []
        tests = workspace / 'tests'
        paths = list(workspace.glob('test*.py'))
        if tests.is_symlink():
            warnings.append('Skipped linked participant tests directory')
        else:
            paths.extend(tests.rglob('*.py'))
        if len(paths) > MAX_TESTS:
            warnings.append(f'Participant test capture limited to {MAX_TESTS} files')
        for path in sorted(paths)[:MAX_TESTS]:
            try:
                copy_artifact(workspace, str(path.relative_to(workspace)))
            except (ValueError, OSError) as exc:
                warnings.append(str(exc))
        if warnings:
            record['test_capture_warnings'] = warnings
    save(directory / 'capture.json', record)
    return record


def verified_capture(directory, row):
    record = read(directory / 'capture.json')
    if any(record.get(k) != v for k, v in identity(row).items()) or record['artifact'] != row['artifact']:
        raise ValueError('Capture belongs to another request')
    root = directory / 'submission'
    files = {f['path']: f['sha256'] for f in record['files']}
    if root.is_symlink() or not root.is_dir():
        raise ValueError('Missing capture directory')
    for rel, digest in files.items():
        if sha(_regular(root, rel)) != digest:
            raise ValueError(f'Captured file changed: {rel}')
    if {str(p.relative_to(root)) for p in root.rglob('*') if not p.is_dir() or p.is_symlink()} != files.keys():
        raise ValueError('Captured file set changed')
    return record


def grade_saved(directory, row, case, signatures, executor=execute):
    record = dict(verdict='unverified', reason='Missing capture', checks=[])
    digest = None
    try:
        cap = verified_capture(directory, row)
        digest = fingerprint(cap)
        completion = cap['completion']
        if completion != 'completed':
            record.update(verdict='fail' if completion == 'participant-error' else 'unverified', reason=completion)
        elif cap['state'] != 'captured':
            record.update(verdict='fail' if cap['state'] == 'invalid' else 'unverified', reason=cap['reason'])
        elif row['artifact'] not in {f['path'] for f in cap['files']}:
            record.update(verdict='fail', reason='Required deliverable missing after completed participant request')
        else:
            submitted = directory / 'submission' / row['artifact']
            if row['group'] == 'control':
                record = grade_control(submitted, case)
            else:
                if row['profile'] == 'test-driven-development':
                    from workload.grade_python import grade
                else:
                    from workload.grade_typescript import grade
                with tempfile.TemporaryDirectory(prefix='pilot-grade-') as scratch:
                    record = grade(case, submitted, Path(scratch), executor)
            if record['verdict'] == 'pass':
                checks = record['checks']
                if (sorted(c['id'] for c in checks) != sorted(row['checks']) or
                        any(c['status'] != 'pass' for c in checks)):
                    record.update(verdict='unverified', reason='Required check inventory was incomplete')
    except (OSError, ValueError, KeyError) as exc:
        record.update(verdict='unverified', reason=str(exc))
    record.update(identity(row), capture_hash=digest, grader_signature=fingerprint(signatures),
                  grade_schema=1)
    save(directory / 'grade.json', record, replace=True)
    return record


def load_grade(directory, row, signatures):
    cap = {}
    try:
        cap = verified_capture(directory, row)
        grade = read(directory / 'grade.json')
        if (any(grade.get(k) != v for k, v in identity(row).items())
                or grade['capture_hash'] != fingerprint(cap) or grade['grader_signature'] != fingerprint(signatures)):
            raise ValueError('Grade does not match the saved attempt, grader or submitted bytes')
        if grade['verdict'] not in ('pass', 'fail', 'unverified'):
            raise ValueError('Unknown grader verdict')
        if grade['verdict'] == 'pass' and (cap['completion'] != 'completed' or cap['state'] != 'captured'
                or sorted((c['id'], c['status']) for c in grade['checks']) != sorted((k, 'pass') for k in row['checks'])):
            raise ValueError('Incomplete acceptance evidence')
        return cap, grade
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return cap, dict(verdict='unverified', reason=str(exc), checks=[])


def self_checks(batch, plan, cases):
    profile = plan['manifest']['profile']
    base = profile_dir(profile)
    directory = batch / 'preparation'
    results = []
    # Each invocation reruns the controls. Publish the evidence together after it completes.
    with tempfile.TemporaryDirectory(dir=directory, prefix='.checking-') as temp:
        evidence_dir = Path(temp)
        for index, case in enumerate(cases.values()):
            starter = dict(kind='starter', name='unchanged-starter', path=case['starter'] + '/' + case['artifact'])
            controls = [starter, *case['controls']]
            if index == 0:
                reference = next(c for c in controls if c['kind'] == 'reference')
                controls.append(dict(reference, kind='infrastructure', name='unavailable-verifier'))
            for control in controls:
                kind, name = control['kind'], control['name']
                row = dict(id=f"{case['id']}-{name}", batch_id=plan['batch_id'], case=case['id'],
                           profile=profile, group=profile, artifact=case['artifact'], checks=case['checks'])
                dest = evidence_dir / row['id']
                dest.mkdir()
                with tempfile.TemporaryDirectory(prefix='pilot-control-') as workspace:
                    workspace = Path(workspace)
                    artifact = workspace / row['artifact']
                    artifact.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(base / control['path'], artifact)
                    cap = capture(dest, workspace, row, {}, 'completed')
                def unavailable(command, cwd):
                    return dict(command=list(map(str, command)), status='infrastructure-error', exit_code=None,
                                stdout='', stderr='Verifier unavailable (self-check)')
                grade = grade_saved(dest, row, case, plan['signatures'], unavailable if kind == 'infrastructure' else execute)
                expected = {'reference': 'pass', 'alternative': 'pass', 'infrastructure': 'unverified'}.get(kind, 'fail')
                check = control.get('check')
                rejected = next((c for c in grade['checks'] if c['id'] == check and c['status'] == 'fail'
                                 and (profile != 'test-driven-development' or c.get('source') == 'acceptance-assertion')), {})
                matched = grade['verdict'] == expected and (kind != 'mutant' or bool(rejected))
                results.append(dict(case=case['id'], kind=kind, name=name, artifact=control['path'],
                                    sha256=cap['files'][0]['sha256'], expected=expected, actual=grade['verdict'],
                                    check=check, diagnostic=rejected.get('diagnostic') or grade['reason'], matched=matched,
                                    grade=grade, capture=cap))
        # A self-check can be replayed from its pinned control file and the grade/capture record.
        save(directory / 'self-checks.json', dict(profile=profile, signatures=plan['signatures'], results=results),
             replace=True)
    failures = [r for r in results if not r['matched']]
    print(f'{len(results)-len(failures)}/{len(results)} verifier controls matched for {profile}.')
    if failures:
        raise ValueError('Verifier proof failed: ' + ', '.join(r['case'] + '/' + r['name'] for r in failures))
