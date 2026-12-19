import unittest
from itertools import product

from economy import simulate


class EconomyTests(unittest.TestCase):
    def test_accounting_grid(self):
        for adoption, fee, life, grant, transfer in product(
                (0, .5, 1), (0, 200), (1, 4), (0, .1), (0, .8)):
            model = simulate(years=30, adoption=adoption, platform_fee=fee,
                             life=life, share_grant=grant, cash_transfer=transfer,
                             outage_year=10, outage_loss=1)
            prev_firm, prev_book, prev_robots = 10e6, 0, 0
            prev_lower, prev_top = 30e6, 10e6
            for row in model["years"]:
                self.assertAlmostEqual(row["money_error"], 0, delta=1e-5)
                self.assertAlmostEqual(row["household_net_wealth"], model["initial_money"]
                                       + row["capital_book"], delta=1e-5)
                for k in ("firm_cash", "lower_cash", "top_cash", "installed_robots", "capital_book"):
                    self.assertGreaterEqual(row[k], -1e-6)
                self.assertAlmostEqual(row["capital_book"], prev_book - row["depreciation"]
                                       + row["investment"], delta=1e-5)
                self.assertAlmostEqual(row["installed_robots"], prev_robots * (1 - 1/life)
                                       + row["investment"]/row["installed_cost_per_robot"], places=8)
                self.assertAlmostEqual(row["firm_cash"], prev_firm + row["profit"]
                                       + row["depreciation"] - row["investment"]
                                       - row["dividends"], delta=1e-5)
                self.assertAlmostEqual(row["lower_cash"], prev_lower - row["lower_consumption"]
                                       + row["lower_income"], delta=1e-5)
                self.assertAlmostEqual(row["top_cash"], prev_top - row["top_consumption"]
                                       + row["top_income"], delta=1e-5)
                self.assertAlmostEqual(row["sales"], row["lower_consumption"] + row["top_consumption"],
                                       delta=1e-5)
                self.assertAlmostEqual(row["dividends"], row["lower_dividend"] + row["top_dividend"],
                                       delta=1e-5)
                self.assertLessEqual(row["fulfilled_orders"], row["desired_orders"] + 1e-6)
                self.assertLessEqual(row["labor_units"], 90 * 1800 * 5 + 1e-6)
                prev_firm, prev_book, prev_robots = row["firm_cash"], row["capital_book"], row["installed_robots"]
                prev_lower, prev_top = row["lower_cash"], row["top_cash"]

    def test_no_automation(self):
        for row in simulate(adoption=0)["years"]:
            self.assertEqual(row["robot_hours"], 0)
            self.assertEqual(row["investment"], 0)
            self.assertEqual(row["installed_robots"], 0)

    def test_installation_lag(self):
        a, b = simulate(years=2)["years"]
        self.assertEqual(a["robot_hours"], 0)
        self.assertGreater(a["investment"], 0)
        self.assertGreater(b["robot_hours"], 0)

    def test_full_outage(self):
        a = simulate(years=12, outage_year=10, outage_loss=1)["years"]
        self.assertGreater(a[8]["robot_hours"], 0)
        self.assertEqual(a[9]["robot_hours"], 0)
        self.assertGreater(a[10]["robot_hours"], 0)

    def test_share_transfer(self):
        a = simulate(share_grant=.1)["years"]
        b = simulate()["years"]
        for r, s in zip(a, b):
            self.assertAlmostEqual(r["top_claim_share"], s["top_claim_share"] * .9**r["year"])
        self.assertEqual(a[0]["sales"], b[0]["sales"])
        self.assertGreater(a[-1]["sales"], b[-1]["sales"])

    def test_cash_transfer_not_grant(self):
        a = simulate(years=2, cash_transfer=1)["years"]
        b = simulate(years=2)["years"]
        self.assertEqual(a[0]["top_claim_share"], b[0]["top_claim_share"])
        self.assertAlmostEqual(a[0]["lower_dividend"], a[0]["dividends"]*.9)

    def test_zero_spending(self):
        for row in simulate(lower_mpc=0, top_mpc=0, cash_draw=0)["years"]:
            self.assertEqual(row["sales"], 0)
            self.assertEqual(row["investment"], 0)
            self.assertEqual(row["dividends"], 0)

    def test_invalid(self):
        for kwargs in (dict(years=True), dict(life=0), dict(adoption=2),
                       dict(share_grant=-1), dict(top_mpc=float("nan")),
                       dict(outage_year=31), dict(outage_loss=1.1)):
            with self.assertRaises(ValueError):
                simulate(**kwargs)

    def test_fractional_cli_parameters(self):
        import json
        import subprocess
        import sys
        from pathlib import Path

        result = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("economy.py")),
             "--years", "2", "--share-grant", "0.1", "--cash-transfer", "0.8",
             "--platform-fee", "20.5", "--life", "3.5", "--outage-year", "2"],
            check=True, capture_output=True, text=True)
        data = json.loads(result.stdout)
        self.assertEqual(data, simulate(years=2, share_grant=.1, cash_transfer=.8,
                                        platform_fee=20.5, life=3.5, outage_year=2))
