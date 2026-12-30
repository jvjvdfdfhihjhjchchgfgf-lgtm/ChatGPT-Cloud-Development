import unittest
from weighted_decision import rank, weights_for

class WeightedTests(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual(weights_for()["goal"], 4)
    def test_invalid(self):
        for w in ({"bad": 1}, {"goal": -1}, {"goal": True}, {"goal": 0, "diversity": 0, "evidence": 0}):
            with self.assertRaises(ValueError):
                weights_for(w)
    def test_ranking(self):
        b = {"subject": "R005", "count": 3, "goals": ["材质"]}
        a = rank(b)
        self.assertEqual(a, rank(b))
        self.assertEqual(len(a["templates"]), 3)
        for i, t in enumerate(a["templates"], 1):
            self.assertEqual(t["number"], i)
            self.assertTrue(0 <= t["ranking"]["score"] <= 1)
            self.assertIn("provenance", t)
    def test_weights(self):
        a = rank({"subject": "R005", "count": 2}, weights={"goal": 0, "diversity": 1, "evidence": 0})
        self.assertEqual(a["templates"][0]["ranking"]["score"], 1)
    def test_constraint(self):
        with self.assertRaises(ValueError):
            rank({"subject": "R005", "must": ["x"], "avoid": ["X"]})
