"""Verify a captured solution.py against its case's pinned unittest suite."""

import hashlib
import json
import platform
import shutil
import stat
import sys
import sysconfig
from pathlib import Path

PROFILE = Path(__file__).resolve().parent / "test-driven-development"


def toolchain():
    executable = Path(sys.executable).resolve()
    fingerprint = {
        "implementation": platform.python_implementation(),
        "version": sys.version,
        "executable": str(executable),
        "sha256": hashlib.sha256(executable.read_bytes()).hexdigest(),
    }
    # A launcher can stay byte-identical across two different interpreter libraries.
    framework = sysconfig.get_config_var("PYTHONFRAMEWORK")
    if framework:
        components = [Path(sys.base_prefix) / "Resources/Python.app/Contents/MacOS/Python",
                      Path(sys.base_prefix) / framework]
    else:
        library = sysconfig.get_config_var("LDLIBRARY")
        libdir = sysconfig.get_config_var("LIBDIR")
        components = [Path(libdir) / library] if libdir and library else []
    fingerprint["runtime_files"] = {str(path.resolve()): hashlib.sha256(path.read_bytes()).hexdigest()
                                    for path in components if path.is_file()}
    return fingerprint


def grade(case, submitted, work, execute):
    required = case["checks"]
    result = {"verdict": "unverified", "checks": [], "expected_tests": len(required), "tests_run": None}
    try:
        result["toolchain"] = toolchain()
        cmd = [result["toolchain"]["executable"], "-I", "-S", "-B", "worker.py", case["function"]]
        shutil.copyfile(PROFILE / "worker.py", work / "worker.py")
        shutil.copyfile(PROFILE / case["suite"], work / "acceptance.py")
        shutil.copyfile(submitted, work / "solution.py")
        result.update(execute(cmd, work))
        if result["status"] != "completed":
            return dict(result, reason=f"Verifier {result['status']}")
        path = work / "outcomes.json"
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_size > 128 * 1024:
            return dict(result, reason="Invalid unittest result file")
        outcomes = json.loads(path.read_text(encoding="utf-8"))
        checks = outcomes["checks"]
        ids = sorted(check["id"] for check in checks)
        result.update(checks=checks, tests_run=outcomes["tests_run"])
        if not required or ids != sorted(required) or len(required) != outcomes["tests_run"]:
            return dict(result, reason="Unittest did not run exactly the required checks")
        statuses = {check["status"] for check in checks}
        if statuses == {"pass"} and result["exit_code"] == 0:
            return dict(result, verdict="pass", reason="All required assertions passed")
        if "fail" in statuses and result["exit_code"] == 1:
            return dict(result, verdict="fail", reason="Required acceptance assertion failed")
        return dict(result, reason="A required check was skipped or the unittest runner failed")
    except (OSError, KeyError, TypeError, ValueError) as exc:
        return dict(result, reason=f"Unavailable grader evidence: {exc}")
