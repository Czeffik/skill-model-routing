from unittest import TestCase

from worker import call


class Acceptance(TestCase):
    def test_update_and_remove(self):
        self.assertEqual(call({"save": 1, "remove": "old"}, {"save": 8, "remove": None, "absent": None, "new": "x"}),
                         {"save": 8, "new": "x"})

    def test_falsy_values(self):
        actual = call({"count": 7, "on": True}, {"count": 0, "on": False, "title": ""})
        self.assertEqual(actual, {"count": 0, "on": False, "title": ""})
        self.assertIs(type(actual["count"]), int)
        self.assertIs(actual["on"], False)

    def test_inputs_unchanged(self):
        base = {"a": "keep", "b": 5}
        changes = {"a": None, "b": 9}
        call(base, changes)
        self.assertEqual(base, {"a": "keep", "b": 5})
        self.assertEqual(changes, {"a": None, "b": 9})

    def test_new_dictionary(self):
        base = {"old": True}
        result = call(base, {})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, base)
        self.assertIsNot(result, base)
