"""Legacy seed -> formal Asset v1 migration tests (idempotent, honest enrichment)."""
import json
import tempfile
import unittest
from pathlib import Path

from domain_schema import Asset
from legacy_migration import migrate, migrate_record, load_migrated
from migration_preflight import load_legacy


class LegacyMigrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for name in ("seed.json", "domain-seeds.json", "creative_seeds_115.json"):
            target = self.root / "assets" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text((Path(__file__).resolve().parents[1] / "assets" / name).read_text(encoding="utf-8"), encoding="utf-8")
        research = self.root / "research"
        research.mkdir(parents=True, exist_ok=True)
        for name in ("source-notes.json", "sources.json"):
            source = Path(__file__).resolve().parents[1] / "research" / name
            if source.exists():
                (research / name).write_text(source.read_text(encoding="utf-8"), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_migrated_records_pass_strict_asset_v1(self):
        report = migrate(self.root)
        self.assertEqual(report["migrated_records"], 63)
        rows = load_migrated(self.root / "data" / "legacy-migration" / "legacy_assets_v1.jsonl")
        self.assertEqual(len(rows), 63)
        ids = [row["asset_id"] for row in rows]
        self.assertEqual(len(ids), len(set(ids)))
        for row in rows:
            model = Asset.from_dict(row)
            self.assertEqual(model.to_dict(), row)
            self.assertEqual(row["review"]["review_scope"], "legacy_seed_migration")
            self.assertEqual(row["review"]["reviewer_kind"], "system_rule")
            self.assertEqual(row["review"]["enrichment_review_status"], "not_human_reviewed")
            self.assertEqual(row["quality_status"], "candidate")
            self.assertEqual(row["research"]["visual_feature_origin"], "design_derivation")
            self.assertEqual(row["research"]["mechanism"], "")

    def test_migration_is_idempotent(self):
        first = migrate(self.root)
        rows_after_first = (self.root / "data" / "legacy-migration" / "legacy_assets_v1.jsonl").read_text(encoding="utf-8")
        second = migrate(self.root)
        rows_after_second = (self.root / "data" / "legacy-migration" / "legacy_assets_v1.jsonl").read_text(encoding="utf-8")
        self.assertEqual(rows_after_first, rows_after_second)
        self.assertEqual(second["migrated_records"], first["migrated_records"])

    def test_original_ids_and_features_are_preserved(self):
        migrate(self.root)
        seeds = {row["record"]["asset_id"]: row["record"] for row in load_legacy(self.root)}
        rows = {row["asset_id"]: row for row in load_migrated(self.root / "data" / "legacy-migration" / "legacy_assets_v1.jsonl")}
        self.assertEqual(set(seeds), set(rows))
        for asset_id, seed in seeds.items():
            row = rows[asset_id]
            self.assertEqual(row["canonical_name"], seed.get("name"))
            self.assertEqual(row["domain"], seed.get("domain"))
            self.assertEqual(row["visual_features"], seed.get("visual_features", []))
            self.assertEqual(row["aliases"], seed.get("aliases", []))

    def test_rule_derived_definitions_are_labelled(self):
        migrate(self.root)
        rows = load_migrated(self.root / "data" / "legacy-migration" / "legacy_assets_v1.jsonl")
        derived = [row for row in rows if row["research"]["fact_status"] == "legacy_seed_rule_derived_description"]
        documented = [row for row in rows if row["research"]["fact_status"] == "source_note_documented_fact"]
        self.assertEqual(len(rows), len(derived) + len(documented))
        self.assertTrue(all("不是已核验的科学事实" in row["definition"] for row in derived))

    def test_source_json_is_never_modified(self):
        seed_path = self.root / "assets" / "seed.json"
        seed_path.write_text(json.dumps([{"asset_id": "X1", "name": "测试", "domain": "天体物理",
                                         "visual_features": ["弧形光带"], "creative_applications": ["宇宙入口"]}]),
                             encoding="utf-8")
        before = seed_path.read_text(encoding="utf-8")
        migrate(self.root)
        self.assertEqual(seed_path.read_text(encoding="utf-8"), before)


if __name__ == "__main__":
    unittest.main()
