from unittest import TestCase

from worker import call


class Acceptance(TestCase):
    def test_existing_cursor(self):
        self.assertEqual(call([2, 5, 7, 9], 5, 1), [7])

    def test_missing_cursor(self):
        self.assertEqual(call([-3, 2, 7], 1, 3), [2, 7])

    def test_beginning(self):
        self.assertEqual(call([-5, 2, 4], None, 2), [-5, 2])

    def test_zero_cursor(self):
        self.assertEqual(call([-3, 0, 4], 0, 2), [4])

    def test_zero_limit(self):
        self.assertEqual(call([2, 3], None, 0), [])

    def test_empty_and_final_page(self):
        self.assertEqual(call([], None, 5), [])
        self.assertEqual(call([3, 5, 9], 5, 3), [9])
        self.assertEqual(call([3, 5, 9], 9, 3), [])
