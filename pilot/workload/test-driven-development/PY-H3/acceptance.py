from unittest import TestCase

from worker import call


class Acceptance(TestCase):
    def test_repeated_labels(self):
        self.assertEqual(call([("a", 1), ("b", 2), ("a", 2)]), ["a", "b", "b", "a", "a"])

    def test_zero_counts(self):
        self.assertEqual(call([("x", 0), ("y", 1), ("z", 0)]), ["y"])

    def test_strings_as_labels(self):
        self.assertEqual(call([("", 2), ("long", 2)]), ["", "", "long", "long"])

    def test_empty(self):
        self.assertEqual(call([]), [])
