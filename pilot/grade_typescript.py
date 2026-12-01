"""Compile one captured export against the profile's pinned, offline assertion suite."""

import hashlib
import json
import re
import shutil
from pathlib import Path


PROFILE = Path(__file__).resolve().parent / 'workload/typescript-advanced-types'
TOOLCHAIN = PROFILE / 'toolchain'
COMPILER = TOOLCHAIN / 'node_modules/typescript'
VERSION = '5.9.3'
MARKER = re.compile(r'// check: ([\w-]+)(?: rejects (TS\d+))?$')
DIAGNOSTIC = re.compile(r'^(.+)\((\d+),\d+\): error (TS\d+): (.*)$')
TYPE_MISMATCHES = {'TS2322', 'TS2339', 'TS2344', 'TS2353', 'TS2540', 'TS2739', 'TS2741', 'TS18046'}
MISSING_EXPORT = {'TS2305', 'TS2306', 'TS2459', 'TS2614', 'TS2724'}


def toolchain_signature():
    """Check all distributed files, including the default libraries loaded by tsc."""
    digest = hashlib.sha256()
    if not COMPILER.is_dir() or COMPILER.is_symlink():
        raise ValueError(f'TypeScript {VERSION} is unavailable. Run npm ci in {TOOLCHAIN}')
    for path in sorted(COMPILER.rglob('*')):
        if path.is_symlink():
            raise ValueError(f'Unexpected symlink in the compiler distribution: {path}')
        if path.is_file():
            digest.update(path.relative_to(COMPILER).as_posix().encode() + b'\0')
            digest.update(hashlib.sha256(path.read_bytes()).digest())
    if digest.hexdigest() != (TOOLCHAIN / 'compiler.sha256').read_text().strip():
        raise ValueError(f'TypeScript package differs from the locked {VERSION} distribution')
    return digest.hexdigest()


def install_workspace(workspace):
    """Supply the participant with a private compiler copy and the public options."""
    toolchain_signature()
    for name in ('package.json', 'package-lock.json', 'tsconfig.json'):
        shutil.copyfile(TOOLCHAIN / name, workspace / name)
    shutil.copytree(COMPILER, workspace / 'node_modules/typescript')


def _suite(case):
    lines = (PROFILE / case['assertions']).read_text().splitlines()
    markers = {}
    for number, line in enumerate(lines, start=1):
        marker = MARKER.search(line)
        if marker:
            if not line.partition('// check:')[0].strip().endswith(';'):
                raise ValueError(f'No assertion on marked line {number}')
            markers[number] = marker.groups()
    if not markers or [name for name, _ in markers.values()] != case['checks']:
        raise ValueError('Assertion file differs from its declared check list')
    if not any(code for _, code in markers.values()):
        raise ValueError('Missing expected negative assertion')
    return lines, markers


def _check_results(compilation, markers):
    """Match expected negative diagnostics on their exact assertion lines."""
    mismatches = {}
    rejected = {}
    invalid = []
    unexpected = []
    diagnostics = [line for line in compilation['stdout'].splitlines() if 'error TS' in line]
    if compilation['status'] != 'completed':
        return 'unverified', 'Verifier ' + compilation['status'], []
    if compilation['exit_code'] not in (0, 1, 2) or bool(diagnostics) != bool(compilation['exit_code']):
        return 'unverified', 'Compiler failed without a complete diagnostic result', []
    for line in diagnostics:
        diag = DIAGNOSTIC.fullmatch(line)
        if not diag:
            unexpected.append(line)
            continue
        file, number, code, _ = diag.groups()
        if file == 'src/solution.ts' or (file == 'assertions.ts' and code in MISSING_EXPORT):
            invalid.append(line)
        elif file == 'assertions.ts' and int(number) in markers and code in TYPE_MISMATCHES:
            name, expected = markers[int(number)]
            if expected == code:
                rejected[name] = code
            else:
                mismatches.setdefault(name, []).append(line)
        else:
            unexpected.append(line)
    if unexpected:
        return 'unverified', 'Unexpected grader diagnostic: ' + unexpected[0], []
    if invalid:
        return 'fail', 'Invalid submission: ' + invalid[0], []
    checks = []
    for name, expected in markers.values():
        failure = mismatches.get(name, [])
        if expected and name not in rejected:
            failure = [*failure, f'Expected {expected} for the invalid assignment']
        if failure:
            checks.append({'id': name, 'status': 'fail', 'diagnostic': '\n'.join(failure)})
        else:
            checks.append({'id': name, 'status': 'pass', 'diagnostic': rejected.get(name)})
    if any(check['status'] == 'fail' for check in checks):
        return 'fail', 'A required type assertion failed', checks
    return 'pass', 'All assertions and expected negative diagnostics matched', checks


def grade(case, submitted, work, execute):
    """Use only the delivered source file and trusted compiler inputs in a fresh directory."""
    runs = []
    versions = {'typescript': VERSION}
    result = {'grader': 'typescript-assertions-v1', 'versions': versions, 'runs': runs}
    try:
        result['compiler_sha256'] = toolchain_signature()
        lines, markers = _suite(case)
        (work / 'src').mkdir()
        shutil.copyfile(submitted, work / 'src/solution.ts')
        shutil.copyfile(PROFILE / 'grader/assert.ts', work / 'assert.ts')
        shutil.copytree(COMPILER, work / 'node_modules/typescript')
        config = json.loads((TOOLCHAIN / 'tsconfig.json').read_text())
        config.pop('include')
        config['files'] = ['src/solution.ts', 'assert.ts', 'assertions.ts']
        (work / 'tsconfig.json').write_text(json.dumps(config))
        node = shutil.which('node')
        if not node:
            raise ValueError('Node.js is unavailable')
        info = execute([node, '--version'], work)
        runs.append(info)
        if info['status'] != 'completed' or info['exit_code'] != 0:
            raise ValueError('Node.js version check: ' + info['status'])
        versions['node'] = info['stdout'].strip()
        command = [node, 'node_modules/typescript/bin/tsc', '--strict', '--noEmit',
                   '--pretty', 'false', '--project', 'tsconfig.json']
        assertions = work / 'assertions.ts'
        assertions.write_text('\n'.join(lines) + '\n')
        compilation = execute(command, work)
        runs.append(compilation)
        verdict, reason, checks = _check_results(compilation, markers)
        if verdict == 'pass':
            # Verify a clean build with only the already-confirmed negative diagnostics suppressed.
            for number, (_, code) in sorted(markers.items(), reverse=True):
                if code:
                    lines.insert(number - 1, f'// @ts-expect-error {code}')
            assertions.write_text('\n'.join(lines) + '\n')
            clean = execute(command, work)
            runs.append(clean)
            if clean['status'] != 'completed' or clean['exit_code'] != 0:
                verdict, reason = 'unverified', 'Clean compilation failed: ' + clean['status']
        return dict(result, verdict=verdict, reason=reason, checks=checks)
    except (OSError, ValueError, UnicodeError) as error:
        return dict(result, verdict='unverified', reason=str(error), checks=[])
