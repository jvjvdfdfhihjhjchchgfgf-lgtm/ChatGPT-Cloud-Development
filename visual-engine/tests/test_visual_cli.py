import json
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from visual_cli import (
    doctor_payload, main, search_payload, show_payload, status_payload,
    validate_payload,
)


def output_of(args):
    stream = StringIO()
    with redirect_stdout(stream):
        code = main(args)
    return code, json.loads(stream.getvalue())


class VisualCliTests(unittest.TestCase):
    def test_status_reports_partial_and_real_counts(self):
        result = status_payload()
        self.assertEqual(result["release_status"], "PARTIAL")
        self.assertEqual(result["assets"]["records"], 63)
        self.assertEqual(result["source_registry"]["registered_sources"], 12)
        self.assertEqual(result["dimension_registry"]["dimension_count"], 36)
        self.assertEqual(result["formal_asset_quality_gate"]["promotion_count"], 0)

    def test_search_and_show(self):
        result = search_payload("珐琅", limit=5)
        self.assertGreater(result["count"], 0)
        first = result["items"][0]["asset_id"]
        self.assertEqual(show_payload(first)["asset_id"], first)
        with self.assertRaises(ValueError):
            show_payload("missing")

    def test_validate_require_formal_checks_complete_asset_layer(self):
        report = validate_payload()
        self.assertTrue(report["valid"])
        self.assertEqual(report["formal_asset_quality_gate"]["schema_valid_records"], 0)
        complete = report["complete_visual_assets"]
        self.assertEqual(complete["complete_visual_assets"], 1000)
        self.assertEqual(complete["schema_valid_count"], 1000)
        self.assertEqual(complete["release_status"], "PARTIAL")
        strict = validate_payload(require_formal=True)
        self.assertTrue(strict["valid"])
        self.assertEqual(strict["complete_visual_assets"]["schema_valid_count"], 1000)

    def test_layer_search_and_show(self):
        result = search_payload("Biomineralization", limit=5, layer="complete_asset")
        self.assertEqual(result["count"], 1)
        first = result["items"][0]
        self.assertEqual(first["asset_layer"], "complete_asset")
        shown = show_payload(first["asset_id"], layer="complete_asset")
        self.assertEqual(shown["catalog_id"], first["catalog_id"])
        self.assertEqual(shown["payload"]["review"]["review_scope"], "visual_mapping")
        with self.assertRaises(ValueError):
            search_payload("", layer="unknown-layer")

    def test_doctor_and_help_commands(self):
        result = doctor_payload()
        self.assertIn("dimension_registry_36", result["checks"])
        code, output = output_of(["dimensions"])
        self.assertEqual(code, 0)
        self.assertEqual(output["dimension_count"], 36)
        code, output = output_of(["dimension-brief", "月白色角色，浅景深"])
        self.assertEqual(code, 0)
        self.assertEqual(len(output["dimensions"]), 36)

    def test_init_builds_local_database_without_promotion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "assets").mkdir()
            (root / "assets" / "seed.json").write_text(
                json.dumps([{"asset_id": "A1", "name": "seed", "domain": "领域",
                             "category": "类", "visual_features": ["线"], "source_type": "seed"}],
                           ensure_ascii=False),
                encoding="utf-8",
            )
            from visual_cli import init_payload
            result = init_payload(root)
            self.assertTrue(result["initialized"])
            self.assertEqual(result["assets"], 1)
            self.assertTrue((root / "build" / "assets.sqlite").exists())
            self.assertTrue((root / "build" / "tasks.sqlite").exists())

    def test_report_alias(self):
        code, output = output_of(["report"])
        self.assertEqual(code, 0)
        self.assertEqual(output["release_status"], "PARTIAL")

    def test_task_create_run_and_results_are_persistent(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "tasks.sqlite"
            code, created = output_of(["task", "create", "--asset-id", "CX001", "--db", str(db)])
            self.assertEqual(code, 0)
            self.assertEqual(created["status"], "pending")
            code, completed = output_of(["task", "run", created["task_id"], "--db", str(db)])
            self.assertEqual(code, 0)
            self.assertEqual(completed["status"], "completed")
            self.assertEqual(completed["progress"], 1.0)
            code, details = output_of(["task", "results", created["task_id"], "--db", str(db)])
            self.assertEqual(code, 0)
            self.assertEqual(len(details["results"]), 1)
            self.assertEqual(details["results"][0]["result"]["asset_id"], "CX001")
            self.assertEqual(details["results"][0]["result"]["promotion_performed"], False)

    def test_task_rejects_unknown_asset(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "tasks.sqlite"
            with redirect_stdout(StringIO()), redirect_stderr(StringIO()), self.assertRaises(SystemExit) as caught:
                main(["task", "create", "--asset-id", "missing", "--db", str(db)])
            self.assertEqual(caught.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
