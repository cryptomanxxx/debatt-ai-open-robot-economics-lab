import unittest

from robot import budget


class BudgetTests(unittest.TestCase):
    def test_baseline(self):
        out = budget()["outputs"]
        self.assertEqual(out["operating_cash"], 14350)
        self.assertEqual(out["renewal"], 8750)
        self.assertEqual(out["surplus"], 5600)

    def test_transfer(self):
        out = budget(fee=1)["outputs"]
        self.assertEqual(out["surplus"], 2000)
        self.assertEqual(out["surplus"] + out["platform_charge"], 5600)

    def test_short_life(self):
        self.assertEqual(budget(life=2)["outputs"]["surplus"], -3150)
        self.assertEqual(budget(life=2, fee=1)["outputs"]["surplus"], -6750)

    def test_zero_hours(self):
        out = budget(hours=0)["outputs"]
        self.assertIsNone(out["break_even"])
        self.assertEqual(out["surplus"], -16000)

    def test_break_even(self):
        for hours in (100, 3600, 8760):
            price = budget(hours=hours, fee=2)["outputs"]["break_even"]
            self.assertAlmostEqual(budget(hours=hours, fee=2, price=price)["outputs"]["surplus"], 0)

    def test_invalid(self):
        for kwargs in (dict(hours=8761), dict(life=0), dict(fee=-1),
                       dict(cost=float("nan")), dict(price=float("inf"))):
            with self.assertRaises(ValueError):
                budget(**kwargs)
