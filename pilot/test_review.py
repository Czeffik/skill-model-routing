import unittest

from pilot.review import ROUTER, template, verdict


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.attempt = {
            "id": "test", "phase": "evaluation", "arm": "C-other",
            "expected_skill": "redis-core", "model": "large", "effort": "low", "recommended": "small",
        }
        self.criteria = ["Explain the choice.", "Give an example."]
        self.review = template(self.attempt, self.criteria)
        for item in self.review["criteria"]:
            item.update(status="pass", evidence="answer.txt line 1 demonstrates the criterion.")
        self.evidence = {
            "exit_code": 0, "root_id": "p", "delegated": True,
            "threads": [
                {"thread_id": "p", "model": "large", "effort": "low"},
                {"thread_id": "c", "parent_thread_id": "p", "model": "small", "effort": "low"},
            ],
            "spawn_requests": [
                {"thread_id": "p", "requested_model": "small", "requested_effort": "low", "verified": True},
            ],
        }
        self.observe("skill_loads", [{"thread_id": "p", "skill": ROUTER}, {"thread_id": "c", "skill": "redis-core"}])
        self.observe("meta_first", True)
        self.observe("recommendation_lookup", True)
        self.observe("child_result_returned", True)

    def observe(self, field, value):
        self.review["routing"][field] = {"value": value, "evidence": "sessions/example.jsonl item 4"}

    def grade(self):
        return verdict(self.attempt, self.criteria, self.review, self.evidence)

    def stay_in_parent(self):
        self.evidence.update(delegated=False, threads=self.evidence["threads"][:1], spawn_requests=[])

    def test_correct_handoff_needs_request_observation_and_return(self):
        self.assertEqual(self.grade(), ("pass", "hit"))
        self.evidence["spawn_requests"][0]["verified"] = False
        self.assertEqual(self.grade(), ("pass", "unknown"))
        self.evidence["spawn_requests"][0]["verified"] = True
        self.evidence["threads"][1]["effort"] = None
        self.assertEqual(self.grade(), ("pass", "unknown"))
        self.evidence["spawn_requests"][0]["requested_model"] = "large"
        self.assertEqual(self.grade(), ("pass", "miss"))

    def test_bypass_and_missing_citations(self):
        self.observe("recommendation_lookup", False)
        self.assertEqual(self.grade(), ("pass", "miss"))
        self.review["routing"]["recommendation_lookup"]["evidence"] = ""
        self.assertEqual(self.grade(), ("pass", "unknown"))
        self.observe("recommendation_lookup", True)
        self.observe("meta_first", False)
        self.assertEqual(self.grade(), ("pass", "miss"))
        self.review["routing"]["meta_first"]["evidence"] = ""
        self.review["criteria"][1]["evidence"] = ""
        self.assertEqual(self.grade(), ("unverified", "unknown"))

    def test_task_criterion_or_client_failure(self):
        self.review["criteria"][0]["status"] = "fail"
        self.assertEqual(self.grade(), ("fail", "hit"))
        self.review["criteria"][0]["criterion"] = self.criteria[1]
        self.assertEqual(self.grade(), ("unverified", "hit"))
        self.evidence["exit_code"] = 1
        self.assertEqual(self.grade()[0], "fail")

    def test_calibration_and_ordinary_session(self):
        self.attempt.update(phase="calibration", arm="direct")
        self.stay_in_parent()
        self.observe("skill_loads", [{"thread_id": "p", "skill": "redis-core"}])
        self.assertEqual(self.grade(), ("pass", "hit"))
        self.observe("skill_loads", [])
        self.assertEqual(self.grade(), ("pass", "miss"))
        self.attempt.update(phase="evaluation", arm="B")
        self.assertEqual(self.grade(), ("pass", "n/a"))

    def test_missing_entry_requires_lookup_and_local_target_execution(self):
        self.attempt.update(arm="C-absent", recommended=None)
        self.stay_in_parent()
        self.observe("skill_loads", [{"thread_id": "p", "skill": ROUTER}, {"thread_id": "p", "skill": "redis-core"}])
        self.assertEqual(self.grade(), ("pass", "hit"))
        self.observe("recommendation_lookup", False)
        self.assertEqual(self.grade(), ("pass", "miss"))
        self.observe("recommendation_lookup", True)
        self.evidence["delegated"] = True
        self.assertEqual(self.grade(), ("pass", "miss"))

    def test_control_and_matching_start(self):
        self.stay_in_parent()
        self.attempt["expected_skill"] = None
        self.observe("recommendation_lookup", False)
        self.observe("skill_loads", [{"thread_id": "p", "skill": ROUTER}])
        self.assertEqual(self.grade(), ("pass", "hit"))
        self.attempt.update(expected_skill="redis-core", arm="C-match", recommended="large")
        self.observe("recommendation_lookup", True)
        self.assertEqual(self.grade(), ("pass", "miss"))
        self.review["routing"]["skill_loads"]["value"].append({"thread_id": "p", "skill": "redis-core"})
        self.assertEqual(self.grade(), ("pass", "hit"))
