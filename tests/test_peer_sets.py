import unittest
from semantics import peer_sets as u


class Test(unittest.TestCase):
    def test_counterexample(self):
        self.assertEqual(u.offer([0, 0, 0, 7], None)["expanded"], [0, 7])
        self.assertIsNone(u.offer([0, 0, 7, 7], None)["expanded"])
        self.assertEqual(u.offer([1, 1, 1, 1], [1, 2])["expanded"], [1])

    def test_overfit(self):
        # A generous validator accepts the right focal answer but creates an incorrect alternative.
        counts = u.count([(0, [0, 7], [0]), (0, [0, 7], [0, 7]), (7, [0, 7], [0]), (7, None, None)])
        self.assertEqual(
            [counts[k] for k in ["n", "over", "correct_accepted", "false_accept", "exact", "omit"]],
            [4, 2, 2, 1, 1, 1],
        )

    def test_missing(self):
        counts = u.count([(3, None, [3]), (5, [4], None), (2, [1, 2], [1, 8])])
        self.assertEqual(
            [counts[k] for k in ["under", "over", "both", "unknown_alarm", "false_accept"]],
            [1, 1, 1, 1, 1],
        )

    def test_missing_arm(self):
        skipped = u.count([(1, None, [2]), (3, None, [3, 5])])
        self.assertEqual(
            (len(skipped), skipped["omit"], skipped["hit"], skipped["over"]), (17, 2, 0, 0)
        )

    def test_no_observed_value(self):
        import inspect

        self.assertEqual(list(inspect.signature(u.offer).parameters), ["peers", "doc"])
        with self.assertRaises(ValueError):
            u.offer([0, 0, True, 1], None)
