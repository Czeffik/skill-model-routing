from unittest import TestCase

from worker import call


class Acceptance(TestCase):
    def test_unsorted_nested_and_disjoint(self):
        actual = call([(10, 11), (2, 6), (4, 5), (1, 3)])
        self.assertIsInstance(actual, list)
        self.assertEqual(len(actual), 2)
        for pair, expected in zip(actual, [(1, 6), (10, 11)]):
            self.assertIn(pair, [expected, list(expected)])

    def test_touching(self):
        actual = call([(2, 4), (4, 8), (8, 9)])
        self.assertIn(actual, [[(2, 9)], [[2, 9]]])

    def test_empty_new_list(self):
        original = []
        actual = call(original)
        self.assertEqual(actual, [])
        self.assertIsNot(actual, original)

    def test_input_unchanged(self):
        windows = [[7, 9], [1, 4], [3, 5]]
        call(windows)
        self.assertEqual(windows, [[7, 9], [1, 4], [3, 5]])
