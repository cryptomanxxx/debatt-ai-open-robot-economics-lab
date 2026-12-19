import unittest

from capital import accumulate


def result(**params):
    return accumulate(**params)["outputs"]


class CapitalTests(unittest.TestCase):
    def test_baseline(self):
        out = result()
        self.assertEqual(out["target_capital"], 6000000)
        self.assertEqual(out["first_month_if_saving_continues"], 364)
        self.assertAlmostEqual(out["monthly_gap_at_cutoff"], 18518.650844529, places=6)
        self.assertFalse(out["covered_at_cutoff"])

    def test_closed_form(self):
        for growth in (-.1, .07, .25):
            r = (1 + growth)**(1 / 12) - 1
            expected = 50000 * (1 + r)**180 + 5000 * ((1 + r)**180 - 1) / r
            actual = result(initial=50000, growth=growth)["capital_at_cutoff"]
            self.assertAlmostEqual(actual / expected, 1, places=12)

    def test_zero_growth_and_last_deposit(self):
        out = result(growth=0, cutoff=1200)
        self.assertEqual(out["first_month_if_saving_continues"], 1200)
        self.assertTrue(out["covered_at_cutoff"])

    def test_month_zero(self):
        out = result(initial=6000000, cutoff=0, horizon=0)
        self.assertEqual(out["first_month_if_saving_continues"], 0)
        self.assertEqual(out["monthly_gap_at_cutoff"], 0)

    def test_unreachable_in_horizon(self):
        self.assertIsNone(result(saving=0)["first_month_if_saving_continues"])

    def test_annual_boundary(self):
        out = result(initial=1000000, income=5350, saving=0, payout=.06,
                     cutoff=12, growth=.07)
        self.assertEqual(out["first_month_if_saving_continues"], 12)
        self.assertTrue(out["covered_at_cutoff"])

    def test_early_crossing_can_reverse(self):
        out = result(initial=6000000, growth=-.1, saving=0, cutoff=12)
        self.assertEqual(out["first_month_if_saving_continues"], 0)
        self.assertFalse(out["covered_at_cutoff"])
        self.assertEqual(out["monthly_gap_at_cutoff"], 2500)

    def test_end_of_month(self):
        self.assertEqual(result(cutoff=1)["capital_at_cutoff"], 5000)

    def test_invalid_inputs(self):
        for args in (dict(growth=-1), dict(saving=-1), dict(initial=float("inf")),
                     dict(payout=0), dict(income=float("nan")), dict(cutoff=True),
                     dict(horizon=179), dict(horizon=1201), dict(cutoff=-1)):
            with self.assertRaises(ValueError):
                accumulate(**args)
