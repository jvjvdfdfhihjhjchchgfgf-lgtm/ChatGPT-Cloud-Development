"""Tests for checkpointed research import and reviewable alias migration."""
import json
import tempfile
import unittest
from pathlib import Path

from alias_migration import audit, build_sheet, write_sheet
from research_importer import import_records, load_records


class ResearchImporterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        research = self.root / "research"
        research.mkdir(parents=True)
        (research / "source-notes.json").write_text(json.dumps([
            {"id": "NOTE-1", "asset_id": "A1", "fact": "事实一", "source_refs": ["S02"]},
            {"id": "NOTE-2", "asset_id": "A2", "fact": "事实二"},
        ]), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_import_writes_queue_and_is_idempotent(self):
        first = import_records(self.root, self.root / "queue.jsonl", self.root / "import.sqlite")
        self.assertEqual(first["imported"], 2)
        self.assertEqual(first["unchanged"], 0)
        queue = [json.loads(line) for line in (self.root / "queue.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual({item["record_id"] for item in queue}, {"NOTE-1", "NOTE-2"})
        second = import_records(self.root, self.root / "queue.jsonl", self.root / "import.sqlite")
        self.assertEqual(second["imported"], 0)
        self.assertEqual(second["unchanged"], 2)

    def test_changed_record_is_reimported(self):
        queue = self.root / "queue.jsonl"
        import_records(self.root, queue, self.root / "import.sqlite")
        (self.root / "research" / "source-notes.json").write_text(json.dumps([
            {"id": "NOTE-1", "asset_id": "A1", "fact": "事实一改"},
        ]), encoding="utf-8")
        result = import_records(self.root, queue, self.root / "import.sqlite")
        self.assertEqual(result["imported"], 1)
        self.assertEqual(result["unchanged"], 0)

    def test_records_are_queue_entries_not_assets(self):
        result = import_records(self.root, self.root / "queue.jsonl", self.root / "import.sqlite")
        self.assertIn("notice", result)
        self.assertEqual(result["queue_records"], 2)


class AliasMigrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        assets = self.root / "assets"
        assets.mkdir(parents=True)
        (assets / "seed.json").write_text(json.dumps([
            {"asset_id": "DUP-1", "name": "莫比乌斯环", "domain": "数学拓扑", "visual_features": ["环"]},
            {"asset_id": "DUP-2", "name": "莫比乌斯环", "domain": "数学拓扑", "visual_features": ["环"]},
            {"asset_id": "UNIQ-1", "name": "引力透镜", "domain": "天体物理", "visual_features": ["弧"]},
        ]), encoding="utf-8")
        research = self.root / "research"
        research.mkdir(parents=True)
        (research / "taxonomy.json").write_text(json.dumps([{"domain_id": "D01", "domain": "数学拓扑", "categories": []}]), encoding="utf-8")
        (research / "asset-categories.json").write_text("{}", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_sheet_keeps_ids_and_leaves_decisions_null(self):
        sheet = build_sheet(self.root)
        self.assertEqual(sheet["duplicate_name_groups"], 1)
        group = sheet["groups"][0]
        self.assertEqual({item["asset_id"] for item in group["records"]}, {"DUP-1", "DUP-2"})
        self.assertIsNone(group["decision"])
        self.assertIsNone(group["decided_by"])
        self.assertEqual(sheet["mode"], "reviewable_alias_migration")

    def test_write_and_audit_report_undecided_groups(self):
        target = self.root / "aliases.json"
        write_sheet(self.root, target)
        self.assertTrue(target.exists())
        result = audit(self.root)
        self.assertEqual(result["duplicate_name_groups"], 1)
        self.assertEqual(result["undecided_groups"], 1)
        self.assertEqual(result["auto_merged"], 0)
        self.assertEqual(result["auto_deleted"], 0)


if __name__ == "__main__":
    unittest.main()
