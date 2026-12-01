"""Load preregistered inputs and bind each batch to its complete experimental setup."""

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROFILES = ('typescript-advanced-types', 'test-driven-development')
ROUTER = 'check-model-recommendations'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def profile_dir(profile):
    if profile not in PROFILES:
        raise ValueError(f'Unknown coding profile: {profile}')
    return HERE / 'workload' / profile


def inputs(profile):
    folder = profile_dir(profile)
    manifest = read(folder / 'manifest.json')
    upstream = ROOT / manifest['root']
    entries = list(upstream.rglob('*'))
    hashes = {p.relative_to(upstream).as_posix(): sha(p) for p in entries if p.is_file() and not p.is_symlink()}
    if any(p.is_symlink() for p in entries) or hashes != manifest['sha256']:
        raise ValueError(f'Pinned upstream file set or content changed: {profile}')
    cases = read(folder / manifest['cases_file'])
    by_id = {c['id']: c for c in cases}
    for split, key in [('calibration', 'calibration'), ('held-out', 'held_out')]:
        manifest[key] = [c['id'] for c in cases if c['split'] == split]
    if (manifest['profile'] != profile or len(cases) != len(by_id) or len({c['prompt'] for c in cases}) != 6
            or len(cases) != 6 or any(len(manifest[key]) != 3 for key in ('calibration', 'held_out'))):
        raise ValueError(f'Invalid profile or case split: {profile}')
    config = read(HERE / 'config.json')
    config['controls'] = read(HERE / 'workload/controls.json')
    return config, manifest, by_id


def signature(manifest):
    profile = manifest['profile']
    paths = [ROOT / 'PROTOCOL.md', HERE / 'config.json', HERE / 'workload/controls.json',
             HERE / 'workload/grade_control.py']
    paths.extend(HERE / name for name in ('profiles.py', 'run.py', 'grading.py', 'isolation.py',
                                          'review.py', 'codex_client.py'))
    router = ROOT / 'skills' / ROUTER
    for p in router.rglob('*'):
        if p.is_symlink() or not (p.is_file() or p.is_dir()):
            raise ValueError(f'Unexpected nonregular router entry: {p}')
        if p.is_file():
            paths.append(p)
    paths.extend(ROOT / manifest['root'] / rel for rel in manifest['sha256'])
    for directory, subdirs, names in os.walk(profile_dir(profile)):
        subdirs[:] = [d for d in subdirs if d not in ('node_modules', '__pycache__')]
        paths.extend(Path(directory) / n for n in names if n != '.DS_Store' and not n.endswith('.pyc'))
    if profile == 'typescript-advanced-types':
        from workload.grade_typescript import toolchain_signature
        paths.append(HERE / 'workload/grade_typescript.py')
        node = shutil.which('node')
        if not node:
            raise ValueError('Node.js is required for the pinned TypeScript compiler')
        toolchain = {'compiler_sha256': toolchain_signature(), 'node_sha256': sha(Path(node)),
                     'node_version': subprocess.check_output([node, '--version'], text=True).strip()}
    else:
        from workload.grade_python import toolchain as python_toolchain
        paths.extend([HERE / 'workload/grade_python.py', HERE / 'tdd.py'])
        toolchain = python_toolchain()
    return {'files': {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(paths)}, 'toolchain': toolchain}
