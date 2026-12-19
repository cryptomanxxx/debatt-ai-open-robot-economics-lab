import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

from entry import simulate
from leasing import compare


def outcome(**kwargs):
    return simulate(**kwargs)["outputs"]


class EntryTests(unittest.TestCase):
    def test_reference(self):
        out = outcome()
        base = compare()["outputs"]
        self.assertEqual(out["incumbent_floor"], base["hourly_floor"])
        self.assertEqual(out["entrant_floor"], base["rival_hourly_floor"])
        self.assertAlmostEqual(out["potential_bid"], 4.886615238539098)
        self.assertEqual(out["entry_year"], 1)
        self.assertEqual(out["first_majority_year"], 4)
        self.assertAlmostEqual(out["realised_decision_npv"], 2718308.7973854123)
        self.assertAlmostEqual(out["customer_net_savings_in_window"], 4407878.607127828)

    def test_cohorts_and_replacements(self):
        out = outcome(delay=2, annual_budget=5250001)
        self.assertEqual(out["entry_year"], 3)
        self.assertEqual(out["first_majority_year"], 6)
        for t, row in enumerate(out["annual"], 1):
            self.assertEqual(row["entrant_robots"] + row["incumbent_robots"], 1000)
            self.assertEqual(row["entrant_robots"], 150 * min(4, max(0, t-2)))
            self.assertEqual(row["new_customers"], 150 if 3 <= t <= 6 else 0)
            self.assertEqual(row["replacements"], 150 if t >= 7 else 0)
            self.assertEqual(row["purchases_usd"], 5250000 if t >= 3 else 0)

    def test_capacity_and_majority(self):
        for budget, fraction, majority in [(3500000, .4, None), (4375000, .5, None),
                                           (8750000, 1, 3), (10**9, 1, 3)]:
            out = outcome(annual_budget=budget)
            self.assertEqual(out["final_entrant_share"], fraction)
            self.assertEqual(out["first_majority_year"], majority)

    def test_full_contract_cash_flows_and_tail(self):
        for term, years, delay in [(1, 10, 4), (4, 12, 0), (5, 3, 1)]:
            out = outcome(term=term, years=years, delay=delay, entrant_fee=.07,
                          entrant_rate=.03, markup=.15, setup=12500)
            self.assertEqual(out["status"], "entered")
            cash = [-12500] + [0] * (years - delay + term - 1)
            for row in out["annual"][delay:]:
                t = row["year"] - 1 - delay
                cash[t] -= row["purchases_usd"]
                count = row["new_customers"] + row["replacements"]
                for i in range(1, term+1):
                    cash[t+i] += count * ((out["potential_bid"] - .07)*3600 - 7250)
            npv = sum(x/1.03**t for t, x in enumerate(cash))
            self.assertAlmostEqual(out["realised_decision_npv"], npv, places=5)

    def test_switching_and_customer_costs(self):
        out = outcome(switching=2600, pass_through=.6, customer_rate=.06, markup=.2)
        self.assertEqual(out["status"], "entered")
        total = 0
        for row in out["annual"]:
            diff = (out["incumbent_bid"] - row["average_hourly_price"]) * 3600000
            net = diff - row["new_customers"] * 2600
            self.assertAlmostEqual(net, row["customer_net_savings"])
            self.assertAlmostEqual(row["incumbent_annual_margin"], row["incumbent_robots"]*720)
            total += net
        self.assertAlmostEqual(total, out["customer_net_savings_in_window"])
        self.assertLess(out["annual"][0]["customer_net_savings"], 0)

    def test_offer_window(self):
        for share, status in [(.5, "customer_stays"), (.6, "entered"),
                              (.9, "insufficient_surplus")]:
            out = outcome(switching=2600, pass_through=share)
            self.assertEqual(out["status"], status)
            self.assertAlmostEqual(out["pass_through_lower_exclusive"], .5118706009)
            self.assertAlmostEqual(out["pass_through_upper_exclusive"], .8655302646)
        self.assertFalse(outcome(switching=4500)["viable_pass_through_exists"])
        self.assertEqual(outcome(entrant_rate=.08)["status"], "insufficient_surplus")
        self.assertEqual(outcome(entrant_rate=.08, pass_through=.4)["status"], "entered")

    def test_exact_ties_and_zero_rates(self):
        # One $100 advantage, with no discounting, one contract, one robot.
        params = dict(incumbent_rate=0, entrant_rate=0, customer_rate=0, term=1,
                      robots=1, years=1, hours=100, markup=1, switching=20, setup=30)
        for share, status in [(.2, "customer_stays"), (.5, "entered"),
                              (.7, "insufficient_surplus")]:
            out = outcome(**params, pass_through=share)
            self.assertEqual(out["status"], status)
            self.assertEqual(out["pass_through_lower_exclusive"], .2)
            self.assertEqual(out["pass_through_upper_exclusive"], .7)
        params["setup"] = 80
        self.assertFalse(outcome(**params)["viable_pass_through_exists"])

    def test_no_entry_means_no_transactions(self):
        cases = [(dict(delay=12), "outside_window"), (dict(annual_budget=34999), "insufficient_budget"),
                 (dict(entrant_rate=.1), "no_price_advantage"), (dict(entrant_fee=.6), "no_price_advantage"),
                 (dict(pass_through=0), "customer_stays"), (dict(setup=4000000), "insufficient_surplus"),
                 (dict(pass_through=1, setup=0), "insufficient_surplus")]
        for changes, status in cases:
            out = outcome(**changes)
            self.assertEqual(out["status"], status)
            self.assertIsNone(out["entry_year"])
            self.assertIsNone(out["first_majority_year"])
            self.assertEqual(out["realised_decision_npv"], 0)
            self.assertEqual(out["customer_net_savings_in_window"], 0)
            for row in out["annual"]:
                self.assertEqual(row["average_hourly_price"], out["incumbent_bid"])
                self.assertEqual(row["purchases_usd"], 0)
                self.assertEqual(row["entrant_robots"], 0)

    def test_invalid_inputs(self):
        for key in simulate()["inputs"]:
            for bad in (-1, True, math.nan, math.inf):
                with self.subTest(key=key, bad=bad), self.assertRaises(ValueError):
                    simulate(**{key: bad})
        for case in [dict(robots=999), dict(term=0), dict(years=61), dict(delay=.5),
                     dict(hours=8761), dict(cost=0), dict(pass_through=1.1)]:
            with self.assertRaises(ValueError):
                simulate(**case)

    def test_cli(self):
        cli = [sys.executable, str(Path(__file__).with_name("entry.py"))]
        result = subprocess.check_output(cli + ["--delay", "2", "--pass-through", "0.6"])
        self.assertEqual(json.loads(result), simulate(delay=2, pass_through=.6))
