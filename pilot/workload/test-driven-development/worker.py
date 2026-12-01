"""Run one grader-owned unittest suite inside the disposable grading process."""

import importlib
import json
import sys
import traceback
import unittest
from pathlib import Path


class SubmissionError(AssertionError):
    """An exception from the submitted module before the acceptance comparison."""


def call(*args):
    """Treat errors in the submitted public function or its import as submission failures."""
    try:
        solution = importlib.import_module("solution")
        return getattr(solution, sys.argv[1])(*args)
    except (Exception, SystemExit) as exc:
        raise SubmissionError(f"Submitted {sys.argv[1]} raised {type(exc).__name__}: {exc}") from exc


class Result(unittest.TextTestResult):
    def __init__(self, *args):
        super().__init__(*args)
        self.checks = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.checks.append({"id": test._testMethodName, "status": "pass"})

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.record_error(test, "fail", err)
        self.checks[-1]["source"] = "invalid-submission" if isinstance(err[1], SubmissionError) else "acceptance-assertion"

    def addError(self, test, err):
        super().addError(test, err)
        self.record_error(test, "unverified", err)

    def record_error(self, test, status, err):
        diagnostic = "".join(traceback.format_exception(*err))
        self.checks.append({"id": test._testMethodName, "status": status, "diagnostic": diagnostic[-3000:]})

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.checks.append({"id": test._testMethodName, "status": "unverified", "diagnostic": reason[:3000]})


if __name__ == "__main__":
    sys.modules["worker"] = sys.modules[__name__]
    sys.path.append(str(Path.cwd()))
    suite = unittest.defaultTestLoader.loadTestsFromName("acceptance")
    result = unittest.TextTestRunner(verbosity=2, resultclass=Result).run(suite)
    Path("outcomes.json").write_text(json.dumps({"tests_run": result.testsRun, "checks": result.checks}))
    sys.exit(0 if result.wasSuccessful() else 1)
