import unittest

from transition import Cohort, example, transition


def summary(*rows, **kwargs):
    return transition(rows, **kwargs)["outputs"]


class TransitionTests(unittest.TestCase):
    def test_household_weights(self):
        out = summary(Cohort(3, 0, 0, 0), Cohort(1, 12000000, 0, 0))
        self.assertEqual(out["coverage_share"], .25)
        self.assertEqual(out["mean_monthly_gap"], 18750)
        self.assertEqual(out["mean_gap_among_uncovered"], 25000)

    def test_last_deposit_counts(self):
        out = summary(Cohort(1, 0, 5000, 1199), Cohort(1, 0, 5000, 1200), growth=0)
        self.assertEqual(out["covered_at_loss"], 1)
        self.assertEqual(out["ever_reached_by_loss"], 1)

    def test_reversal(self):
        out = summary(Cohort(2, 6000000, 0, 12), growth=-.1)
        self.assertEqual(out["ever_reached_by_loss"], 2)
        self.assertEqual(out["covered_at_loss"], 0)
        self.assertEqual(out["mean_gap_among_uncovered"], 2500)

    def test_no_uncovered(self):
        out = summary(Cohort(1, 6000000, 0, 0))
        self.assertIsNone(out["mean_gap_among_uncovered"])
        self.assertEqual(out["mean_monthly_gap"], 0)

    def test_split_invariance(self):
        a = Cohort(1, 50000, 3000, 120)
        self.assertEqual(summary(a, a), summary(a._replace(count=2)))

    def test_timing_only(self):
        early, late = example(60), example(180)
        self.assertEqual(len(early), 15)
        self.assertEqual([x._replace(month=x.month + 120) for x in early], late)
        self.assertLess(summary(*early)["coverage_share"], summary(*late)["coverage_share"])

    def test_invalid_cohorts(self):
        for rows in ([], [Cohort(True, 0, 0, 0)], [Cohort(0, 0, 0, 0)],
                     [Cohort(1, 0, 0, 1201)], [Cohort(1, -1, 0, 0)],
                     [Cohort(1, 0, float("nan"), 1)], [Cohort(10**12, 0, 0, 0)] * 2):
            with self.assertRaises(ValueError):
                transition(rows)

    def test_example_limits(self):
        self.assertEqual(example(1080)[-1].month, 1200)
        for start in (-1, 1081, True):
            with self.assertRaises(ValueError):
                example(start)
