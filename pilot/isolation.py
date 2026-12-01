"""Run a grader with local toolchain reads, disposable writes and no network."""

import json
import os
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

LIMIT = 32768
TIMEOUT = 20


def _limits():
    resource.setrlimit(resource.RLIMIT_CPU, (15, 16))
    resource.setrlimit(resource.RLIMIT_FSIZE, (2**22, 2**22))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    if sys.platform == 'linux':
        resource.setrlimit(resource.RLIMIT_AS, (3 * 2**30, 3 * 2**30))


def _command(command, work):
    executable = Path(command[0]).resolve(strict=True)
    # Compilers and interpreters are selected by the trusted grader.
    reads = [executable, Path(sys.base_prefix).resolve()]
    if sys.platform == 'darwin':
        reads += [Path(p) for p in ('/System/Library', '/System/Volumes/Preboot/Cryptexes/OS/usr/lib',
                                    '/usr/lib', '/usr/share', '/Library/Apple',
                                    '/dev/null', '/dev/urandom', '/private/etc/localtime')]
        read_rules = ' '.join(f'(subpath {json.dumps(str(p))})' for p in reads)
        # Directory metadata is needed by dyld and the runtimes when resolving paths.
        path = json.dumps(str(work))
        # Framework builds of CPython use a launcher that execs the bundled Python.app.
        binaries = [executable]
        framework_runtime = Path(sys.base_prefix) / 'Resources/Python.app/Contents/MacOS/Python'
        if executable == Path(sys.executable).resolve() and framework_runtime.is_file():
            binaries.append(framework_runtime.resolve())
        exec_rules = ' '.join(f'(literal {json.dumps(str(p))})' for p in binaries)
        profile = (f'(version 1)(deny default)(allow process-exec {exec_rules})'
                   f'(allow signal (target self))'
                   f'(allow sysctl-read)(allow file-read-metadata)'
                   f'(allow file-read* (literal "/") {read_rules} (subpath {path}))'
                   f'(allow file-write* (subpath {path}) (literal "/dev/null"))')
        return ['/usr/bin/sandbox-exec', '-p', profile, *command]
    if sys.platform == 'linux' and shutil.which('bwrap'):
        cmd = ['bwrap', '--unshare-all', '--die-with-parent', '--new-session', '--proc', '/proc', '--dev', '/dev']
        for prefix in ['/usr', '/bin', '/lib', '/lib64', '/etc/ld.so.cache', *reads]:
            if Path(prefix).exists():
                cmd.extend(['--ro-bind', str(prefix), str(prefix)])
        return [*cmd, '--bind', str(work), str(work), '--chdir', str(work), '--', *command]
    raise OSError('A supported offline grader sandbox is required (macOS Seatbelt or Linux bubblewrap)')


def execute(command, cwd):
    command = [str(x) for x in command]
    work = Path(cwd).resolve()
    record = dict(command=command, cwd=str(work), status='infrastructure-error', exit_code=None, stdout='', stderr='')
    try:
        wrapper = _command(command, work)
        env = dict(PATH='/usr/bin:/bin', HOME=str(work), TMPDIR=str(work), LC_ALL='C', TZ='UTC')
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            with subprocess.Popen(wrapper, cwd=work, env=env, stdin=subprocess.DEVNULL,
                                  stdout=out, stderr=err, start_new_session=True, preexec_fn=_limits) as proc:
                try:
                    proc.wait(timeout=TIMEOUT)
                    record['status'] = 'completed'
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()
                    record['status'] = 'timeout'
                record['exit_code'] = proc.returncode
            for name, stream in [('stdout', out), ('stderr', err)]:
                stream.seek(0)
                data = stream.read(LIMIT + 1)
                record[name] = data[:LIMIT].decode('utf-8', 'replace')
                if len(data) > LIMIT:
                    record[name] += '\n[output truncated]'
        if record['exit_code'] in (-signal.SIGXCPU, -signal.SIGKILL):
            record['status'] = 'timeout'
        if record['stderr'].startswith(('sandbox-exec:', 'bwrap:')):
            record['status'] = 'infrastructure-error'
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        record['stderr'] = str(exc)
    return record
