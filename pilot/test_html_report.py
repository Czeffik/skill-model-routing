"""Verify standalone reports against saved batch data, including unfinished attempts."""

import subprocess
import shutil
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

import html_report
import report
import run


class SessionIndex(HTMLParser):
    def __init__(self, document):
        super().__init__()
        self.sessions = {}
        self.costs = {}
        self.session_id = None
        self.reading_cost = False
        self.feed(document)

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        classes = attributes.get("class", "").split()
        if tag == "details" and "session" in classes:
            self.session_id = attributes["id"]
            self.sessions[self.session_id] = attributes
        if "session-cost" in classes:
            self.reading_cost = True

    def handle_data(self, data):
        if self.reading_cost:
            self.costs[self.session_id] = data.strip().lower()
            self.reading_cost = False


class HtmlReportTest(unittest.TestCase):
    fixture = Path(__file__).parent / "fixtures/report/legacy-frozen"

    def plan(self, phase):
        return run.read(self.fixture / phase / "plan.json")

    def test_cli_writes_and_refreshes_html_for_partial_batch(self):
        with tempfile.TemporaryDirectory() as scratch:
            batch = Path(scratch) / "batch-with-partial-evidence"
            stage = batch / "calibration"
            session = stage / "cal-01"
            session.mkdir(parents=True)
            plan = self.plan("calibration")
            run.save(stage / "plan.json", plan)
            row = plan["attempts"][0]
            review = run.template(row, row["expectations"])
            review["criteria"][0].update(status="pass", evidence="A fixture citation from answer.txt")
            run.save(session / "review.json", review)
            answer = session / "answer.txt"
            answer.write_text("A literal <em>participant tag</em> in the answer.")
            run.save(batch / "report-notes.json", ["Post-hoc note with a literal <mark>label</mark>."])

            def report():
                command = [sys.executable, str(run.HERE / "report.py"), "--batch", str(batch)]
                output = subprocess.run(command, cwd=scratch, check=True, capture_output=True, text=True)
                target = batch / "summary.html"
                self.assertIn(str(target), output.stdout)
                return target.read_text()

            html = report()
            self.assertIn("batch-with-partial-evidence", html)
            self.assertIn("A fixture citation from answer.txt", html)
            self.assertIn("&lt;em&gt;participant tag&lt;/em&gt;", html)
            self.assertNotIn("<em>participant tag</em>", html)
            self.assertIn("Post-hoc note with a literal &lt;mark&gt;label&lt;/mark&gt;.", html)
            self.assertNotIn("<mark>label</mark>", html)
            self.assertIn("$redis-core", html)
            self.assertIn("Calibration incomplete", html)
            index = SessionIndex(html)
            self.assertEqual(len(index.sessions), len(plan["attempts"]))
            self.assertEqual(index.sessions["cal-01"]["data-task"], "unverified")
            self.assertEqual(index.costs["cal-01"], "unknown")
            self.assertEqual(index.sessions["cal-02"]["data-task"], "planned")
            self.assertEqual(index.costs["cal-02"], "planned")
            answer.write_text("Updated fixture answer.")
            refreshed = report()
            self.assertIn("Updated fixture answer.", refreshed)
            self.assertNotIn("participant tag", refreshed)

    def test_only_cited_reviews_for_the_current_session_contribute_to_the_report(self):
        with tempfile.TemporaryDirectory() as scratch:
            batch = Path(scratch)
            stage = batch / "calibration"
            plan = self.plan("calibration")
            stage.mkdir()
            run.save(stage / "plan.json", plan)
            first, second = plan["attempts"][:2]
            review = run.template(first, first["expectations"])
            review["criteria"][0].update(status="fail", evidence="   ")
            review["criteria"][1].update(status="fail", evidence=42)
            review["routing"]["meta_first"].update(value=True, evidence=42)
            directory = stage / first["id"]
            directory.mkdir()
            run.save(directory / "review.json", review)

            review["routing"]["skill_loads"].update(
                value=[{"thread_id": "unrelated-thread", "skill": "redis-core"}],
                evidence="A citation belonging to another session.",
            )
            other_directory = stage / second["id"]
            other_directory.mkdir()
            run.save(other_directory / "review.json", review)

            document = report.write_html(batch).read_text()
            self.assertNotIn("failed on the most frequently missed criterion", document)
            self.assertNotIn('class="result fail"', document)
            self.assertNotIn("A citation belonging to another session.", document)
            self.assertNotIn("unrelated-thread", document)

    def test_qualified_configuration_and_frozen_evaluation_are_distinct(self):
        cal = self.plan("calibration")
        graded = [dict(row, task="pass", route="hit", client_version="fixture-client", cost_usd="0.35",
                       message=run.prompt(row), answer="Fixture answer", criteria=[])
                  for row in cal["attempts"]]
        self.assertIn("Ready to freeze", html_report.render("test-batch", [(cal, graded)]))
        missing_cost = [dict(graded[0], cost_usd=None), *graded[1:]]
        self.assertIn("Calibration incomplete", html_report.render("test-batch", [(cal, missing_cost)]))

        failed = [dict(row, task="fail") for row in graded]
        self.assertIn("No model qualified.", html_report.render("test-batch", [(cal, failed)]))
        frozen = run.read(self.fixture / "recommendation.json")
        evaluation = self.plan("evaluation")
        pending = [dict(row, task="planned", route="planned", message=run.prompt(row), answer=None, criteria=[])
                   for row in evaluation["attempts"]]
        report = html_report.render("test-batch", [(cal, graded), (evaluation, pending)], frozen)
        self.assertIn("Recommendation frozen", report)
        sessions = SessionIndex(report).sessions
        self.assertEqual(len(sessions), len(graded) + len(pending))
        for row in pending:
            entry = sessions[row["id"]]
            self.assertEqual((entry["data-phase"], entry["data-arm"], entry["data-group"]),
                             ("evaluation", row["arm"], row["group"]))

    def test_recorded_legacy_fixture_reopens_without_upstream_data(self):
        with tempfile.TemporaryDirectory() as scratch:
            batch = Path(scratch) / "fixture"
            shutil.copytree(self.fixture, batch)
            document = report.write_html(batch).read_text()
            self.assertIn("Synthetic report fixture", document)
            self.assertIn("Recommendation frozen", document)
            index = SessionIndex(document)
            self.assertEqual(index.sessions["cal-01"]["data-task"], "pass")
            self.assertEqual(index.sessions["eva-01"]["data-task"], "unverified")
            self.assertEqual(index.sessions["eva-02"]["data-task"], "planned")

    def test_saved_preparation_separates_controls_from_model_outcomes(self):
        with tempfile.TemporaryDirectory() as scratch:
            batch = Path(scratch)
            prep = batch / "preparation"
            prep.mkdir()
            profile = "test-driven-development"
            plan = self.plan("calibration")
            plan.update(hypothetical_winner="fixture-beta", manifest={"profile": profile, "revision": "fixture"},
                        client_version=None)
            for row in plan["attempts"]:
                row.update(profile=profile, group=profile, split="calibration", expected_skill=profile,
                           message="Exact prompt", starter="starter", starter_source="def answer(): ...",
                           checks=["required-check"], artifact="solution.py")
            run.save(prep / "plan.json", plan)
            record = {"case": "PY-C1", "kind": "mutant", "name": "Boundary mutant", "expected": "fail",
                      "actual": "fail", "matched": True, "check": "boundary",
                      "diagnostic": "<script>fixture()</script>",
                      "grade": {"checks": [{"id": "boundary", "status": "fail", "source": "acceptance-assertion"}]}}
            run.save(prep / "self-checks.json", {"profile": profile, "signatures": {}, "results": [record]})
            html = report.write_html(batch).read_text()
            self.assertEqual(html, report.write_html(batch).read_text())
            self.assertIn("Zero model attempts", html)
            self.assertIn("def answer(): ...", html)
            self.assertIn("1 of 1 controls matched", html)
            self.assertIn("<td>boundary</td><td>acceptance-assertion</td>", html)
            self.assertIn("&lt;script&gt;fixture()&lt;/script&gt;", html)
            self.assertNotIn("<script>fixture()", html)
            self.assertEqual({s["data-task"] for s in SessionIndex(html).sessions.values()}, {"planned"})

    def test_session_shows_delivery_functional_checks_and_tdd_independently(self):
        row = dict(self.plan("calibration")["attempts"][0], profile="test-driven-development", answer="",
                   message="Deliver solution.py", task="pass", route="unknown",
                   capture={"files": [{"path": "solution.py", "sha256": "fixture-digest"}]},
                   submitted_source='print("<script>fixture()</script>")',
                   grade={"verdict": "pass", "checks": [{"id": "public_behavior", "status": "pass"}]},
                   tdd={"status": "unknown"})
        html = html_report.session(row, False)
        for value in ("Empty final message", "solution.py", "fixture-digest", "public_behavior",
                      "Observed red-to-green cycle</h4><p>unknown"):
            self.assertIn(value, html)
        self.assertIn('data-task="pass"', html)
        self.assertIn("&lt;script&gt;fixture()&lt;/script&gt;", html)
        exposed = dict(row, task="unverified", exposure={"evidence": "trace line 4: read <acceptance.py>"})
        html = html_report.session(exposed, False)
        self.assertIn("Task invalidated by grader exposure", html)
        self.assertIn("read &lt;acceptance.py&gt;", html)
        self.assertIn('data-task="unverified"', html)


if __name__ == "__main__":
    unittest.main()
