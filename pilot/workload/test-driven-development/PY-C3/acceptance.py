from unittest import TestCase

from worker import call


class Acceptance(TestCase):
    def test_exact_fill(self):
        self.assertEqual(call([1, 5, 3], 6), [[1, 5], [3]])

    def test_order_at_overflow(self):
        self.assertEqual(call([4, 3, 2, 1, 4], 6), [[4], [3, 2, 1], [4]])

    def test_single_item(self):
        self.assertEqual(call([5], 5), [[5]])

    def test_empty(self):
        self.assertEqual(call([], 4), [])
