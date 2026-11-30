"""Regression tests for copied fork history and per-response team accounting."""

import json
import sqlite3
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from codex_client import collect, _price_responses, _spawns, _turn_configuration, _usage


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
        total, responses = _usage(events, self.thread, "root", set())
        self.assertEqual(dict(total), self.usage)
        self.assertEqual([(r["response_id"], r["input_tokens"]) for r in responses], [("response", 20)])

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

    def test_long_tariff_applies_only_to_individual_large_responses(self):
        rates = dict(uncached_input="1", cached_input=".1", output="5")
        long_context = dict(above_input_tokens=272000, uncached_input_multiplier="2",
                            cached_input_multiplier="2", output_multiplier="1.5")
        responses = [dict(input_tokens=n, output_tokens=10, cached_input_tokens=100, cache_write_input_tokens=0)
                     for n in (272000, 272001)]
        amount, full = _price_responses(responses, rates, long_context)
        self.assertEqual(amount, Decimal("0.815857"))
        self.assertEqual(full, Decimal("0.816127"))
        with self.assertRaisesRegex(ValueError, "long-context"):
            _price_responses(responses, rates, None)

    def test_missing_cache_writes_keep_token_counts_and_all_input_reprice(self):
        del self.usage["cache_write_input_tokens"]
        tokens, responses = _usage([self.context, self.record, self.complete], self.thread, "root", set())
        self.assertEqual(tokens["input_tokens"], 20)
        self.assertEqual(_price_responses(responses, dict(uncached_input="1", cached_input=".1", output="5"), None),
                         (None, Decimal(".000055")))

    def test_cache_and_largest_request_across_a_team(self):
        prices = {"basis": "fixture", "rates": {"model-b": dict(uncached_input="1", cached_input=".1", output="5")}}
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch)
            db_path = path / "state.sqlite"
            with sqlite3.connect(db_path) as db:
                db.execute("CREATE TABLE threads (id, agent_path, model, reasoning_effort, model_provider, "
                           "rollout_path, created_at_ms)")
                db.execute("CREATE TABLE thread_spawn_edges (parent_thread_id, child_thread_id)")
                db.execute("INSERT INTO thread_spawn_edges VALUES ('root','child')")
                for idx, (thread, input_count, cached) in enumerate([("root", 200, 0), ("child", 420, 120)]):
                    usage = dict(input_tokens=input_count, cached_input_tokens=cached, cache_write_input_tokens=0,
                                 output_tokens=10)
                    rollout = path / (thread + ".jsonl")
                    events = [event("turn_context", turn_id="work", model="model-b", effort="low"),
                              event("event_msg", type="thread_settings_applied", thread_id=thread,
                                    thread_settings=dict(service_tier="default")),
                              event("token_usage_record", thread_id=thread, session_id="root", response_id=thread,
                                    turn_id="work", usage=usage, thread_token_usage=usage), self.complete]
                    rollout.write_text("\n".join(map(json.dumps, events)))
                    db.execute("INSERT INTO threads VALUES (?,?,?,?,?,?,?)",
                               (thread, thread, "model-b", "low", "openai", str(rollout), idx))
            trace = [{"type": "thread.started", "thread_id": "root"},
                     {"type": "turn.completed", "usage": {"input_tokens": 200, "cached_input_tokens": 0, "output_tokens": 10}}]
            (path / "trace.jsonl").write_text("\n".join(map(json.dumps, trace)))
            result = {}
            collect(path, db_path, result, prices)
            self.assertIsNone(result["accounting_error"])
            self.assertEqual((result["cache_hit"], result["peak_input_tokens"]), (True, 420))
            self.assertEqual(result["cache_write_input_tokens"], 0)
            self.assertEqual([t["cache_hit"] for t in result["threads"]], [False, True])
            self.assertEqual(Decimal(result["cost_usd"]), Decimal(".000612"))
            self.assertEqual(Decimal(result["cost_no_cache_usd"]), Decimal(".000720"))
            (path / "child.jsonl").unlink()
            collect(path, db_path, result, prices)
            self.assertEqual((result["cache_hit"], result["peak_input_tokens"], result["cost_no_cache_usd"]),
                             (None, None, None))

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
