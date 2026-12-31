"""Security regression tests: SQL injection, XSS escaping, URL schemes, payload limits."""
from contextlib import closing
import sqlite3
import tempfile
import unittest
from pathlib import Path

from database_v2 import build, integrity_check, restore, search
from domain_schema import ModelError, Source
from studio import _esc
from task_store import TaskStore


class SecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = Path(cls.tmp.name) / "visual.sqlite"
        build(path=cls.path)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_sql_injection_payload_is_parameterized(self):
        for payload in (
            "' OR '1'='1",
            "'; DROP TABLE assets; --",
            "珐琅%' UNION SELECT asset_id FROM complete_assets --",
        ):
            result = search(self.path, payload, limit=10)
            self.assertIsInstance(result["items"], list)
            self.assertEqual(result["matched_by"] in {"fts5_trigram", "substring_fallback"}, True)
        with closing(sqlite3.connect(self.path)) as db:
            tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        self.assertIn("assets", tables)
        self.assertIn("complete_assets", tables)

    def test_sql_injection_in_complete_search_is_parameterized(self):
        from database_v2 import search_complete_assets
        result = search_complete_assets(self.path, "' OR '1'='1", limit=10)
        self.assertEqual(result["count"], 0)
        self.assertEqual(result["items"], [])

    def test_studio_escapes_html(self):
        self.assertEqual(_esc("<script>alert(1)</script>"), "&lt;script&gt;alert(1)&lt;/script&gt;")
        self.assertEqual(_esc('" onmouseover="evil'), "&quot; onmouseover=&quot;evil")

    def test_source_url_scheme_validation(self):
        good = Source.from_dict({
            "source_id": "S-TEST", "title": "t", "source_type": "web",
            "source_url_or_identifier": "https://example.org/x", "accessed_at": "2026-12-31T00:00:00Z",
        })
        self.assertEqual(good.source_url_or_identifier, "https://example.org/x")
        bare = Source.from_dict({
            "source_id": "S-TEST2", "title": "t", "source_type": "identifier",
            "source_url_or_identifier": "ISBN-123", "accessed_at": "2026-12-31T00:00:00Z",
        })
        self.assertEqual(bare.source_url_or_identifier, "ISBN-123")
        for bad in ("javascript:alert(1)", "file:///etc/passwd", "data:text/html;base64,xx"):
            with self.assertRaises(ModelError):
                Source.from_dict({
                    "source_id": "S-BAD", "title": "t", "source_type": "web",
                    "source_url_or_identifier": bad, "accessed_at": "2026-12-31T00:00:00Z",
                })

    def test_task_payload_size_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = TaskStore(Path(tmp) / "tasks.sqlite")
            huge = {"items": ["x" * (TaskStore.MAX_PAYLOAD_BYTES + 10)]}
            with self.assertRaises(ValueError):
                store.create("audit", huge)

    def test_corrupted_database_is_detected_not_repaired(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.sqlite"
            bad.write_bytes(b"not a sqlite database at all")
            result = integrity_check(bad)
            self.assertFalse(result["ok"])
            store_bad = Path(tmp) / "bad-tasks.sqlite"
            store_bad.write_bytes(b"garbage")
            result = TaskStore.integrity_check(store_bad)
            self.assertFalse(result["ok"])

    def test_restore_refuses_corrupted_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "visual.sqlite"
            build(path=target)
            backup_path = Path(tmp) / "backup.sqlite"
            backup_path.write_bytes(b"corrupted backup")
            with self.assertRaises(ValueError):
                restore(target, backup_path)
            self.assertTrue(target.exists())

    def test_restore_replaces_database_from_verified_backup(self):
        from database_v2 import backup as make_backup
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "visual.sqlite"
            build(path=target)
            backup_path = make_backup(target, Path(tmp) / "backup.sqlite")
            restored = restore(target, backup_path)
            self.assertTrue(restored["integrity_check"]["ok"])
            self.assertEqual(search(target, "引力")["count"] >= 0, True)


if __name__ == "__main__":
    unittest.main()
