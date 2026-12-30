import json
from pathlib import Path
import tempfile
import unittest

from source_registry import audit_references, load_sources


NOW = "2026-12-30T12:00:00Z"


def source(source_id="SRC-1", status="accessible"):
    return {
        "source_id": source_id, "title": "Test source", "source_type": "test_fixture",
        "source_url_or_identifier": "fixture:source-1", "accessed_at": NOW,
        "verification_status": status, "relevant_claims": ["test claim"], "schema_version": 1,
    }


class SourceRegistryTests(unittest.TestCase):
    def test_missing_registry_is_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(load_sources(Path(tmp)), [])

    def test_load_valid_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "research").mkdir()
            (root / "research" / "sources.json").write_text(json.dumps([source()]), encoding="utf-8")
            loaded = load_sources(root)
        self.assertEqual([item.source_id for item in loaded], ["SRC-1"])

    def test_duplicate_source_ids_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "research").mkdir()
            (root / "research" / "sources.json").write_text(json.dumps([source(), source()]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate source_id"):
                load_sources(root)

    def test_bad_source_schema_reports_location(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "research").mkdir()
            (root / "research" / "sources.json").write_text(json.dumps([{"source_id": "SRC"}]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, r"sources.json\[0\].*missing fields"):
                load_sources(root)

    def test_reference_audit_reports_resolved_and_dangling_links(self):
        assets = [
            {"asset_id": "A1", "source_refs": ["SRC-1"]},
            {"asset_id": "A2", "source_refs": ["MISSING"]},
            {"asset_id": "A3"},
        ]
        report = audit_references(assets, [source()])
        self.assertEqual(report["source_reference_count"], 2)
        self.assertEqual(report["unresolved_source_ids"], ["MISSING"])
        self.assertEqual(report["assets_without_source_refs"], 1)
        self.assertEqual(report["linked_source_status_counts"], {"accessible": 1})
        self.assertEqual(assets[0]["source_refs"], ["SRC-1"])

    def test_duplicate_objects_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate source_id"):
            audit_references([], [source(), source()])

    def test_invalid_asset_source_refs_fail_clearly(self):
        with self.assertRaisesRegex(ValueError, "source_refs must be a list"):
            audit_references([{"asset_id": "A1", "source_refs": "SRC-1"}], [])


if __name__ == "__main__":
    unittest.main()
