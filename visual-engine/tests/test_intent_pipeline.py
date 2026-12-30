import unittest
from intent_pipeline import run

class IntentTests(unittest.TestCase):
    def test_output(self):
        r = run({"subject":"R005","count":2,"must":["轮廓清晰"],"avoid":["水印"]})
        self.assertEqual(r["produced"], 2)
        self.assertIn("轮廓清晰", r["templates"][0]["prompt"])
        self.assertTrue(r["templates"][0]["provenance"])
    def test_unknown(self):
        with self.assertRaises(ValueError):
            run({"subject":"R005","typo":1})
    def test_invalid_constraints(self):
        for value in ("x", [""], [1]):
            with self.assertRaises(ValueError):
                run({"subject":"R005","must":value})
    def test_gate(self):
        with self.assertRaises(ValueError):
            run({"subject":"R005","require_accepted":True})
    def test_profile(self):
        with self.assertRaises(ValueError):
            run({"subject":"R005","profile":"bad"})
    def test_boolean(self):
        with self.assertRaises(ValueError):
            run({"subject":"R005","require_accepted":1})
