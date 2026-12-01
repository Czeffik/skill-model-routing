"""Verify the boundary between a failed assertion and a damaged verifier."""

import unittest
from workload.grade_typescript import _check_results


class TypeScriptDiagnosticsTest(unittest.TestCase):
    def grade(self, output, exit_code=2):
        run = dict(status='completed', exit_code=exit_code, stdout=output)
        return _check_results(run, {4: ('exact', None), 8: ('invalid-assignment', 'TS2322')})

    def test_negative_assignment_requires_the_declared_error_on_its_line(self):
        verdict, _, checks = self.grade('assertions.ts(8,3): error TS2322: Type mismatch.')
        self.assertEqual(verdict, 'pass')
        self.assertEqual(checks[-1]['diagnostic'], 'TS2322')
        self.assertEqual(self.grade('', 0)[0], 'fail')
        self.assertEqual(self.grade('assertions.ts(8,3): error TS2339: Missing property.')[0], 'fail')

    def test_submission_and_grader_errors_have_different_verdicts(self):
        self.assertEqual(self.grade('src/solution.ts(1,1): error TS1005: Missing syntax.')[0], 'fail')
        self.assertEqual(self.grade('assertions.ts(8,1): error TS1005: Missing syntax.')[0], 'unverified')
        self.assertEqual(self.grade('assert.ts(1,1): error TS1005: Missing syntax.')[0], 'unverified')
        self.assertEqual(self.grade('error TS5023: Unknown compiler option.')[0], 'unverified')
        self.assertEqual(self.grade('', 2)[0], 'unverified')
