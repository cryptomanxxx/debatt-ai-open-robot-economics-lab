import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

import leasing
import scale


def run(**kwargs):
    return scale.simulate(**kwargs)["outputs"]


class ScaleTests(unittest.TestCase):
    def test_reference_reproduces_leasing(self):
        for rate in (0, .04, .1):
            o = run(robots=100, limit=100, rate=rate)
            base = leasing.compare(rate=rate)["outputs"]
            self.assertEqual(o["selected"]["hourly_floor"], base["hourly_floor"])
            self.assertEqual(o["rival_reference"]["hourly_floor"], base["rival_hourly_floor"])
            self.assertEqual(o["selected"]["annual_operations"], 725000)

    def test_different_objectives(self):
        o = run()
        self.assertEqual(o["minimum_hourly_cost"]["robots"], 900)
        self.assertEqual(o["minimum_hourly_cost"]["unserved_hours"], 190000)
        self.assertEqual(o["profitable_choice"]["robots"], 952)
        self.assertEqual(o["profitable_choice"]["unserved_hours"], 2800)
        self.assertAlmostEqual(o["best_surplus_including_no_launch"], 1905246.7571644)
        self.assertEqual(o["full_demand_minimum_cost"]["robots"], 953)
        self.assertEqual(o["full_demand_minimum_cost"]["unserved_hours"], 0)
        self.assertAlmostEqual(o["profitable_choice"]["annual_surplus"] -
                               o["full_demand_minimum_cost"]["annual_surplus"], 937.33031674)

    def test_step_and_incremental_discount(self):
        a,b = [run(robots=n, limit=101)["selected"] for n in (100,101)]
        self.assertEqual(b["teams"], 2)
        self.assertEqual(b["installed_capital"] - a["installed_capital"], 31500)
        self.assertEqual(b["annual_operations"] - a["annual_operations"], 80000)
        self.assertGreater(b["hourly_floor"], a["hourly_floor"])

    def test_competitive_ranges(self):
        self.assertEqual(run()["competitive_size_ranges"], [[249, 1004]])
        self.assertEqual(run(discount=0)["competitive_size_ranges"], [])
        self.assertEqual(run(rate=.04)["competitive_size_ranges"], [[100, 100], [124, 1098]])
        for n in (248, 249, 1004, 1005):
            self.assertEqual(run(robots=n, limit=1005)["matches_reference"], 249 <= n <= 1004)

    def test_demand_threshold(self):
        cutoff = run()["minimum_hours_to_match"]
        self.assertEqual(cutoff, 3398732)
        self.assertFalse(run(demand=cutoff-1)["matches_reference"])
        self.assertTrue(run(demand=cutoff)["matches_reference"])
        self.assertLess(run(demand=3600000)["selected"]["hourly_floor"],
                        run(demand=3300000)["selected"]["hourly_floor"])

    def test_same_size_and_cost_components(self):
        for kw in [dict(), dict(demand=50000), dict(rate=0, rival_rate=.1),
                   dict(reference=240, threshold=30, robots=301, team_size=27)]:
            o = run(**kw)
            a, b = o["selected"], o["rival_reference"]
            self.assertAlmostEqual(sum(o["floor_gap_components"].values()),
                                   a["hourly_floor"] - b["hourly_floor"])
            self.assertEqual(a["installed_capital"], o["rival_same_size"]["installed_capital"])
            self.assertEqual(a["billed_hours"], o["rival_same_size"]["billed_hours"])
            self.assertAlmostEqual(a["annual_cost"], a["annual_operations"] + a["annual_capital_charge"])
        self.assertAlmostEqual(run()["rival_same_size"]["hourly_floor"], 4.27823846789)

    def test_zero_demand_and_no_launch(self):
        o = run(demand=0)
        self.assertIsNone(o["selected"]["hourly_floor"])
        self.assertIsNone(o["minimum_hours_to_match"])
        self.assertIsNone(o["minimum_hourly_cost"])
        self.assertIsNone(o["floor_gap_components"])
        self.assertFalse(o["matches_reference"])
        self.assertLess(o["selected"]["annual_surplus"], 0)
        for out in (o, run(price=4.4)):
            self.assertIsNone(out["profitable_choice"])
            self.assertEqual(out["best_surplus_including_no_launch"], 0)

    def test_exact_ties_capacity_and_no_scale_effects(self):
        kw = dict(robots=10, limit=10, reference=1, discount=0, team_cost=0,
                  shared=0, rate=0, rival_rate=0, base=0, cost=100, hours=25)
        o = run(price=1, **kw)
        self.assertIsNone(o["profitable_choice"])
        self.assertIsNone(o["full_demand_minimum_cost"])
        self.assertEqual(o["competitive_size_ranges"], [[1,10]])
        self.assertEqual(o["minimum_hourly_cost"]["robots"], 1)
        self.assertEqual(o["minimum_hours_to_match"], 250)
        self.assertEqual(run(price=2, **kw)["profitable_choice"]["robots"], 10)

    def test_invalid_inputs(self):
        for name in scale.simulate()["inputs"]:
            for bad in (math.inf, math.nan, True, -1):
                with self.subTest(key=name, bad=bad), self.assertRaises(ValueError):
                    run(**{name: bad})
        for case in [dict(robots=0), dict(team_size=0), dict(reference=0),
                     dict(discount=1), dict(cost=0), dict(life=0), dict(rate=1.2),
                     dict(limit=900), dict(hours=8761), dict(demand=1.5)]:
            with self.assertRaises(ValueError):
                run(**case)

    def test_cli(self):
        script = str(Path(__file__).with_name("scale.py"))
        raw = subprocess.check_output([sys.executable, script, "--discount", "0", "--team-size", "50"])
        self.assertEqual(json.loads(raw), scale.simulate(discount=0, team_size=50))
