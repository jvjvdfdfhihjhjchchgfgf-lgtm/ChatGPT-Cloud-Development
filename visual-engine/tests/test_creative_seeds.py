import unittest
from pathlib import Path
from core import load_assets, validate

class CreativeSeedTests(unittest.TestCase):
    def test_seed_coverage(self):
        assets = load_assets(Path(__file__).resolve().parents[1] / "assets")
        seeds = [a for a in assets if a["asset_id"].startswith("CX")]
        self.assertEqual(len(seeds), 20)
        self.assertEqual(len({a["domain"] for a in seeds}), 20)
        for a in seeds:
            self.assertEqual(a["source_type"], "original_design_concept")
            self.assertEqual(a["research_status"], "creative_seed_unverified")
            validate(a)
