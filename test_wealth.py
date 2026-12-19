import unittest

from wealth import distribution, experiment


class WealthTests(unittest.TestCase):
    def test_equal(self):
        out = distribution([(100, 42)])
        self.assertEqual(out["gini"], 0)
        self.assertEqual(out["top_10_share"], .1)
        self.assertEqual(out["bottom_50_share"], .5)

    def test_single_owner(self):
        out = distribution([(1, 100), (9, 0)])
        self.assertEqual(out["gini"], .9)
        self.assertEqual(out["lorenz"], [[0, 0], [.9, 0], [1, 1]])
        self.assertEqual(out["owner_share"], .1)

    def test_fractional_group_boundaries(self):
        out = distribution([(2, 1), (1, 3)])
        self.assertEqual(out["top_10_share"], .18)
        self.assertEqual(out["bottom_50_share"], .3)
        self.assertEqual(out["median_sek"], 1)

    def test_two_central_ranks(self):
        self.assertEqual(distribution([(2, 3), (2, 7)])["median_sek"], 5)

    def test_empty_wealth(self):
        out = distribution([(5, 0)])
        for field in ("lorenz", "gini", "top_10_share", "bottom_50_share"):
            self.assertIsNone(out[field])
        self.assertEqual(out["owner_share"], 0)

    def test_split_and_order(self):
        self.assertEqual(distribution([(1, 1), (2, 2)]),
                         distribution([(1, 2), (1, 1), (1, 2)]))

    def test_large_population(self):
        self.assertEqual(distribution([(10**12, 1)])["median_sek"], 1)

    def test_invalid_inputs(self):
        for rows in ([], [(1, -1)], [(1, float("nan"))], [(0, 1)],
                     [(False, 1)], [(1, float("inf"))], [(10**12 + 1, 0)]):
            with self.assertRaises(ValueError):
                distribution(rows)

    def test_common_budget(self):
        out = experiment()
        self.assertAlmostEqual(out["equal"]["mean_sek"], out["concentrated"]["mean_sek"])
        self.assertEqual(out["concentrated"]["owner_share"], 1)
        self.assertLess(out["equal"]["gini"], out["initial"]["gini"])
        self.assertGreater(out["concentrated"]["gini"], out["initial"]["gini"])

    def test_initial_snapshot(self):
        out = experiment(0)
        self.assertEqual(out["initial"], out["concentrated"])
        self.assertEqual(out["initial"], out["equal"])

    def test_published_chart(self):
        from pathlib import Path
        from xml.etree import ElementTree
        from lorenz import chart

        svg = Path(__file__).with_name("lorenz.svg").read_text(encoding="utf-8")
        ElementTree.fromstring(svg)
        self.assertEqual(svg.strip(), chart())
