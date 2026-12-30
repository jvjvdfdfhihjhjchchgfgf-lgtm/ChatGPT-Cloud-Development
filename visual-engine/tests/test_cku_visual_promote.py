import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from contextlib import closing

from cku_visual import load_all
from cku_visual_promote import export_jsonl, promote, stats
from cku_visual_review import record_decision


class CkuVisualPromoteTests(unittest.TestCase):
    def _auto(self):
        return next(item for item in load_all() if item["validation_status"] == "auto_candidate")

    def test_human_accept_promotes_with_audit_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            item = self._auto()
            db = root / "public.sqlite"
            with closing(sqlite3.connect(db)) as con, con:
                con.execute("CREATE TABLE cku_assets (asset_id TEXT, public_safe INTEGER)")
                con.execute("INSERT INTO cku_assets VALUES (?,1)", (item["source_asset_id"],))
            decisions = root / "decisions.jsonl"
            record_decision(item["mapping_id"], "accept", "curator-a", "checked source and prompt", "human", decisions)
            out = root / "visual-assets.sqlite"
            result = promote(db, decisions, out, False, root / "none-batches.jsonl")
            self.assertEqual(result["promotable"], 1)
            self.assertEqual(result["formal_assets_written"], 1)
            self.assertEqual(stats(out)["formal_visual_assets"], 1)
            self.assertEqual(stats(out)["promotion_log_rows"], 1)
            exported = export_jsonl(out, root / "formal.jsonl")
            self.assertEqual(exported["formal_visual_assets"], 1)
            self.assertIn('"review_status": "human_accepted"', (root / "formal.jsonl").read_text(encoding="utf-8"))
            with closing(sqlite3.connect(out)) as con:
                row = con.execute("SELECT visual_asset_id,quality_status,review_status,reviewer FROM visual_assets").fetchone()
            self.assertEqual(row[1], "researched")
            self.assertEqual(row[2], "human_accepted")
            self.assertEqual(row[3], "curator-a")

    def test_ai_assisted_accept_is_not_promoted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            item = self._auto()
            db = root / "public.sqlite"
            with closing(sqlite3.connect(db)) as con, con:
                con.execute("CREATE TABLE cku_assets (asset_id TEXT, public_safe INTEGER)")
                con.execute("INSERT INTO cku_assets VALUES (?,1)", (item["source_asset_id"],))
            decisions = root / "decisions.jsonl"
            record_decision(item["mapping_id"], "accept", "auto-editor", "heuristic check", "ai_assisted", decisions)
            result = promote(db, decisions, root / "out.sqlite", False, root / "none-batches.jsonl")
            self.assertEqual(result["promotable"], 0)
            self.assertEqual(result["formal_assets_written"], 0)

    def test_dry_run_does_not_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            item = self._auto()
            db = root / "public.sqlite"
            with closing(sqlite3.connect(db)) as con, con:
                con.execute("CREATE TABLE cku_assets (asset_id TEXT, public_safe INTEGER)")
                con.execute("INSERT INTO cku_assets VALUES (?,1)", (item["source_asset_id"],))
            decisions = root / "decisions.jsonl"
            record_decision(item["mapping_id"], "accept", "curator-a", "checked", "human", decisions)
            out = root / "out.sqlite"
            result = promote(db, decisions, out, True, root / "none-batches.jsonl")
            self.assertTrue(result["dry_run"])
            self.assertFalse(out.exists())

    def test_missing_source_asset_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            item = self._auto()
            db = root / "public.sqlite"
            with closing(sqlite3.connect(db)) as con, con:
                con.execute("CREATE TABLE cku_assets (asset_id TEXT, public_safe INTEGER)")
            decisions = root / "decisions.jsonl"
            record_decision(item["mapping_id"], "accept", "curator-a", "checked", "human", decisions)
            result = promote(db, decisions, root / "out.sqlite", False, root / "none-batches.jsonl")
            self.assertEqual(result["promotable"], 0)
            self.assertTrue(result["rejected"])


if __name__ == "__main__":
    unittest.main()
