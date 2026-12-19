import unittest

from fleet import fleet


def result(**params):
    return fleet(**params)["outputs"]


class FleetTests(unittest.TestCase):
    def test_baseline(self):
        out = result(outage=0, obsolete=0)
        self.assertEqual(out["expected_fleet_surplus"], 560000)
        self.assertEqual(out["expected_fleet_gap"], 0)

    def test_shared_risk(self):
        for size in (1, 100):
            out = result(robots=size, groups=1)
            self.assertEqual(out["probability_of_shortfall"], .145)
            self.assertEqual(out["expected_surplus_per_robot"], 4082.5)
            self.assertEqual(out["expected_gap_per_robot"], 705.5)

    def test_two_independent_groups(self):
        # Only two simultaneous hits create a gap in the four-year state.
        out = result(groups=2, obsolete=0)
        self.assertEqual(out["probability_of_shortfall"], .01)
        self.assertEqual(out["expected_gap_per_robot"], 52)

    def test_obsolescence_floor(self):
        self.assertEqual(result(loss=0)["probability_of_shortfall"], .05)
        self.assertEqual(result(obsolete=1)["probability_of_shortfall"], 1)

    def test_full_outage(self):
        out = result(outage=1, loss=1, obsolete=0)
        self.assertEqual(out["expected_surplus_per_robot"], -16000)

    def test_break_even_is_not_negative(self):
        # 14 of 27 hits remove exactly 5,600 dollars per robot.
        from math import comb
        out = result(robots=27, groups=27, outage=.5, obsolete=0)
        self.assertEqual(out["probability_of_shortfall"],
                         sum(comb(27, k) for k in range(15, 28)) / 2**27)

    def test_pooling_preserves_mean(self):
        for groups in (1, 4, 20, 100):
            self.assertEqual(result(groups=groups)["expected_surplus_per_robot"], 4082.5)

    def test_invalid(self):
        for params in (dict(groups=0), dict(groups=3), dict(robots=True),
                       dict(groups=201, robots=201), dict(loss=2),
                       dict(outage=-1), dict(obsolete=float("nan"))):
            with self.assertRaises(ValueError):
                fleet(**params)
