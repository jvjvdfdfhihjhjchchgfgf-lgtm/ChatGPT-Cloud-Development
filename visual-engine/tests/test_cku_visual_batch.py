import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from contextlib import closing

from cku_visual import load_all
from cku_visual_batch import create_batch, promotable_batches
from cku_visual_promote import promote


class CkuVisualBatchTests(unittest.TestCase):
    def _autos(self, count=2):
        return [item for item in load_all() if item["validation_status"] == "auto_candidate"][:count]

    def _db(self, root, items):
        db = root / "public.sqlite"
        with closing(sqlite3.connect(db)) as con, con:
            con.execute("CREATE TABLE cku_assets (asset_id TEXT, public_safe INTEGER)")
            for item in items:
                con.execute("INSERT INTO cku_assets VALUES (?,1)", (item["source_asset_id"],))
        return db

    def test_human_batch_promotes_all_members_with_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            items = self._autos(2)
            db = self._db(root, items)
            batch_path = root / "batches.jsonl"
            batch = create_batch([x["mapping_id"] for x in items], [items[0]["mapping_id"]],
                                 "curator-a", "sample checked", "human", path=batch_path,
                                 created_at="2026-12-30T21:00:00Z")
            self.assertEqual(batch["sample_rate"], 0.5)
            self.assertEqual(len(promotable_batches(batch_path)), 1)
            result = promote(db, root / "none.jsonl", root / "assets.sqlite", False, batch_path)
            self.assertEqual(result["promotable"], 2)
            self.assertEqual(result["formal_assets_written"], 2)

    def test_ai_batch_is_not_promotable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            items = self._autos(2)
            db = self._db(root, items)
            batch_path = root / "batches.jsonl"
            create_batch([x["mapping_id"] for x in items], [items[0]["mapping_id"]],
                         "auto-editor", "heuristic", "ai_assisted", path=batch_path)
            self.assertEqual(promotable_batches(batch_path), [])
            result = promote(db, root / "none.jsonl", root / "assets.sqlite", False, batch_path)
            self.assertEqual(result["formal_assets_written"], 0)

    def test_insufficient_sample_and_full_review_rule(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            items = self._autos(11)
            path = root / "batches.jsonl"
            with self.assertRaisesRegex(ValueError, "sampled"):
                create_batch([x["mapping_id"] for x in items], [items[0]["mapping_id"]],
                             "curator", "sample", "human", path=path)
            full = create_batch([x["mapping_id"] for x in items], [x["mapping_id"] for x in items],
                                "curator", "full sample", "human", full_review=True, path=path)
            self.assertTrue(full["full_review"])
            self.assertEqual(full["sample_rate"], 1.0)

    def test_tampered_batch_manifest_is_not_promotable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            items = self._autos(2)
            path = root / "batches.jsonl"
            create_batch([x["mapping_id"] for x in items], [items[0]["mapping_id"]],
                         "curator", "sample", "human", path=path)
            batch = json.loads(path.read_text().splitlines()[0])
            batch["manifest_hash"] = "0" * 64
            path.write_text(json.dumps(batch) + "\n", encoding="utf-8")
            self.assertEqual(promotable_batches(path), [])

    def test_unknown_ids_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "batches.jsonl"
            with self.assertRaisesRegex(ValueError, "unknown mapping"):
                create_batch(["MISSING"], ["MISSING"], "curator", "sample", "human", path=path)


if __name__ == "__main__":
    unittest.main()
