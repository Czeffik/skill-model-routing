"""Exercise the CLI stages in a temporary batch with a local stand-in for Codex."""

import io
import json
import sys
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import codex_client
import run


def write(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


class BatchTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.batch = Path(scratch.name) / "batch"
        self.config, self.manifest, self.cases = run.inputs()
        self.cheap = self.config["models"][1]  # The second configuration wins on measured cost.
        self.calls = []
        self.workspaces = set()
        for context in (
            patch.object(codex_client, "run_codex", side_effect=self.execute),
            patch.object(codex_client, "preflight", return_value="offline-test-client"),
        ):
            context.start()
            self.addCleanup(context.stop)

    def cli(self, command, *args):
        options = [command, *args]
        if command != "plan":
            options.extend(["--batch", str(self.batch)])
        out = io.StringIO()
        with patch.object(sys, "argv", ["run.py", *options]), redirect_stdout(out):
            run.main()
        return out.getvalue()

    def execute(self, directory, workspace, message, model, effort, prices, *, client_version):
        self.assertEqual(client_version, "offline-test-client")
        self.assertNotIn(directory, self.calls)
        self.assertNotIn(workspace, self.workspaces)
        self.calls.append(directory)
        self.workspaces.add(workspace)
        plan = run.read(directory.parent / "plan.json")
        row = next(item for item in plan["attempts"] if item["id"] == directory.name)
        self.assertEqual((model, effort, prices), (row["model"], row["effort"], self.config["prices"]))

        # Inspect the actual participant workspace and exact stdin at the execution boundary.
        upstream = run.ROOT / self.manifest["root"] / self.manifest["skill_dir"]
        allowed = {f".agents/skills/redis-core/{p.relative_to(upstream)}"
                   for p in upstream.rglob("*") if p.is_file()}
        router = ".agents/skills/check-model-recommendations"
        if row["arm"].startswith("C-"):
            sidecar = router + "/references/recommendations.json"
            allowed.update([router + "/SKILL.md", sidecar])
            metadata = run.read(workspace / sidecar)
            if row["arm"] == "C-absent":
                self.assertEqual(metadata["recommendations"], {})
            else:
                self.assertEqual(metadata["recommendations"]["redis-core"]["model"], self.cheap)
            self.assertEqual(metadata["current"], {"model": model, "reasoning_effort": effort})
        actual = {p.relative_to(workspace).as_posix() for p in workspace.rglob("*") if p.is_file()}
        self.assertEqual(actual, allowed)
        self.assertEqual((workspace / ".agents/skills/redis-core/SKILL.md").read_bytes(),
                         (upstream / "SKILL.md").read_bytes())
        cases = [*self.cases.values(), *self.config["controls"]]
        source_prompt = next(case["prompt"] for case in cases if case["name"] == row["case"])
        prefix = "$redis-core\n\n" if row["phase"] == "calibration" else ""
        self.assertEqual(message, prefix + source_prompt)

        evidence = {
            "exit_code": 0, "client_version": client_version, "cost_usd": "0.01" if model == self.cheap else "0.03",
            "elapsed_seconds": 1, "tokens": {"uncached_input": 8, "cached_input": 0, "output": 2},
            "delegated": False, "root_id": "p", "threads": [{"thread_id": "p", "model": model, "effort": effort}],
            "spawn_requests": [],
        }
        write(directory / "evidence.json", evidence)
        (directory / "answer.txt").write_text("Synthetic answer used only in this test.")
        return evidence

    def grade(self, directory):
        assessment = run.read(directory / "review.json")
        for criterion in assessment["criteria"]:
            criterion.update(status="pass", evidence="answer.txt line 1 (test observation)")
        # Simulate successful direct use with an observable router bypass on the evaluation arm.
        assessment["routing"]["skill_loads"] = {
            "value": [{"thread_id": "p", "skill": "redis-core"}], "evidence": "test trace line 2",
        }
        assessment["routing"]["meta_first"] = {"value": False, "evidence": "test trace line 2"}
        write(directory / "review.json", assessment)

    def test_resume_after_interrupted_launch_preserves_unknown_attempt(self):
        def interrupted(directory, *args, **kwargs):
            self.calls.append(directory)
            raise RuntimeError("interrupted after launch")

        with patch.object(codex_client, "run_codex", side_effect=interrupted):
            with self.assertRaisesRegex(RuntimeError, "interrupted"):
                self.cli("calibrate", "--live")
        self.cli("calibrate", "--live")
        self.assertEqual(len(set(self.calls)), 35)
        self.assertEqual(len(self.calls), 35)
        first = run.collect(self.batch / "calibration")[0]
        self.assertEqual(first["task"], "unverified")
        self.assertIsNone(first["cost_usd"])

    def test_same_five_held_out_tasks_for_every_start_and_condition(self):
        for winner in self.config["models"]:
            rows = run.schedule("evaluation", winner, self.config, self.manifest, self.cases)
            tasks = [row for row in rows if row["expected_skill"]]
            self.assertEqual(len(tasks), 105)
            counts = Counter((row["model"], row["arm"]) for row in tasks)
            for model in self.config["models"]:
                ordinary = "B" if model == winner else "A"
                for arm in (ordinary, "C-absent", "C-present"):
                    self.assertEqual(counts[model, arm], 5)
                    trials = [r for r in tasks if (r["model"], r["arm"]) == (model, arm)]
                    case_ids = self.manifest["held_out"]
                    self.assertEqual([r["prompt"] for r in trials],
                                     [self.cases[case_ids[i % 2]]["prompt"] for i in range(5)])
            self.assertEqual(len(rows) - len(tasks), 6)

    def test_from_plan_to_report(self):
        self.assertIn("Planned top-level requests: 146", self.cli("plan"))
        self.assertIn("Planned top-level requests: 35", self.cli("calibrate"))
        self.assertFalse(self.batch.exists())
        self.cli("calibrate", "--live")
        self.cli("calibrate", "--live")
        self.assertEqual(len(self.calls), 35)
        with self.assertRaisesRegex(ValueError, "Calibration incomplete"):
            self.cli("freeze")
        for directory in self.calls:
            self.grade(directory)

        stage = self.batch / "calibration"
        cheaper_trial = next(row for row in run.collect(stage) if row["model"] == self.cheap)
        cheaper_dir = stage / cheaper_trial["id"]
        answer = cheaper_dir / "answer.txt"
        original_answer = answer.read_bytes()
        answer.unlink()
        with self.assertRaisesRegex(ValueError, "Calibration incomplete"):
            self.cli("freeze")
        answer.write_text("   \n")
        with self.assertRaisesRegex(ValueError, "Calibration incomplete"):
            self.cli("freeze")
        answer.write_bytes(original_answer)
        evidence = run.read(cheaper_dir / "evidence.json")
        write(cheaper_dir / "evidence.json", {**evidence, "cost_usd": None})
        with self.assertRaisesRegex(ValueError, "missing whole-attempt cost"):
            self.cli("freeze")
        write(cheaper_dir / "evidence.json", evidence)
        assessment = run.read(cheaper_dir / "review.json")
        assessment["criteria"][0]["status"] = "fail"
        write(cheaper_dir / "review.json", assessment)
        self.assertEqual(run.decision(stage)["model"], min(set(self.config["models"]) - {self.cheap}))
        self.grade(cheaper_dir)

        self.cli("freeze")
        self.assertEqual(run.read(self.batch / "recommendation.json")["model"], self.cheap)
        self.cli("evaluate")
        self.assertEqual(len(self.calls), 35)
        self.cli("evaluate", "--live")
        self.cli("evaluate", "--live")
        self.assertEqual(len(self.calls), 146)
        for directory in self.calls[35:]:
            self.grade(directory)
        rows = run.collect(self.batch / "evaluation")
        self.assertEqual({row["arm"] for row in rows}, {"A", "B", "C-present", "C-absent"})
        for row in rows:
            self.assertEqual(row["task"], "pass")
            self.assertEqual(row["route"], "miss" if row["arm"].startswith("C-") else "n/a")
        output = self.cli("report")
        self.assertIn("| calibration | 0 | 35 |", output)
        self.assertIn("| evaluation | 0 | 111 |", output)
        self.assertTrue(all(not workspace.exists() for workspace in self.workspaces))
