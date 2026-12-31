"""Tests for CLI export/import and the synthetic performance benchmark."""
import json
import tempfile
import unittest
from pathlib import Path

from visual_cli import export_payload, import_payload


class ExportImportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_export_writes_jsonl_and_manifest(self):
        result = export_payload("complete_asset", self.dir / "export")
        self.assertEqual(result["records"], 1063)
        rows = [json.loads(line) for line in (self.dir / "export" / "assets.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual(len(rows), 1063)
        self.assertTrue((self.dir / "export" / "export_manifest.json").exists())

    def test_import_validates_without_promotion(self):
        exported = export_payload("complete_asset", self.dir / "export")
        result = import_payload(exported["jsonl"], self.dir / "staging")
        self.assertEqual(result["validated"], 1063)
        self.assertEqual(result["invalid"], 0)
        self.assertEqual(result["mode"], "staging_only_no_promotion")
        self.assertTrue((self.dir / "staging" / "staged_import.jsonl").exists())

    def test_import_reports_invalid_records(self):
        source = self.dir / "bad.jsonl"
        source.write_text(json.dumps({"asset_id": "X"}) + "\n", encoding="utf-8")
        result = import_payload(source, self.dir / "staging")
        self.assertEqual(result["validated"], 0)
        self.assertEqual(result["invalid"], 1)


class PerformanceBenchmarkTests(unittest.TestCase):
    def test_synthetic_benchmark_runs_at_small_scale(self):
        from performance_benchmark import run
        result = run(scales=(500,))
        self.assertTrue(result["synthetic"])
        self.assertEqual(result["import_500"]["rows"], 500)
        self.assertIn("elapsed_seconds", result["query_500"])
        self.assertIn("notice", result)


if __name__ == "__main__":
    unittest.main()
