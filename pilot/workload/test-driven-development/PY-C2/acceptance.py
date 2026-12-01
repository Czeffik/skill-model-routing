from unittest import TestCase

from worker import call


class Acceptance(TestCase):
    def test_order_and_interleaving(self):
        actual = call([("pear", -1, "ready"), ("fig", 1, "held"), ("pear", -3, "stale"), ("fig", 5, "sent")])
        self.assertEqual(actual, {"pear": "ready", "fig": "sent"})
        self.assertIsInstance(actual, dict)

    def test_later_tie(self):
        self.assertEqual(call([("a", 9, "first"), ("b", 2, "fresh"), ("a", 9, "later")]),
                         {"a": "later", "b": "fresh"})

    def test_empty(self):
        self.assertEqual(call([]), {})
