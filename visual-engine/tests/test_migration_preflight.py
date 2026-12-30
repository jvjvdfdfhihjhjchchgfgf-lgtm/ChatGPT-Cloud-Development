import json
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from migration_preflight import main, preflight


NOW = "2026-12-30T12:00:00Z"


def formal_asset(asset_id, name):
    return {
        "asset_id": asset_id, "canonical_name": name, "language": "zh", "domain": "物理",
        "asset_type": "optical_phenomenon", "definition": "有来源支持的定义。",
        "visual_description": "可见形态说明。", "visual_features": ["弧形光带"],
        "dimension_tags": ["form", "light"], "usage_scenarios": ["视觉研究"],
        "combination_rules": [], "incompatibilities": [], "related_assets": [],
        "source_refs": ["SRC-1"], "evidence_level": "source_documented", "confidence": 0.7,
        "quality_status": "researched", "created_at": NOW, "updated_at": NOW,
        "schema_version": 1,
    }


class MigrationPreflightTests(unittest.TestCase):
    def make_root(self, root, assets, notes=None):
        (root / "assets").mkdir()
        (root / "research").mkdir()
        (root / "assets" / "seed.json").write_text(json.dumps(assets, ensure_ascii=False), encoding="utf-8")
        (root / "research" / "source-notes.json").write_text(
            json.dumps(notes or [], ensure_ascii=False), encoding="utf-8")
        return root / "assets" / "seed.json"

    def test_legacy_rows_are_reported_without_migration_or_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = self.make_root(root, [
                {"asset_id": "A1", "name": "引力透镜", "domain": "天体物理",
                 "category": "研究种子", "visual_features": ["弧形光带"], "source_type": "research_seed"},
                {"asset_id": "A2", "name": "引力 透镜", "domain": "艺术",
                 "category": "原创种子", "visual_features": ["弧形光带"], "source_type": "original_design"},
            ], [{"asset_id": "A1", "url": "https://example.org/ref", "fact": "声明"}])
            before = path.read_bytes()
            report = preflight(root)
            after = path.read_bytes()
        self.assertEqual(before, after)
        self.assertEqual(report["summary"]["legacy_records"], 2)
        self.assertEqual(report["summary"]["already_formal_v1"], 0)
        self.assertEqual(report["summary"]["requires_manual_enrichment"], 2)
        self.assertEqual(report["summary"]["duplicate_name_groups"], 1)
        self.assertFalse(report["summary"]["formal_migration_applied"])
        row = report["records"][0]
        self.assertEqual(row["safe_draft_mapping"]["canonical_name"], "引力透镜")
        self.assertNotIn("evidence_level", row["safe_draft_mapping"])
        self.assertEqual(row["source_note_rows"], 1)
        self.assertFalse(row["source_note_is_formal_source_ref"])
        self.assertEqual(row["review_only_fields"]["legacy_source_type"], "research_seed")

    def test_valid_formal_asset_is_recognized_but_not_modified(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = formal_asset("A1", "薄膜干涉")
            path = self.make_root(root, [payload])
            before = path.read_bytes()
            report = preflight(root)
            after = path.read_bytes()
        self.assertEqual(after, before)
        self.assertEqual(report["summary"]["already_formal_v1"], 1)
        self.assertEqual(report["records"][0]["preflight_status"], "already_formal_v1")
        self.assertFalse(report["records"][0]["migration_applied"])

    def test_strict_exit_flags_legacy_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_root(root, [{"asset_id": "A1", "name": "seed", "domain": "领域",
                                   "category": "类", "visual_features": ["线"], "source_type": "seed"}])
            output = StringIO()
            with redirect_stdout(output):
                exit_code = main(["--strict"], root=root)
        self.assertEqual(exit_code, 2)
        self.assertEqual(json.loads(output.getvalue())["summary"]["requires_manual_enrichment"], 1)

    def test_output_is_exclusive_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_root(root, [{"asset_id": "A1", "name": "seed", "domain": "领域",
                                   "category": "类", "visual_features": ["线"], "source_type": "seed"}])
            output = root / "report.json"
            self.assertEqual(main(["--output", str(output)], root=root), 0)
            original = output.read_bytes()
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as caught:
                main(["--output", str(output)], root=root)
            self.assertEqual(caught.exception.code, 2)
            self.assertEqual(output.read_bytes(), original)
            self.assertEqual(json.loads(original)["summary"]["legacy_records"], 1)

    def test_malformed_assets_fail_without_silent_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "assets").mkdir()
            (root / "assets" / "seed.json").write_text("{broken", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid assets/seed.json"):
                preflight(root)


if __name__ == "__main__":
    unittest.main()
