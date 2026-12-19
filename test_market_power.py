import unittest

from market_power import bargain
from hardware_software import compare


def result(**params):
    return bargain(**params)["outputs"]


class MarketTests(unittest.TestCase):
    def test_no_rivals(self):
        self.assertEqual(result()["incumbent_payment"], 2700)
        self.assertEqual(result(weight=1)["fleet_change"], 0)
        self.assertEqual(result(weight=0)["incumbent_profit"], 0)

    def test_best_bid(self):
        for bids in ([3000, 2000], [2000, 3000], [2000]):
            self.assertEqual(result(bids=bids)["incumbent_payment"], 1900)

    def test_lock_in_capped_by_exit(self):
        for switching, payment in [(0, 1900), (1200, 2500), (1600, 2700), (5000, 2700)]:
            out = result(bids=[2000], switching=switching)
            self.assertEqual(out["incumbent_payment"], payment)
            self.assertGreaterEqual(out["fleet_change"], out["fleet_outside_gain"])

    def test_rival_wins(self):
        out = result(bids=[1200], switching=100)
        self.assertEqual(out["choice"], "rival")
        self.assertIsNone(out["incumbent_payment"])
        self.assertEqual(out["incumbent_profit"], 0)
        self.assertEqual(out["fleet_change"], 2300)

    def test_tie(self):
        self.assertEqual(result(bids=[1800])["choice"], "incumbent")

    def test_exit(self):
        for h in (0, 3200, 3600, 3700):
            out = result(assisted_hours=h)
            self.assertEqual(out["choice"], "unassisted")
            self.assertEqual(out["fleet_change"], 0)
            self.assertIsNone(out["incumbent_hourly_fee"])

    def test_matches_re002(self):
        for w in (0, .3, 1):
            out = result(weight=w, bids=[2100])
            budget = compare(fee=out["incumbent_hourly_fee"])["outputs"]
            self.assertAlmostEqual(out["fleet_change"], budget["fleet_change"])
            self.assertAlmostEqual(out["incumbent_profit"], budget["platform_surplus"])

    def test_invalid(self):
        for args in (dict(weight=1.1), dict(weight=-1), dict(bids=[float("nan")]),
                     dict(switching=-1), dict(bids=[-5]), dict(hours=8761)):
            with self.assertRaises(ValueError):
                bargain(**args)
