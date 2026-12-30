import json
import unittest
from pathlib import Path
from core import load_assets

ROOT = Path(__file__).resolve().parents[1]

class SourceTests(unittest.TestCase):
    def test_notes(self):
        assets = {a["asset_id"] for a in load_assets(ROOT / "assets")}
        notes = json.loads((ROOT / "research/source-notes.json").read_text(encoding="utf-8"))
        seen = set()
        for n in notes:
            self.assertIn(n["asset_id"], assets)
            self.assertNotIn(n["asset_id"], seen)
            seen.add(n["asset_id"])
            self.assertTrue(n["url"].startswith("https://"))
            for field in ("source", "fact", "translation", "limit"):
                self.assertTrue(n[field])
