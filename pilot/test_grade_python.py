"""Regression cases for incomplete grading and cited participant TDD evidence."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from workload import grade_python
import tdd


def run_fixture(command, cwd):
    # This unit adapter runs checked-in test fixtures only. verify-evals exercises the OS sandbox.
    process = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=5)
    return dict(command=command, status="completed", exit_code=process.returncode,
                stdout=process.stdout, stderr=process.stderr)


class PythonAcceptanceTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.case = json.loads((grade_python.PROFILE / "cases.json").read_text())[0]
        self.reference = grade_python.PROFILE / self.case["controls"][0]["path"]

    def grade(self, submitted):
        with tempfile.TemporaryDirectory(dir=self.root) as scratch:
            return grade_python.grade(self.case, submitted, Path(scratch), run_fixture)

    def test_bad_suite_skips_and_empty_suite_are_unverified(self):
        shutil.copyfile(grade_python.PROFILE / "worker.py", self.root / "worker.py")
        suite = self.root / self.case["suite"]
        suite.parent.mkdir()
        self.case["checks"] = ["test_required"]
        with patch.object(grade_python, "PROFILE", self.root):
            for source, expected_count in [
                ("", 0),
                ("from unittest import TestCase\nclass Case(TestCase):\n"
                 "    def test_required(self): self.skipTest('not executed')\n", 1),
                ("from unittest import TestCase\nclass Case(TestCase):\n"
                 "    def test_required(self): raise NameError('broken fixture')\n", 1),
            ]:
                suite.write_text(source)
                grade = self.grade(self.reference)
                self.assertEqual((grade["verdict"], grade["tests_run"]), ("unverified", expected_count))

    def test_syntax_error_fails_without_certifying_a_targeted_mutant(self):
        invalid = self.root / "broken.py"
        invalid.write_text("def incomplete(\n")
        grade = self.grade(invalid)
        self.assertEqual(grade["verdict"], "fail")
        self.assertEqual({c["source"] for c in grade["checks"]}, {"invalid-submission"})

    def test_passing_code_with_cited_cycle_or_unknown_process(self):
        case = self.case
        work = self.root / "participant"
        work.mkdir()
        (work / "test_local.py").write_text(
            "from unittest import TestCase\nfrom solution import merge_windows\n\n"
            "class MergeTests(TestCase):\n"
            "    def test_touching(self):\n"
            "        self.assertEqual(merge_windows([(1, 2), (2, 4)]), [(1, 4)])\n"
        )
        check = "test_local.MergeTests.test_touching"
        command = [sys.executable, "-m", "unittest", "-v", check]
        def record_test_run():
            run = run_fixture(command, work)
            return dict(type="command_execution", status="completed", exit_code=run["exit_code"],
                        cwd=str(work), command=command, aggregated_output=run["stderr"])
        solution = work / "solution.py"
        shutil.copyfile(grade_python.PROFILE / case["controls"][-1]["path"], solution)
        red = record_test_run()
        shutil.copyfile(self.reference, solution)
        green = record_test_run()
        self.assertEqual((red["exit_code"], green["exit_code"]), (1, 0))

        change = dict(type="file_change", status="completed", changes=[{"path": str(solution), "kind": "update"}])
        events = [red, change, green]
        def save_trace():
            (self.root / "trace.jsonl").write_text("".join(
                json.dumps({"type": "item.completed", "item": item}) + "\n" for item in events))
        save_trace()
        evidence = {"root_id": "parent", "command": ["codex", "--cd", str(work)]}
        obs = dict(source="trace", thread_id="parent", red=1, change=2, green=3, assertion=check,
                   behavior="Touching windows merge into one interval.")
        self.assertEqual(self.grade(solution)["verdict"], "pass")
        observed = tdd.observe(self.root, case, {"tdd": obs}, evidence)
        self.assertEqual(observed["status"], "observed")
        self.assertEqual([x["ref"] for x in observed["citations"]], ["trace.jsonl:1", "trace.jsonl:2", "trace.jsonl:3"])
        self.assertEqual(tdd.observe(self.root, case, {}, evidence)["status"], "unknown")

        rollout = self.root / "rollouts/child.jsonl"
        rollout.parent.mkdir()
        events_for_child = [{"type": "event_msg", "payload": {"type": "item_completed", "thread_id": "child",
                                                                "item": event}} for event in events]
        rollout.write_text("".join(json.dumps(event) + "\n" for event in events_for_child))
        evidence["threads"] = [{"thread_id": "child", "rollout": "rollouts/child.jsonl"}]
        child = {"tdd": dict(obs, thread_id="child", source="rollout")}
        self.assertEqual(tdd.observe(self.root, case, child, evidence)["status"], "observed")
        events_for_child[0]["payload"]["thread_id"] = "parent"
        rollout.write_text("".join(json.dumps(event) + "\n" for event in events_for_child))
        self.assertEqual(tdd.observe(self.root, case, child, evidence)["status"], "unknown")

        for updated in [dict(obs, green=1), dict(obs, assertion="test_local.MergeTests.test_other")]:
            self.assertEqual(tdd.observe(self.root, case, {"tdd": updated}, evidence)["status"], "unknown")
        events[0] = dict(red, aggregated_output="SyntaxError: invalid syntax")
        save_trace()
        self.assertEqual(tdd.observe(self.root, case, {"tdd": obs}, evidence)["status"], "unknown")
