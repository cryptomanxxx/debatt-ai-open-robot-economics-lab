import unittest

from demand import demand
from wealth import experiment


def outputs(**kwargs):
    return demand(**kwargs)["outputs"]


class DemandTests(unittest.TestCase):
    def test_baseline(self):
        base = outputs()["baseline"]
        self.assertEqual(base["orders"], 30000)
        self.assertEqual(base["robot_hours"], 1500)

    def test_accounting(self):
        for row in outputs().values():
            self.assertEqual(row["wage_income"] + row["dividends"], 3000000)
            self.assertAlmostEqual(row["orders"] * 100, row["demand_at_base_price"])

    def test_link_to_wealth(self):
        for month in (0, 180, 360):
            data = outputs(month=month)
            for name in ("equal", "concentrated"):
                self.assertEqual(data[name]["top_10_share"], experiment(month)[name]["top_10_share"])

    def test_equal_propensities(self):
        rows = outputs(top_mpc=.9)
        for row in rows.values():
            self.assertAlmostEqual(row["robot_hours"], 1500)

    def test_direction_can_reverse(self):
        for top, lower in ((.5, .9), (.9, .5)):
            rows = outputs(top_mpc=top, lower_mpc=lower)
            diff = rows["concentrated"]["orders"] - rows["equal"]["orders"]
            self.assertGreater(diff * (top - lower), 0)

    def test_price_affects_household_orders_only(self):
        rows = outputs(shift=0, price_ratio=.5, elasticity=1)
        self.assertEqual(rows["equal"]["orders"], 57000)
        self.assertEqual(rows["baseline"]["orders"], 30000)

    def test_zero_elasticity(self):
        self.assertEqual(outputs(price_ratio=.5, elasticity=0), outputs())

    def test_productivity(self):
        for row in outputs(productivity=40).values():
            self.assertAlmostEqual(row["orders"], row["robot_hours"] * 40)

    def test_zero_demand(self):
        for row in outputs(wages=0, other=0).values():
            self.assertEqual(row["robot_hours"], 0)

    def test_invalid_inputs(self):
        for args in (dict(price=0), dict(shift=1.01), dict(month=-1),
                     dict(other=-1), dict(productivity=False), dict(wages=float("nan")),
                     dict(top_mpc=float("inf")), dict(elasticity=-1)):
            with self.assertRaises(ValueError):
                outputs(**args)
