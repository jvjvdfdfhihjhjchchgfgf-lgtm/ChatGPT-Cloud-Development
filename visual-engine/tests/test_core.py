import tempfile
import unittest
from pathlib import Path
from core import validate, load_assets, build_database, search

class AssetTests(unittest.TestCase):
    def test_seed_and_search(self):
        root = Path(__file__).resolve().parents[1]
        assets = load_assets(root / "assets")
        self.assertGreaterEqual(len(assets), 3)
        with tempfile.TemporaryDirectory() as d:
            db = build_database(assets, Path(d) / "test.sqlite")
            self.assertEqual(search(db, "引力透镜")[0]["asset_id"], "ASTRO_0001")
            self.assertEqual(search(db, "不存在的词"), [])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            validate({"asset_id": "bad"})
    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            import json
            a = {"asset_id":"x","name":"x","domain":"x","category":"x","visual_features":["x"],"source_type":"x"}
            Path(d, "a.json").write_text(json.dumps([a,a]), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_assets(d)
