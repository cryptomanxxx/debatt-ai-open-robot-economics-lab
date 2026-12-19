import unittest

from policy import policies


def run_cases(**kwargs):
    return policies(**kwargs)["outputs"]


class PolicyTests(unittest.TestCase):
    def test_equal_funding(self):
        for case in run_cases().values():
            self.assertAlmostEqual(case["monthly_consumption"] + case["monthly_equity"]
                                   + case["monthly_saved_cash"], 600000)
            self.assertEqual(case["new_asset_distribution"]["households"], 100)

    def test_no_return_identity(self):
        for case in run_cases(growth=0).values():
            self.assertAlmostEqual(case["ending_assets"] + 120 * case["monthly_consumption"],
                                   72000000)

    def test_employee_targeting(self):
        out = run_cases(workers=20)["employee"]
        self.assertEqual(out["per_household"][0]["equity"], 30000)
        self.assertEqual(out["new_asset_distribution"]["owner_share"], .2)
        self.assertEqual(out["new_asset_distribution"]["gini"], .8)

    def test_all_lower_displaced(self):
        out = run_cases(workers=90)["employee"]
        self.assertEqual(len(out["per_household"]), 2)
        self.assertEqual(out["new_asset_distribution"]["owner_share"], .9)

    def test_citizen_fund(self):
        out = run_cases()["citizen_fund"]
        self.assertEqual(out["monthly_consumption"], 0)
        self.assertEqual(out["new_asset_distribution"]["gini"], 0)

    def test_hybrid_endpoints(self):
        for share, name in [(0, "citizen_fund"), (1, "basic_income")]:
            cases = run_cases(cash_share=share)
            self.assertEqual(cases["hybrid"], cases[name])

    def test_one_month(self):
        self.assertEqual(run_cases(months=1)["basic_income"]["monthly_consumption"], 516000)
        self.assertEqual(run_cases(months=1)["basic_income"]["ending_assets"], 84000)

    def test_uniform_spending(self):
        cases = run_cases(top_mpc=.9)
        self.assertAlmostEqual(cases["private"]["monthly_consumption"],
                               cases["basic_income"]["monthly_consumption"])

    def test_zero_budget(self):
        for case in run_cases(budget=0).values():
            self.assertEqual(case["ending_assets"], 0)
            self.assertIsNone(case["new_asset_distribution"]["gini"])

    def test_invalid(self):
        for args in (dict(months=0), dict(workers=91), dict(workers=True),
                     dict(budget=-1), dict(top_mpc=float("nan")), dict(cash_share=1.1),
                     dict(growth=-1)):
            with self.assertRaises(ValueError):
                run_cases(**args)
