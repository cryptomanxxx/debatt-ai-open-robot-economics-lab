import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

from obsolescence import simulate


def run(**kwargs):
    return simulate(**kwargs)["outputs"]


class ObsolescenceTests(unittest.TestCase):
    def test_reference(self):
        out = run()
        self.assertAlmostEqual(out["repriced_hourly_rate"], 1.8308398179)
        self.assertAlmostEqual(out["monthly_cash_after"], -54.914721293)
        self.assertEqual(out["net_cash_before_sale_at_shock"], -13475)
        self.assertEqual(out["selected"]["sale_proceeds"], 3500)
        self.assertEqual(out["selected"]["net_cash"], -9975)
        self.assertAlmostEqual(out["selected"]["npv"], -11988.68803235)
        self.assertAlmostEqual(out["hold_npv"], -16287.98818598)
        self.assertAlmostEqual(out["exit_option_gain"], 4299.30015363)
        self.assertAlmostEqual(out["remaining_value_loss_at_shock"],
                               out["npv_loss_vs_baseline"] * 1.1**1.5)

    def test_protection_thresholds(self):
        out = run()
        rows = out["contract_sweep"]
        self.assertEqual(len(rows), 49)
        self.assertEqual((out["first_cash_recovery_lock"], out["first_hurdle_lock"]), (28, 32))
        self.assertFalse(rows[27]["capital_recovered"])
        self.assertTrue(rows[28]["capital_recovered"])
        self.assertFalse(rows[31]["hurdle_met"])
        self.assertTrue(rows[32]["hurdle_met"])
        self.assertAlmostEqual(rows[32]["npv"], 104.52806209)
        self.assertEqual(rows[18]["npv"], rows[0]["npv"])
        self.assertEqual(rows[48]["npv"], out["baseline_npv"])
        self.assertEqual(rows[24]["sale_proceeds"], 2800)

    def test_channels(self):
        price = run(productivity=1)
        speed = run(new_cost=35000)
        self.assertEqual(price["selected"]["exit_month"], 48)
        self.assertTrue(price["selected"]["capital_recovered"])
        self.assertFalse(price["selected"]["hurdle_met"])
        self.assertAlmostEqual(price["selected"]["npv"], -3630.01902464)
        self.assertEqual(speed["repriced_hourly_rate"], 3)
        self.assertEqual(speed["selected"]["net_cash"], -4600)
        self.assertEqual(run(pass_through=.5)["first_hurdle_lock"], 22)
        self.assertEqual(run(resale=0)["first_hurdle_lock"], 34)

    def test_no_repricing(self):
        for case in [dict(productivity=1, new_cost=35000), dict(pass_through=0),
                     dict(productivity=1, new_cost=70000)]:
            out = run(**case)
            self.assertEqual(out["repriced_hourly_rate"], 6)
            self.assertEqual(out["npv_loss_vs_baseline"], 0)
            self.assertEqual(out["selected"]["net_cash"], 22400)

    def test_monthly_capital_recovery(self):
        for r in (0, 1e-12, .1, 1):
            o = run(rate=r)
            for key, cost, speed in [("old_floor",35000,1), ("new_floor",12000,2)]:
                cash = o[key] * 300 * speed - 7250/12
                self.assertAlmostEqual(sum(cash/(1+r)**(m/12) for m in range(1,49)), cost)

    def test_boundaries_and_ties(self):
        self.assertEqual(run(shock=48)["npv_loss_vs_baseline"], 0)
        now = run(shock=0)
        self.assertEqual(len(now["monthly"]), 1)
        self.assertEqual(now["selected"]["npv"], -31500)
        self.assertEqual(now["monthly"][0]["sale"], 3500)
        tied = run(life=1, shock=0, rate=0, fixed=0, hours=12, price=1,
                   cost=12, resale=12, pass_through=0)
        self.assertEqual(tied["selected"]["exit_month"], 12)
        self.assertEqual(tied["first_hurdle_lock"], 0)
        self.assertEqual(tied["selected"]["npv"], 0)
        bad = run(price=0, resale=0)
        self.assertIsNone(bad["first_hurdle_lock"])
        self.assertIsNone(bad["first_cash_recovery_lock"])

    def test_ledger(self):
        for args in [dict(), dict(locked=32), dict(locked=48), dict(shock=0),
                     dict(new_cost=35000), dict(resale=0), dict(locked=20, pass_through=.4)]:
            out = run(**args)
            ledger = out["monthly"]
            self.assertEqual(len(ledger), out["selected"]["exit_month"] + 1)
            cash = npv = 0
            for m, row in enumerate(ledger):
                self.assertEqual(row["month"], m)
                if m < len(ledger)-1:
                    self.assertEqual(row["sale"], 0)
                flow = row["operating_cash"] + row["sale"] - row["purchase"]
                cash += flow
                npv += flow / 1.1**(m/12)
                self.assertAlmostEqual(cash, row["cumulative_net_cash"])
            self.assertAlmostEqual(cash, out["selected"]["net_cash"])
            self.assertAlmostEqual(npv, out["selected"]["npv"])

    def test_every_exit_against_direct_discounting(self):
        for shock, rate, sale, transmission in [(0,0,3500,1), (12,.10,5000,.8),
                                                (18,.2,6000,.5), (24,.1,3500,1)]:
            out = run(life=2, shock=shock, rate=rate, resale=sale, pass_through=transmission)
            for choice in out["contract_sweep"]:
                start = max(shock, choice["locked"])
                values = []
                for end in range(start,25):
                    receipts = sum(((6 if t <= start else out["repriced_hourly_rate"])*300 - 7250/12)
                                   / (1+rate)**(t/12) for t in range(1,end+1))
                    proceeds = sale * (24-end)/(24-shock) if end < 24 else 0
                    values.append(receipts + proceeds/(1+rate)**(end/12) - 35000)
                self.assertAlmostEqual(choice["npv"], max(values))
                self.assertAlmostEqual(choice["npv"], values[choice["exit_month"] - start])

    def test_invalid_inputs(self):
        for name in simulate()["inputs"]:
            for bad in (-1, True, math.nan, math.inf, None):
                with self.subTest(key=name, bad=bad), self.assertRaises(ValueError):
                    run(**{name: bad})
        for case in [dict(life=0), dict(shock=49), dict(locked=49), dict(hours=0),
                     dict(new_cost=0), dict(productivity=.9), dict(pass_through=1.1)]:
            with self.assertRaises(ValueError):
                run(**case)

    def test_cli(self):
        script = str(Path(__file__).with_name("obsolescence.py"))
        raw = subprocess.check_output([sys.executable, script, "--locked", "24", "--new-cost", "16000"])
        self.assertEqual(json.loads(raw), simulate(locked=24, new_cost=16000))
