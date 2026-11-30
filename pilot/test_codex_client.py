"""Regression tests for copied fork history and per-response team accounting."""

import unittest

from codex_client import _spawns, _turn_configuration, _usage


def event(kind, **payload):
    return {"type": kind, "payload": payload}


class ThreadEvidenceTest(unittest.TestCase):
    def setUp(self):
        self.usage = dict(input_tokens=20, cached_input_tokens=6, output_tokens=7,
                          reasoning_output_tokens=3, cache_write_input_tokens=0, total_tokens=27)
        self.record = event("token_usage_record", turn_id="work", thread_id="child", session_id="root",
                            response_id="response", usage=self.usage, thread_token_usage=dict(self.usage))
        self.thread = {"thread_id": "child", "model": "model-b"}
        self.context = event("turn_context", turn_id="work", model="model-b")
        self.complete = event("event_msg", type="task_complete")

    def test_identical_replays_and_copied_parent_usage_count_once(self):
        parent = {"type": "token_usage_record", "payload": dict(self.record["payload"], thread_id="root")}
        events = [parent, self.context, self.record, self.record, self.complete]
        total, responses, short = _usage(events, self.thread, "root", set())
        self.assertEqual((dict(total), responses, short), (self.usage, 1, True))

    def test_incomplete_thread_is_unpriced(self):
        with self.assertRaisesRegex(ValueError, "completed final task"):
            _usage([self.context, self.record], self.thread, "root", set())

    def test_counter_mismatch_is_unpriced(self):
        self.record["payload"]["thread_token_usage"]["output_tokens"] += 1
        with self.assertRaisesRegex(ValueError, "reconcile"):
            _usage([self.context, self.record, self.complete], self.thread, "root", set())

    def test_missing_output_in_child_response_is_not_zero(self):
        del self.usage["output_tokens"]
        del self.record["payload"]["thread_token_usage"]["output_tokens"]
        with self.assertRaisesRegex(ValueError, "Missing input, cached-input or output"):
            _usage([self.context, self.record, self.complete], self.thread, "root", set())

    def test_inconsistent_response_total_is_unpriced_even_if_thread_total_matches(self):
        self.usage["total_tokens"] += 1
        self.record["payload"]["thread_token_usage"] = dict(self.usage)
        with self.assertRaisesRegex(ValueError, "input plus output"):
            _usage([self.context, self.record, self.complete], self.thread, "root", set())

    def test_database_setting_applied_only_if_all_own_turns_agree(self):
        db = {"model": "model-b", "effort": "low"}
        events = [event("turn_context", turn_id="inherited", model="model-a", effort="high"),
                  event("turn_context", turn_id="first", model="model-b", effort="high"),
                  event("turn_context", turn_id="second", model="model-b", effort="low")]
        self.assertEqual(_turn_configuration(events, {"second"}, db), db)
        self.assertEqual(_turn_configuration(events, {"first", "second"}, db), dict(model="model-b", effort=None))

    def test_long_context_or_missing_cache_writes_keep_token_counts(self):
        events = [self.context, self.record, self.complete]
        for size in (272_000, 272_001):
            self.usage.update(input_tokens=size, total_tokens=size + self.usage["output_tokens"])
            self.record["payload"]["thread_token_usage"] = dict(self.usage)
            tokens, _, priceable = _usage(events, self.thread, "root", set())
            self.assertEqual(tokens["input_tokens"], size)
            self.assertEqual(priceable, size <= 272_000)
        self.usage["input_tokens"] = 20
        self.usage["total_tokens"] = 27
        self.record["payload"]["thread_token_usage"] = dict(self.usage)
        del self.usage["cache_write_input_tokens"]
        tokens, _, priceable = _usage(events, self.thread, "root", set())
        self.assertEqual(tokens["input_tokens"], 20)
        self.assertFalse(priceable)

    def test_copied_parent_spawn_is_not_a_child_request(self):
        spawn = event("response_item", type="function_call", name="spawn_agent", arguments='{"model":"model-b"}',
                      call_id="call-1")
        receipt = event("response_item", type="function_call_output", call_id="call-1", output='{"task_name":"/root/child"}')
        events = [event("turn_context", turn_id="parent-turn"), spawn, receipt, self.context, self.record]
        self.assertEqual(_spawns(events, "child", {"work"}, set()), [])
        request, = _spawns(events, "root", {"parent-turn"}, {"/root/child"})
        self.assertEqual((request["verified"], request["line"], request["requested_model"]), (True, 2, "model-b"))


if __name__ == "__main__":
    unittest.main()
