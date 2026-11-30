import unittest

from pilot.report import summary


def attempt(attempt_id, **changes):
    row = {
        "id": attempt_id, "phase": "evaluation", "group": "redis", "case": "leaderboard",
        "arm": "C-other", "model": "parent", "effort": "low", "expected_skill": "redis-core",
        "recommended": "selected", "task": "planned", "route": "planned",
    }
    return {**row, **changes}


class ReportTest(unittest.TestCase):
    def test_preview_identifies_requested_execution_and_no_measurements(self):
        rows = [
            attempt("1"),
            attempt("2", arm="C-match", model="selected"),
            attempt("3", group="control", expected_skill=None),
            attempt("4", arm="B", model="selected"),
            attempt("5", arm="A-other"),
            attempt("6", phase="calibration", arm="direct", recommended=None),
        ]
        report = summary(rows)
        self.assertIn("| low | redis-core | delegate to selected (low) | planned | planned |", report)
        self.assertIn("| low | redis-core | stay | planned | planned |", report)
        self.assertIn("| low | none | ordinary | planned | planned |", report)
        self.assertIn("| B | selected | low | redis-core | ordinary |", report)
        self.assertIn("| A-other | parent | low | redis-core | ordinary |", report)
        self.assertIn("| low | redis-core | direct (explicit skill) |", report)
        self.assertIn("| evaluation | 5 | 0 | planned |", report)

    def test_all_attempts_count_and_unknowns_propagate(self):
        usage = {"uncached_input": 8, "cached_input": 3, "output": 1}
        rows = [
            attempt("1", task="pass", route="miss", tokens=usage, cost_usd="0.03", elapsed_seconds=2),
            attempt("2", task="fail", route="hit", tokens=usage, cost_usd="0.07", elapsed_seconds=3),
            attempt("3", task="unverified", route="unknown", tokens=usage, cost_usd="0.05", elapsed_seconds=4),
        ]
        report = summary(rows)
        self.assertIn("| 1/3 (33.3%) | 1 / 1 | 1 / 1 / 1 / 0 | 3.000 | 36 | 0.15 | 0.15 |", report)
        self.assertIn("| evaluation | 0 | 3 | 0.15 |", report)
        rows[0].update(cost_usd=None, tokens=None)
        self.assertIn("| 3.000 | unknown | unknown | unknown |", summary(rows))
        self.assertIn("| 0.12 | unknown |", summary(rows[1:]))
        with self.assertRaisesRegex(ValueError, "Duplicate attempt ID"):
            summary(rows + rows)

    def test_observations_distinguish_config_mismatch_and_uncited_review(self):
        evidence = {
            "root_id": "p", "delegated": True,
            "threads": [
                {"thread_id": "p", "model": "actual-parent", "effort": "low"},
                {"thread_id": "c", "model": "actual-child", "effort": None},
            ],
            "spawn_requests": [{"requested_model": "selected", "requested_effort": "low"}],
        }
        routing = {
            "skill_loads": {"value": [{"skill": "redis-core", "thread_id": "c"}], "evidence": "rollout c line 8"},
            "meta_first": {"value": True, "evidence": ""},
            "recommendation_lookup": {"value": False, "evidence": "parent complete trace"},
            "fallback_reason": {"value": "invented", "evidence": ""},
        }
        report = summary([
            attempt("1", arm="B", task="pass", route="n/a", observations={"evidence": evidence, "routing": routing}),
            attempt("2", task="unverified", route="unknown"),
        ])
        self.assertIn("| 1 | actual-parent (low) | mismatch | yes | selected (low) | actual-child (unknown) | "
                      "redis-core (c) | unknown | no | unknown |", report)
        self.assertIn("| 2 | " + " | ".join(["unknown"] * 9) + " |", report)
        self.assertIn("| evaluation | redis | B | parent | 0 | 1 | 1/1", report)
        self.assertNotIn("invented", report)
