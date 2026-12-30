import json
import unittest
from pathlib import Path
from core import load_assets

ROOT = Path(__file__).resolve().parents[1]

class MappingTests(unittest.TestCase):
    def test_all_assets_mapped(self):
        assets = load_assets(ROOT / "assets")
        taxonomy = json.loads((ROOT / "research/taxonomy.json").read_text(encoding="utf-8"))
        mapping = json.loads((ROOT / "research/asset-categories.json").read_text(encoding="utf-8"))
        categories = {c["category_id"]: d["domain"] for d in taxonomy for c in d["categories"]}
        self.assertEqual(set(mapping), {a["asset_id"] for a in assets})
        for a in assets:
            self.assertIn(mapping[a["asset_id"]], categories)
            self.assertEqual(categories[mapping[a["asset_id"]]], a["domain"])

    def test_source_notes_reference_assets(self):
        assets = {a["asset_id"] for a in load_assets(ROOT / "assets")}
        notes = json.loads((ROOT / "research/source-notes.json").read_text(encoding="utf-8"))
        for note in notes:
            self.assertIn(note["asset_id"], assets)
            for key in ("url", "source", "fact", "translation", "limit"):
                self.assertTrue(note[key].strip())
