import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

import competition
import entry


def run(**kwargs):
    return competition.simulate(**kwargs)["outputs"]


class CompetitionTests(unittest.TestCase):
    def test_reference(self):
        out = run()
        year = out["annual"][-1]
        self.assertEqual(out["status"], "entered")
        self.assertAlmostEqual(out["customer_net_savings_in_window"], 25057219.46538253)
        self.assertAlmostEqual(out["realised_decision_npv"], 3815321.00137728)
        self.assertEqual(year["incumbent_price_loss"], 864000)
        self.assertEqual(year["incumbent_volume_loss"], 1296000)
        self.assertAlmostEqual(year["entrant_annual_margin"], 419797.9625836)
        self.assertAlmostEqual(year["average_hourly_price"], 4.964355602)

    def test_zero_response_replicates_entry(self):
        for case in [dict(markup=.60), dict(markup=0, switching=2600),
                     dict(markup=.25, annual_budget=3500000, term=5, years=9),
                     dict(markup=.1, setup=10**9), dict(markup=0, entrant_fee=1)]:
            old = entry.simulate(**case)["outputs"]
            new = run(response=0, **case)
            for key in ["status", "final_entrant_share", "realised_decision_npv",
                        "customer_net_savings_in_window"]:
                self.assertEqual(old[key], new[key])
            for expected, actual in zip(old["annual"], new["annual"], strict=True):
                for key, value in expected.items():
                    self.assertEqual(actual[key], value)

    def test_no_markup_leaves_no_room_to_cut(self):
        for response in [.25, .5, 1]:
            self.assertEqual(run(markup=0, response=response), run(markup=0, response=0))

    def test_vintages_lock_prices(self):
        out = run()
        path = out["annual"]
        self.assertEqual(path[3]["incumbent_bid"], out["incumbent_floor"])
        self.assertGreater(path[5]["incumbent_margin_per_hour"], 0)
        self.assertEqual(path[6]["incumbent_margin_per_hour"], 0)
        for t, row in enumerate(path):
            contracts = path[max(0, t-3):t+1]
            old = 1000 - 250 * len(contracts)
            value = old * out["initial_price"]
            for deal in contracts:
                value += 150 * deal["entrant_bid"] + 100 * deal["incumbent_bid"]
            self.assertAlmostEqual(row["average_hourly_price"], value / 1000)

    def test_matching_and_rebidding(self):
        out = run(response=1)
        self.assertEqual(out["first_win_year"], 2)
        self.assertEqual(out["annual"][0]["incumbent_bid"], out["annual"][0]["entrant_bid"])
        self.assertEqual(out["annual"][4]["new_customers"], 150)
        self.assertEqual(out["annual"][5]["replacements"], 150)
        self.assertEqual(out["final_entrant_share"], .60)
        held = run(response=1, hold_bid=True)
        self.assertEqual(held["status"], "customer_stays")
        self.assertEqual(held["customer_net_savings_in_window"], 0)
        self.assertTrue(all(x["entrant_bid"] is None for x in held["annual"]))

    def test_switching_and_retention(self):
        out = run(switching=2600)
        self.assertEqual(out["final_entrant_share"], .15)
        self.assertEqual(out["annual"][-1]["incumbent_robots"], 850)
        self.assertEqual([x["replacements"] for x in out["annual"]], [0]*4 + [150,0,0,0]*2)
        self.assertEqual(out["annual"][-1]["incumbent_annual_margin"], 0)
        self.assertEqual(run(switching=2600, response=.75)["status"], "customer_stays")

    def test_exact_ties(self):
        case = dict(years=1, term=1, robots=1, incumbent_rate=0, entrant_rate=0,
                    customer_rate=0, markup=1, hours=100, setup=0)
        self.assertEqual(run(**case, switching=25)["status"], "customer_stays")
        self.assertEqual(run(**case, switching=24)["status"], "entered")
        case["setup"] = 50
        out = run(**case)
        self.assertEqual(out["status"], "insufficient_surplus")
        self.assertEqual(out["conditional_contract_pv"], 50)
        self.assertEqual(out["annual"][0]["incumbent_bid"], out["initial_price"])

    def test_launch_value_from_cash_flows(self):
        for response in (0, .5, 1):
            out = run(response=response, years=7, entrant_fee=.03)
            self.assertEqual(out["status"], "entered")
            cash = [-1000000] + [0]*10
            for t, x in enumerate(out["annual"]):
                count = x["new_customers"] + x["replacements"]
                cash[t] -= count * 35000
                for j in range(1, 5):
                    cash[t+j] += count * ((x["entrant_bid"] - .03)*3600 - 7250)
            npv = sum(v / 1.04**t for t, v in enumerate(cash))
            self.assertAlmostEqual(npv, out["realised_decision_npv"], places=5)

    def test_market_accounts(self):
        for opts in [dict(), dict(switching=2600), dict(hold_bid=True),
                     dict(annual_budget=8750000), dict(annual_budget=0), dict(term=1)]:
            out = run(**opts)
            total = 0
            for x in out["annual"]:
                self.assertEqual(x["incumbent_robots"] + x["entrant_robots"], 1000)
                self.assertAlmostEqual(x["incumbent_annual_margin"] + x["incumbent_price_loss"]
                                       + x["incumbent_volume_loss"], out["baseline_incumbent_margin"])
                saving = (out["initial_price"] - x["average_hourly_price"]) * 3600000
                total += saving - x["new_customers"] * opts.get("switching", 0)
                for side in ("incumbent", "entrant"):
                    if x[side+"_robots"] == 0:
                        self.assertIsNone(x[side+"_margin_per_hour"])
                    else:
                        self.assertGreaterEqual(x[side+"_margin_per_hour"], 0)
            self.assertAlmostEqual(total, out["customer_net_savings_in_window"], places=5)

    def test_invalid_inputs(self):
        for name in competition.simulate()["inputs"]:
            for bad in (math.inf, math.nan, -1):
                with self.subTest(key=name, bad=bad), self.assertRaises(ValueError):
                    run(**{name: bad})
        for case in [dict(response=1.1), dict(cost=0), dict(term=0), dict(years=61),
                     dict(robots=999), dict(hold_bid=1), dict(pass_through=True)]:
            with self.assertRaises(ValueError):
                run(**case)

    def test_cli(self):
        script = str(Path(__file__).with_name("competition.py"))
        raw = subprocess.check_output([sys.executable, script, "--hold-bid", "--response", "1"])
        self.assertEqual(json.loads(raw), competition.simulate(hold_bid=True, response=1))
