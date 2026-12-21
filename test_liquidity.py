import unittest
from fractions import Fraction as F
from liquidity import P, CASH, deficit, transitions, sweep
from robot import budget


class LiquidityTests(unittest.TestCase):
    def test_baseline(self):
        base = budget()["outputs"]
        self.assertEqual(CASH, (base["surplus"],
                               base["surplus"] - base["revenue"]/2))
        self.assertEqual((1-P)*CASH[0] + P*CASH[1], 4520)

    def test_stationarity_and_boundary(self):
        for q in (F(0), F(1,10), F(1,2), F(9,10), F(1)):
            t = transitions(q)
            self.assertEqual((1-P)*t[0][1] + P*t[1][1], P)
            self.assertEqual(deficit(1, 5199, q), P)
            self.assertEqual(deficit(1, 5200, q), 0)

    def test_grid(self):
        self.assertEqual(sweep()["exact_cross_checks"], 36)

    def test_maximum_loss_buffer(self):
        self.assertEqual(deficit(8, 8*5200, F(9,10)), 0)

if __name__ == "__main__":
    unittest.main()
