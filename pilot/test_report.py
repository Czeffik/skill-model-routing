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
    def test_routed_neutral_controls_expect_a_router_check_and_no_target(self):
        controls = [attempt(str(i), profile="test-driven-development", expected_skill=None,
                            group="control", arm=arm) for i, arm in enumerate(("A", "C-absent", "C-present"))]
        result = summary(controls)
        self.assertIn("| none | ordinary | planned | planned |", result)
        self.assertEqual(result.count("| none | router first, then stay without a target | planned | planned |"), 2)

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

    def test_matched_savings_include_routing_misses_and_all_failed_attempt_costs(self):
        rows = [
            attempt("1", arm="A", task="pass", cost_usd="0.10"),
            attempt("2", arm="A", task="pass", cost_usd="0.14"),
            attempt("3", arm="C-absent", recommended=None, task="pass", cost_usd="0.09"),
            attempt("4", arm="C-absent", recommended=None, task="pass", cost_usd="0.13"),
            attempt("5", arm="C-present", task="pass", route="miss", cost_usd="0.04"),
            attempt("6", arm="C-present", task="fail", route="hit", cost_usd="0.09"),
        ]
        report = summary(rows)
        self.assertIn("| redis | parent | -0.02 | -0.01 |", report)
        self.assertIn("| stay (no recommendation) | pass |", report)
        self.assertIn("| All phases | 0 | 6 | 0.59 | unknown |", report)

        rows[1]["case"] = "different-case"
        self.assertIn("| redis | parent | -0.02 | unmatched |", summary(rows))
        rows[3]["task"] = "planned"
        self.assertIn("| redis | parent | pending | unmatched |", summary(rows))
        rows[5]["cost_usd"] = None
        self.assertIn("| All phases | 1 | 5 | unknown |", summary(rows))

    def test_cache_share_weights_input_size_and_peak_counts_one_response(self):
        rows = [
            attempt("1", task="pass", route="hit", tokens={"uncached_input": 9, "cached_input": 1, "output": 3},
                    cost_usd="0.01", cache_hit=True, peak_input_tokens=10, cost_no_cache_usd="0.011"),
            attempt("2", task="fail", route="miss", tokens={"uncached_input": 80, "cached_input": 0, "output": 7},
                    cost_usd="0.04", cache_hit=False, peak_input_tokens=53, cost_no_cache_usd="0.04"),
        ]
        result = summary(rows)
        # 1/90 of the total input has a cache hit, despite half the attempts having hits.
        self.assertIn("| parent | 1/2 (50.0%) | 0 | 1.1% | 53 | 0.051 |", result)
        self.assertIn("| unknown | 0.04 | no | 53 | 0.04 |", result)
        self.assertIn("| 100 | 0.05 | 0.05 | 0.025 |", result)
        self.assertIn("| All phases | 0 | 2 | 0.05 | 0.051 |", result)
        rows.append(attempt("3", task="unverified"))
        incomplete = summary(rows)
        self.assertIn("| 1/2 (50.0%) | 1 | unknown | unknown | unknown |", incomplete)
        self.assertIn("| All phases | 0 | 3 | unknown | unknown |", incomplete)
