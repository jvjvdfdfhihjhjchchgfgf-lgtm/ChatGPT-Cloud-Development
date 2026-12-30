import unittest
from creative_planner import plan
from atom_engine import cards

class PlannerTests(unittest.TestCase):
    def test_deterministic(self):
        self.assertEqual(plan("R005"), plan("R005"))
    def test_cross_domain(self):
        index = {c["id"]: c for c in cards()}
        for v in plan("R005")["variants"]:
            self.assertNotEqual(index["R005"]["domain"], index[v["secondary_card"]]["domain"])
            self.assertTrue(v["evaluation"]["structural_pass"])
    def test_keyword_ranking(self):
        result = plan("R005", keywords=["珐琅"])
        self.assertEqual(result["variants"][0]["secondary_card"], "R001")
        self.assertEqual(result["variants"][0]["keyword_hits"], ["珐琅"])
    def test_invalid(self):
        for args in [("missing",), ("R005", "bad"), ("R005", "poster", [], 0), ("R005", "poster", [""])]:
            with self.assertRaises(ValueError):
                plan(*args)
    def test_count_and_roles(self):
        v = plan("R005", count=3)["variants"]
        self.assertEqual(len(v), 3)
        self.assertEqual(len({x["secondary_card"] for x in v}), 3)
        self.assertEqual(len({x["strategy"] for x in v}), 3)
