import json
from pathlib import Path
import tempfile
import unittest

from research_audit import audit


class ResearchAuditTests(unittest.TestCase):
    def make_root(self, root):
        (root / "assets").mkdir()
        (root / "research").mkdir()
        assets = [
            {"asset_id": "A1", "name": "引力 透镜", "domain": "物理", "research_status": "candidate"},
            {"asset_id": "A2", "name": "引力透镜", "domain": "设计", "review_status": "pending"},
            {"asset_id": "A3", "name": "珐琅", "domain": "工艺", "quality_status": "approved", "source_refs": ["S1"]},
        ]
        (root / "assets" / "seed.json").write_text(json.dumps(assets, ensure_ascii=False), encoding="utf-8")
        (root / "research" / "asset-categories.json").write_text(
            json.dumps({"A1": "P.C1", "A2": "P.C1", "A3": "P.C1"}), encoding="utf-8")
        (root / "research" / "taxonomy.json").write_text(
            json.dumps([{"domain": "物理", "categories": [{"category_id": "P.C1", "name": "光学"}]}]), encoding="utf-8")
        (root / "research" / "source-notes.json").write_text(
            json.dumps([{"asset_id": "A1", "url": "https://example.org/a"}]), encoding="utf-8")
        (root / "research" / "enrichment.json").write_text("[]", encoding="utf-8")
        (root / "research" / "deep-research.json").write_text("[]", encoding="utf-8")

    def test_counts_duplicates_and_status_are_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_root(root)
            result = audit(root)
        self.assertEqual(result["assets"]["records"], 3)
        self.assertEqual(result["assets"]["unique_ids"], 3)
        self.assertEqual(result["assets"]["unique_normalized_names"], 2)
        self.assertEqual(len(result["assets"]["duplicate_name_groups"]), 1)
        self.assertEqual(result["assets"]["approved_or_verified_records"], 1)
        self.assertEqual(result["assets"]["direct_source_reference_records"], 1)

    def test_taxonomy_and_research_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_root(root)
            result = audit(root)
        self.assertEqual(result["taxonomy"]["mapped_assets"], 3)
        self.assertEqual(result["taxonomy"]["unmapped_asset_ids"], [])
        self.assertEqual(result["research_references"]["source_note_asset_ids"], ["A1"])
        self.assertFalse(result["research_references"]["url_verification_performed"])
        self.assertFalse(result["research_references"]["human_review_verification_performed"])

    def test_malformed_input_fails_clearly(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "assets").mkdir()
            (root / "assets" / "seed.json").write_text("not-json", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid audit input assets/seed.json"):
                audit(root)

    def test_empty_catalog_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "assets").mkdir()
            with self.assertRaisesRegex(ValueError, "no asset records"):
                audit(root)

    def test_source_registry_and_quality_gate_are_reported_separately(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_root(root)
            result = audit(root)
        self.assertEqual(result["source_registry"]["registered_sources"], 0)
        self.assertEqual(result["source_registry"]["assets_without_source_refs"], 2)
        self.assertEqual(result["source_registry"]["research_records"], 1)
        self.assertEqual(result["source_registry"]["research_source_reference_count"], 0)
        self.assertEqual(result["formal_asset_quality_gate"]["schema_valid_records"], 0)
        self.assertEqual(result["formal_asset_quality_gate"]["promotion_count"], 0)

    def test_live_research_source_ids_resolve_without_asset_promotion(self):
        result = audit()
        registry = result["source_registry"]
        self.assertEqual(registry["registered_sources"], 12)
        self.assertEqual(registry["research_records"], 10)
        self.assertEqual(registry["research_source_reference_count"], 12)
        self.assertEqual(registry["unresolved_research_source_ids"], [])
        self.assertEqual(registry["assets_without_source_refs"], 63)
        self.assertEqual(result["dimension_registry"]["dimension_count"], 36)
        self.assertEqual(result["dimension_registry"]["weights_calibrated"], False)
        self.assertEqual(result["formal_asset_quality_gate"]["promotion_count"], 0)


if __name__ == "__main__":
    unittest.main()
