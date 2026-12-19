import unittest

from hardware_software import compare


class OwnershipTests(unittest.TestCase):
    def test_pure_transfer(self):
        out = compare(assisted_hours=3600, platform_cost=0)["outputs"]
        self.assertEqual(out["fleet_change"], -3600)
        self.assertEqual(out["platform_surplus"], 3600)
        self.assertEqual(out["combined_change"], 0)

    def test_cost_without_gain(self):
        out = compare(assisted_hours=3600)["outputs"]
        self.assertEqual(out["combined_change"], -1800)
        self.assertGreater(out["platform_min_fee"], out["fleet_max_fee"])

    def test_growth_can_hurt_owner(self):
        out = compare()["outputs"]
        self.assertEqual(out["assisted_fleet_surplus"], 5000)
        self.assertEqual(out["fleet_change"], -600)
        self.assertEqual(out["platform_surplus"], 2400)
        self.assertEqual(out["combined_change"], 1800)

    def test_fee_bounds(self):
        out = compare()["outputs"]
        for bound, metric in [("platform_min_fee", "platform_surplus"),
                              ("fleet_max_fee", "fleet_change")]:
            self.assertAlmostEqual(compare(fee=out[bound])["outputs"][metric], 0)

    def test_consolidation(self):
        for hours in (0, 3000, 4200, 8760):
            for fee in (0, 0.6, 1, 8):
                out = compare(assisted_hours=hours, fee=fee)["outputs"]
                self.assertAlmostEqual(out["combined_surplus"],
                                       out["assisted_fleet_surplus"] + out["platform_surplus"])
                self.assertAlmostEqual(out["combined_change"], (hours - 3600) * 6 - 1800)
                self.assertAlmostEqual(out["combined_change"],
                                       out["combined_surplus"] - out["baseline_fleet_surplus"])

    def test_no_billing(self):
        out = compare(assisted_hours=0)["outputs"]
        self.assertIsNone(out["fleet_max_fee"])
        self.assertIsNone(out["platform_min_fee"])
        self.assertEqual(out["platform_surplus"], -1800)

    def test_invalid(self):
        for args in (dict(platform_cost=-1), dict(platform_cost=float("nan")),
                     dict(assisted_hours=8761), dict(fee=-1), dict(hours=-1)):
            with self.assertRaises(ValueError):
                compare(**args)
