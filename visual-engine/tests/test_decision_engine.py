import unittest
from decision_engine import decide, infer_roles, check_constraints

class DecisionTests(unittest.TestCase):
    def test_role_mapping(self):
        self.assertGreater(infer_roles(["材质纹理"])["material"], 0)
    def test_invalid_goals(self):
        for value in ("光影", [""], [3]):
            with self.assertRaises(ValueError):
                infer_roles(value)
    def test_conflict(self):
        self.assertEqual(check_constraints([" Light "], ["light"]), ["light"])
        with self.assertRaises(ValueError):
            decide({"subject":"R005","must":["Light"],"avoid":["light"]})
    def test_decisions(self):
        result = decide({"subject":"R005","count":3,"goals":["材质纹理"]})
        self.assertEqual(result["produced"], 3)
        scores = [t["decision"]["goal_matches"] for t in result["templates"]]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertTrue(all(t["provenance"] for t in result["templates"]))
    def test_distinct_cards(self):
        result = decide({"subject":"R005","count":5})
        ids = [t["secondary_card"] for t in result["templates"]]
        self.assertEqual(len(ids), len(set(ids)))
    def test_gate(self):
        with self.assertRaises(ValueError):
            decide({"subject":"R005","require_accepted":True})
    def test_unknown(self):
        with self.assertRaises(ValueError):
            decide({"subject":"R005","unknown":1})
