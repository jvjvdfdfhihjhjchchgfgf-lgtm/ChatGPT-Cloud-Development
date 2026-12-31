import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from contextlib import closing

from cku_visual import CANDIDATES, AUTO_CANDIDATES, load, stats
from cku_visual_factory import build as build_auto


class CkuVisualTests(unittest.TestCase):
    def test_real_candidates_are_public_creative_candidates(self):
        result = stats(CANDIDATES)
        self.assertEqual(result["candidates"], 12)
        self.assertEqual(result["formal_assets"], 0)
        self.assertEqual(result["source_ids"], ["S02"])
        items = load(CANDIDATES)
        self.assertEqual(len({item["mapping_id"] for item in items}), 12)
        self.assertTrue(all(item["not_formal_asset"] for item in items))
        self.assertTrue(all(item["visual_feature_origin"] == "design_derivation" for item in items))
        self.assertTrue(AUTO_CANDIDATES.exists())
        combined = stats()
        self.assertEqual(combined["candidates"], 1000)
        self.assertEqual(combined["curated_candidates"], 12)
        self.assertEqual(combined["auto_candidates"], 988)
        self.assertEqual(combined["pending_review"], 0)
        self.assertEqual(combined["promoted_mappings"], 1000)
        self.assertEqual(combined["formal_assets"], 0)
        expansion = load(Path(__file__).resolve().parents[1] / "data" / "cku-public" / "visual_candidates_expansion.jsonl")
        self.assertEqual(len(expansion), 200)
        self.assertEqual(expansion[0]["mapping_id"], "CVA-101")
        self.assertEqual(expansion[-1]["mapping_id"], "CVA-300")
        self.assertTrue(all(item["review_status"] == "pending_review" for item in expansion))
        external = load(Path(__file__).resolve().parents[1] / "data" / "public-external" / "visual_candidates_external.jsonl")
        self.assertEqual(len(external), 100)
        self.assertEqual(external[0]["mapping_id"], "CVE-001")
        self.assertEqual(external[-1]["mapping_id"], "CVE-100")

    def test_restricted_or_unknown_dimension_is_rejected(self):
        base = json.loads(CANDIDATES.read_text(encoding="utf-8").splitlines()[0])
        for change, message in (
            ({"source_ids": ["S01"]}, "non-public source"),
            ({"dimension_tags": ["not_a_dimension"]}, "unknown dimensions"),
            ({"not_formal_asset": False}, "must remain a candidate"),
        ):
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "candidate.jsonl"
                item = {**base, **change}
                path.write_text(json.dumps(item, ensure_ascii=False) + "\n", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, message):
                    load(path)

    def test_factory_outputs_pending_auto_candidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "public.sqlite"
            with closing(sqlite3.connect(db)) as con, con:
                con.execute("CREATE TABLE cku_assets (asset_id TEXT, name_zh TEXT, name_en TEXT, primary_domain TEXT, definition_en TEXT, source_ids TEXT, source_licenses TEXT, public_safe INTEGER)")
                con.executemany("INSERT INTO cku_assets VALUES (?,?,?,?,?,?,?,1)", [
                    ("CKU-TEST-1", "", "Crystal lattice", "04", "A crystal lattice with color and light.", '["S02"]', '["S02:public_domain"]'),
                    ("CKU-TEST-2", "", "Leaf fiber", "04", "A leaf fiber pattern with surface texture.", '["S02"]', '["S02:public_domain"]'),
                ])
            out = root / "auto.jsonl"
            result = build_auto(db, out, limit=2)
            self.assertEqual(result["candidates"], 2)
            self.assertEqual(result["status"], "auto_candidate")
            items = load(out)
            self.assertEqual(len(items), 2)
            self.assertTrue(all(item["validation_status"] == "auto_candidate" for item in items))
            self.assertTrue(all(item["review_status"] == "pending_review" for item in items))

    def test_empty_file_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "empty.jsonl"
            path.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no visual candidates"):
                load(path)


if __name__ == "__main__":
    unittest.main()
