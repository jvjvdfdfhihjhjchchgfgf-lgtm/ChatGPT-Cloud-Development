import unittest
from asset_engine import search, compile_concept
class AssetEngineTests(unittest.TestCase):
    def test_catalog(self):
        from core import load_assets
        from pathlib import Path
        self.assertEqual(len(search()), len(load_assets(Path(__file__).resolve().parents[1] / "assets")))
    def test_domain(self):
        self.assertTrue(all(a["domain"] == "天体物理" for a in search(domain="天体物理")))
    def test_query(self):
        self.assertTrue(search("光井圣殿"))
    def test_compile(self):
        out=compile_concept({"subject":"CX009","structure":"CX003","material":"CX012"})
        self.assertEqual(len(out["provenance"]),3)
        self.assertIn("光井圣殿",out["prompt"])
        self.assertEqual(out,compile_concept({"subject":"CX009","structure":"CX003","material":"CX012"}))
    def test_reject(self):
        for roles in ({},{"subject":"CX001"},{"subject":"CX001","material":"CX001"},
                      {"subject":"CX001","material":"missing"},{"subject":"CX001","bad":"CX002"}):
            with self.assertRaises(ValueError): compile_concept(roles)
