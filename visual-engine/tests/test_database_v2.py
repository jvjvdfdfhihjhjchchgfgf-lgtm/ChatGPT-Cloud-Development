from contextlib import closing
import sqlite3
import tempfile
from pathlib import Path
import unittest

from database_v2 import backup, build, search, search_formal_visual_assets, stats


class DatabaseV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = Path(cls.tmp.name) / "visual.sqlite"
        build(path=cls.path)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_schema_and_counts(self):
        result = stats(self.path)
        self.assertEqual(result["schema_version"], "2")
        self.assertEqual(result["counts"]["assets"], 63)
        self.assertEqual(result["counts"]["sources"], 12)
        self.assertEqual(result["counts"]["dimensions"], 36)
        self.assertEqual(result["counts"]["domains"], 20)
        self.assertEqual(result["formal_asset_count"], 0)
        self.assertEqual(result["formal_visual_asset_count"], 1000)
        self.assertEqual(result["counts"]["formal_visual_assets"], 1000)
        self.assertEqual(result["complete_visual_asset_count"], 1063)
        self.assertEqual(result["counts"]["complete_assets"], 1063)
        with closing(sqlite3.connect(self.path)) as db:
            tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for table in ("assets", "sources", "dimensions", "asset_sources", "concepts", "director_plans", "evaluations", "formal_visual_assets", "complete_assets"):
            self.assertIn(table, tables)

    def test_formal_visual_asset_search(self):
        result = search_formal_visual_assets(self.path, "Bacteria", limit=10)
        self.assertGreater(result["count"], 0)
        self.assertTrue(all(item["review_status"] == "human_accepted" for item in result["items"]))
        self.assertEqual(search_formal_visual_assets(self.path, "不存在的词", limit=10)["count"], 0)
        with self.assertRaises(ValueError):
            search_formal_visual_assets(self.path, "x", limit=0)

    def test_chinese_search_and_domain_filter(self):
        result = search(self.path, "引力透镜", limit=10)
        self.assertGreaterEqual(result["count"], 2)
        self.assertIn(result["matched_by"], {"fts5_trigram", "substring_fallback"})
        filtered = search(self.path, "引力透镜", domain="天体物理", limit=10)
        self.assertTrue(all(item["domain"] == "天体物理" for item in filtered["items"]))
        self.assertEqual(search(self.path, "不存在的词", limit=10)["count"], 0)

    def test_fallback_matches_same_substrings(self):
        fts = search(self.path, "珐琅", limit=10)
        fallback = search(self.path, "珐琅", limit=10, use_fts=False)
        self.assertGreater(fts["count"], 0)
        self.assertEqual({item["asset_id"] for item in fts["items"]}, {item["asset_id"] for item in fallback["items"]})
        self.assertEqual(fallback["matched_by"], "substring_fallback")

    def test_backup_is_consistent(self):
        target = Path(self.tmp.name) / "backup.sqlite"
        backup(self.path, target)
        self.assertEqual(stats(target)["counts"], stats(self.path)["counts"])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            search(self.path, "x", limit=0)
        with self.assertRaises(ValueError):
            search(self.path, None)


if __name__ == "__main__":
    unittest.main()
