import unittest
from dimension_engine import compare,candidates,dimensions
from asset_engine import search
class DimensionTests(unittest.TestCase):
    def test_compare(self):
        r=compare("CX003","CX009","space")
        self.assertEqual(r["dimension"],"space")
        self.assertIn("subject_evidence",r)
    def test_candidates(self):
        out=candidates("CX009","form",5)
        self.assertTrue(out)
        self.assertTrue(all(r["supported"] for r in out))
        self.assertEqual(out,candidates("CX009","form",5))
    def test_invalid(self):
        for args in [("CX001","CX001","form"),("missing","CX001","form"),("CX001","CX002","bad")]:
            with self.assertRaises(ValueError): compare(*args)
    def test_unknown_features(self):
        self.assertTrue(all(not v for v in dimensions({"visual_features":["xyz"]}).values()))
