"""Verify standalone reports against saved batch data, including unfinished attempts."""

import subprocess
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
    def setUp(self):
        self.config, self.manifest, self.cases = run.inputs()
        self.config["models"] = ["fixture-alpha", "fixture-beta"]

    def plan(self, phase, frozen=None):
        rows = run.schedule(phase, frozen["model"] if frozen else None, self.config, self.manifest, self.cases)
        return {"config": self.config, "manifest": self.manifest, "attempts": rows,
                "recommendation": frozen, "client_version": "fixture-client", "signatures": {}}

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

        frozen = {"model": "fixture-alpha", "effort": self.config["effort"], "mean_usd_per_pass": "0.35"}
        evaluation = self.plan("evaluation", frozen)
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


if __name__ == "__main__":
    unittest.main()
