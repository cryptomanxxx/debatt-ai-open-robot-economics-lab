import json
import math
import subprocess
import sys
import unittest
from pathlib import Path

from leasing import compare
from robot import budget


def run_case(**changes):
    return compare(**changes)["outputs"]


class LeaseTests(unittest.TestCase):
    def test_reference(self):
        out = run_case()
        self.assertAlmostEqual(out["hourly_floor"], 5.0809661471)
        self.assertAlmostEqual(out["rival_hourly_floor"], 4.6922643299)
        self.assertAlmostEqual(out["annual_capital_gap"], 1399.3265419453)
        self.assertAlmostEqual(out["parity_hours"], 3898.219887788)
        self.assertEqual(out["extra_whole_hours"], 299)
        self.assertEqual(out["status"], "more_hours_needed")

    def test_zero_rate_recovers_re001(self):
        for hours in (1, 3600, 8760):
            out = run_case(rate=0, hours=hours, fee=1)
            base = budget(hours=hours, fee=1)["outputs"]
            self.assertAlmostEqual(out["hourly_floor"], base["break_even"])
            self.assertEqual(out["annual_capital_charge"], base["renewal"])
        self.assertEqual(run_case(rate=0, resale=5000)["annual_capital_charge"], 7500)

    def test_present_value_independent_check(self):
        for rate in (0, 1e-14, .04, .1, 1):
            for years in (1, 4, 20, 100):
                out = run_case(rate=rate, life=years, resale=4500, fee=.6)
                flow = (out["hourly_floor"] - .6) * 3600 - 7250
                pv = sum(flow / (1 + rate)**t for t in range(1, years+1))
                self.assertAlmostEqual(pv + 4500 / (1 + rate)**years, 35000)
        self.assertAlmostEqual(run_case(resale=35000)["annual_capital_charge"], 3500)

    def test_exact_parity_and_capacity(self):
        for hours in (1, 3600, 8760):
            out = run_case(hours=hours, rival_hours=hours, capacity=hours, rate=.04)
            self.assertEqual(out["minimum_whole_hours"], hours)
            self.assertEqual(out["hourly_gap"], 0)
            self.assertEqual(out["status"], "matches_or_beats")
        self.assertFalse(run_case(capacity=3898)["feasible_within_capacity"])
        self.assertTrue(run_case(capacity=3899)["feasible_within_capacity"])
        self.assertEqual(run_case(capacity=3898)["status"], "above_capacity")
        self.assertLess(run_case(hours=3898)["annual_margin_at_rival_floor"], 0)
        self.assertGreater(run_case(hours=3899)["annual_margin_at_rival_floor"], 0)
        self.assertAlmostEqual(run_case(hours=3900)["annual_margin_at_rival_floor"], 8.352757035)

    def test_fee_absorbs_price(self):
        for fee in (5, 6):
            out = run_case(rival_rate=0, rival_hours=3200, fee=fee)
            self.assertIsNone(out["parity_hours"])
            self.assertIsNone(out["minimum_whole_hours"])
            self.assertIsNone(out["extra_whole_hours"])
            self.assertFalse(out["feasible_within_capacity"])
            self.assertTrue(out["joint_feasible_within_capacity"])

    def test_software_cost_versus_fee(self):
        out = run_case(hours=4200, fee=.60)
        self.assertEqual(out["minimum_whole_hours"], 4470)
        self.assertEqual(out["joint_minimum_whole_hours"], 4282)
        self.assertAlmostEqual(out["fee_ceiling_at_current_hours"], .3371504895)
        self.assertAlmostEqual(out["platform_min_fee"], 1800/4200)
        self.assertFalse(out["joint_feasible_at_current_hours"])
        self.assertFalse(run_case(hours=4281, capacity=4281)["joint_feasible_within_capacity"])
        self.assertTrue(run_case(hours=4282)["joint_feasible_at_current_hours"])
        for fee in (0, .6, 8):
            case = run_case(hours=4200, fee=fee)
            self.assertAlmostEqual(case["annual_margin_at_rival_floor"] + fee*4200 - 1800,
                                   out["joint_annual_margin_at_rival_floor"])
            self.assertEqual(case["joint_minimum_whole_hours"], 4282)
        self.assertEqual(run_case(platform_cost=0)["joint_minimum_whole_hours"], 3899)

    def test_sensitivity(self):
        for rate, no_fee, with_fee in [(0.04, 3600, 4128), (.06, 3698, 4240),
                                      (.08, 3798, 4354), (.10, 3899, 4470),
                                      (.12, 4001, 4588), (.16, 4211, 4829)]:
            for fee, threshold in [(0, no_fee), (.6, with_fee)]:
                self.assertEqual(run_case(rate=rate, fee=fee)["minimum_whole_hours"], threshold)
                self.assertLess(run_case(rate=rate, fee=fee, hours=threshold-1)["annual_margin_at_rival_floor"], 0)
                self.assertGreaterEqual(run_case(rate=rate, fee=fee, hours=threshold)["annual_margin_at_rival_floor"], 0)

    def test_bad_inputs(self):
        for key in compare()["inputs"]:
            for bad in (math.inf, math.nan, -1, True):
                with self.subTest(key=key, bad=bad), self.assertRaises(ValueError):
                    compare(**{key: bad})
        for case in [dict(cost=0), dict(rate=1.01), dict(life=2.5), dict(life=0),
                     dict(resale=35001), dict(resale=35000, fixed=0), dict(hours=0),
                     dict(hours=3601, capacity=3600), dict(rival_hours=8761)]:
            with self.assertRaises(ValueError):
                compare(**case)

    def test_cli_json(self):
        cli = [sys.executable, str(Path(__file__).with_name("leasing.py"))]
        raw = subprocess.check_output(cli + ["--hours", "4200", "--fee", "0.60"])
        self.assertEqual(json.loads(raw), compare(hours=4200, fee=.60))
