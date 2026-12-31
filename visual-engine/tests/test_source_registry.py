import json
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from source_registry import audit_references, load_research_reference_records, load_sources, main


NOW = "2026-12-30T12:00:00Z"


def source(source_id="SRC-1", status="accessible"):
    return {
        "source_id": source_id, "title": "Test source", "source_type": "test_fixture",
        "source_url_or_identifier": "https://fixture.example/source-1", "accessed_at": NOW,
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

    def test_repository_research_claim_links_resolve(self):
        sources = load_sources()
        report = audit_references(load_research_reference_records(), sources)
        self.assertEqual(len(sources), 12)
        self.assertEqual(report["asset_records"], 10)
        self.assertEqual(report["source_reference_count"], 12)
        self.assertEqual(report["unresolved_source_ids"], [])
        self.assertEqual(report["assets_without_source_refs"], 1)
        self.assertIn("access_failed", {item.verification_status for item in sources})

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

    def test_research_reference_rows_load_without_mutating_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "research").mkdir()
            (root / "research" / "source-notes.json").write_text(
                json.dumps([{"asset_id": "A1", "source_refs": ["SRC-1"]}]), encoding="utf-8")
            (root / "research" / "enrichment.json").write_text(
                json.dumps([{"id": "E1", "asset": "A1"}]), encoding="utf-8")
            rows = load_research_reference_records(root)
        report = audit_references(rows, [source()])
        self.assertEqual(report["asset_records"], 2)
        self.assertEqual(report["source_reference_count"], 1)
        self.assertEqual(report["unresolved_source_ids"], [])

    def test_duplicate_objects_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate source_id"):
            audit_references([], [source(), source()])

    def test_invalid_asset_source_refs_fail_clearly(self):
        with self.assertRaisesRegex(ValueError, "source_refs must be a list"):
            audit_references([{"asset_id": "A1", "source_refs": "SRC-1"}], [])

    def test_strict_cli_fails_on_unresolved_research_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "assets").mkdir()
            (root / "research").mkdir()
            (root / "assets" / "seed.json").write_text("[]", encoding="utf-8")
            (root / "research" / "source-notes.json").write_text(
                json.dumps([{"asset_id": "A1", "source_refs": ["MISSING"]}]), encoding="utf-8")
            output = StringIO()
            with redirect_stdout(output):
                exit_code = main(["--root", str(root), "--strict"])
        self.assertEqual(exit_code, 2)
        self.assertEqual(json.loads(output.getvalue())["research_reference_audit"]["unresolved_source_ids"], ["MISSING"])


if __name__ == "__main__":
    unittest.main()
