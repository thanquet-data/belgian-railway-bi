"""Synthetic aggregate fixtures only."""
import unittest
from scripts.export_web import pool


class WebExportsTest(unittest.TestCase):
    def test_pooled_rates_and_positive_minutes(self):
        arrivals, major, seconds, positive = pool([
            [100, 4, 600, 2], [900, 9, 600, 8]])
        self.assertEqual(major / arrivals, 0.013)
        self.assertEqual(seconds / positive / 60, 2)

    def test_null_sum_and_measured_zero(self):
        self.assertEqual(pool([[None, 0], [None, 0]]), [None, 0])
        self.assertEqual(pool([[None, 0], [90, 1]]), [90, 1])

    def test_empty_selection(self):
        self.assertEqual(pool([]), [])

    def test_distinct_points_and_threshold(self):
        monthly = [{"A": [500, 20]}, {"A": [500, 20], "B": [999, 100]}]
        points = set().union(*monthly)
        self.assertEqual(len(points), 2)
        totals = {k: pool(m[k] for m in monthly if k in m) for k in points}
        self.assertEqual([k for k, (n, b) in totals.items() if n >= 1000 and b*25 >= n], ["A"])
