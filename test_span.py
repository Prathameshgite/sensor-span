import io
import unittest
from span import summarize, samples


class Tests(unittest.TestCase):
    def test_irregular_spacing(self):
        result = summarize([(0, 10), (1, 20), (4, 90)], 3, 10)
        self.assertEqual(result, (17.5, 4, 0, 3))

    def test_stale_reading(self):
        self.assertEqual(summarize([(5, 3), (15, 0)], 2, 1), (3, 2, 8, 2))

    def test_last_value_has_no_duration(self):
        self.assertEqual(summarize([(4, -1), (6, 100)], 2, -1), (-1, 2, 0, 0))

    def test_gaps_add_up(self):
        result = summarize([(2, 0), (9, 10), (14, 0)], 3, 5)
        self.assertEqual(result, (5, 6, 6, 3))

    def test_bad_times(self):
        for end in [0, 1, -1]:
            with self.assertRaises(ValueError):
                summarize([(1, 0), (end, 1)], 2, 0)

    def test_bad_readings(self):
        for text in ["NaN", "inf", "abc", "2,3"]:
            with self.assertRaises(ValueError):
                summarize(samples(io.StringIO("second,value\n0,1\n1," + text)), 2, 0)

    def test_short_trace(self):
        for rows in [[], [(1, 5)]]:
            with self.assertRaises(ValueError):
                summarize(rows, 1, 0)

    def test_bad_parameters(self):
        for age, limit in [(0, 1), (-1, 2), (2, float("nan"))]:
            with self.assertRaises(ValueError):
                summarize([(0, 2), (1, 1)], age, limit)
