import unittest
from master_template import build
class MasterTests(unittest.TestCase):
    def test_copy_ready(self):
        result = build("R005", count=2)
        self.assertEqual(len(result["templates"]), 2)
        for t in result["templates"]:
            self.assertIn("视觉工程母模板", t["prompt"])
            self.assertTrue(t["provenance"])
            self.assertTrue(t["evaluation"]["structural_pass"])
    def test_profiles(self):
        self.assertIn("16:9", build("R005", "concept", count=1)["templates"][0]["prompt"])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            build("unknown")
