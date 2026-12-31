import json
from pathlib import Path
import shutil
import tempfile
import unittest

from complete_assets import (
    DEFAULT_BASELINE, DEFAULT_MANIFEST, DEFAULT_OUTPUT, EXPECTED_MAPPING_COUNT,
    audit, build, create_baseline_manifest, load_complete_assets, load_mappings,
    verify_baseline,
)
from domain_schema import Asset
from source_registry import load_sources

ROOT = Path(__file__).resolve().parents[1]
FILES_TO_COPY = (
    "data/cku-public/visual_assets.jsonl",
    "data/cku-public/visual_batch_decisions.jsonl",
    "data/cku-public/visual_candidates.jsonl",
    "data/cku-public/visual_candidates_auto.jsonl",
    "data/cku-public/visual_candidates_expansion.jsonl",
    "data/public-external/visual_candidates_external.jsonl",
    "data/public-external/visual_candidates_external_wave2.jsonl",
    "data/cku-public/visual_candidates_expansion_wave3.jsonl",
    "data/public-external/assets.jsonl",
    "data/public-external/assets_wave2.jsonl",
    "data/cku-public/knowledge_assets.public.jsonl.gz",
    "research/sources.json",
    "research/taxonomy.json",
    "research/dimensions.json",
)


class CompleteAssetLayerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load_complete_assets(DEFAULT_OUTPUT)
        cls.by_id = {row["asset_id"]: row for row in cls.rows}
        cls.manifest = json.loads(DEFAULT_MANIFEST.read_text(encoding="utf-8"))

    def test_1000_strict_assets_cover_1000_accepted_mappings(self):
        mappings = load_mappings()
        self.assertEqual(len(self.rows), EXPECTED_MAPPING_COUNT)
        self.assertEqual(len(self.rows), 1000)
        self.assertEqual(len(mappings), 1000)
        self.assertEqual({row["asset_id"] for row in self.rows},
                         {row["visual_asset_id"] for row in mappings})
        for row in self.rows:
            self.assertEqual(Asset.from_dict(row).to_dict(), row)
            self.assertEqual(row["schema_version"], 1)
            self.assertEqual(row["quality_status"], "researched")
            self.assertEqual(row["evidence_level"], "derived")

    def test_research_fields_and_honest_labels(self):
        for row in self.rows:
            research = row["research"]
            for key in ("fact", "visual_atoms", "creative_translation", "limits", "mechanism_status"):
                self.assertIn(key, research)
            self.assertTrue(research["fact"])
            self.assertTrue(research["visual_atoms"])
            self.assertTrue(research["creative_translation"])
            self.assertEqual(research["visual_feature_origin"], "design_derivation")
            self.assertEqual(research["mechanism"], "")
            self.assertEqual(research["mechanism_status"], "not_documented_in_selected_public_metadata")
            self.assertIn("未单独经过人工审核", research["limits"])

    def test_review_scope_is_mapping_level_not_enrichment(self):
        full_review = 0
        sampled = 0
        for row in self.rows:
            review = row["review"]
            self.assertEqual(review["review_scope"], "visual_mapping")
            self.assertEqual(review["mapping_review_status"], "human_accepted")
            self.assertEqual(review["reviewer"], "user")
            self.assertEqual(review["reviewer_kind"], "human")
            self.assertEqual(review["enrichment_review_status"], "not_human_reviewed")
            self.assertIn("research", review["enrichment_fields"])
            self.assertNotIn("research", review["reviewed_fields"])
            if review["full_review"]:
                full_review += 1
                self.assertEqual(review["sample_rate"], 1.0)
            else:
                sampled += 1
                self.assertLess(review["sample_rate"], 1.0)
        self.assertEqual(full_review, 400)
        self.assertEqual(sampled, 600)

    def test_all_20_visual_domains_covered_and_sources_resolve(self):
        domains = {row["domain"] for row in self.rows}
        self.assertEqual(len(domains), 20)
        known_sources = {item.source_id for item in load_sources()}
        for row in self.rows:
            self.assertTrue(set(row["source_refs"]) <= known_sources)
            assignment = row["research"]["domain_assignment"]
            self.assertIn(assignment["method"], {"external_source_domain", "cku_visual_domain_rule"})
            self.assertTrue(assignment["rule"])
        result = audit()
        self.assertEqual(result["domains_missing"], [])
        self.assertEqual(result["unresolved_source_refs"], [])
        self.assertEqual(result["unknown_dimension_tags"], [])
        self.assertEqual(result["by_domain_method"]["external_source_domain"], 500)
        self.assertEqual(result["by_domain_method"]["cku_visual_domain_rule"], 500)
        self.assertEqual(result["by_domain_rule_kind"]["exact_title"], 9)
        self.assertEqual(result["by_domain_rule_kind"]["keyword"], 71)
        self.assertEqual(result["by_domain_rule_kind"]["source_default"], 420)
        self.assertEqual(result["by_domain_rule_kind"]["external_assets.primary_domain"], 500)
        below_50 = {domain for domain, count in result["by_domain"].items() if count < 50}
        self.assertEqual(below_50, {"仿生学", "地质矿物", "植物形态", "珠宝金工", "世界神话", "电影摄影"})

    def test_external_assets_keep_external_visual_domain(self):
        external = [row for row in self.rows if row["asset_id"].startswith("VA-CVE-")]
        self.assertEqual(len(external), 500)
        for row in external:
            self.assertEqual(row["research"]["domain_assignment"]["method"], "external_source_domain")
            self.assertTrue(row["research"]["source_url"].startswith("https://"))

    def test_manifest_and_status_stay_partial(self):
        manifest = self.manifest
        self.assertEqual(manifest["complete_visual_asset_count"], 1000)
        self.assertEqual(manifest["source_mapping_count"], 1000)
        self.assertEqual(manifest["target_1000"], 1000)
        self.assertTrue(manifest["milestone_1000_reached"])
        self.assertEqual(manifest["remaining_to_1000"], 0)
        self.assertEqual(manifest["target_10000"], 10000)
        self.assertEqual(manifest["remaining_to_10000"], 9000)
        self.assertEqual(manifest["release_status"], "PARTIAL")
        self.assertTrue(manifest["all_mappings_upgraded"])
        self.assertEqual(manifest["schema_valid_count"], 1000)
        self.assertEqual(manifest["review"]["mapping_human_accepted"], 1000)
        self.assertEqual(manifest["review"]["enrichment_human_reviewed"], 0)
        self.assertEqual(manifest["research"]["with_mechanism"], 0)
        self.assertEqual(manifest["research"]["fact_status_counts"], {
            "identifier_only_no_definition_in_selected_public_metadata": 41,
            "source_documented_public_definition": 959,
        })
        baseline = verify_baseline()
        self.assertEqual(manifest["mapping_baseline_id"], baseline["baseline_id"])
        self.assertEqual(baseline["baseline_version"], 2)
        self.assertEqual(baseline["supersedes_baseline_id"], "MAPBASE-569245aa52b19285")

    def test_wave_inputs_are_frozen_and_promoted_in_complete_layer(self):
        baseline = verify_baseline()
        paths = {entry["path"] for entry in baseline["files"].values()}
        self.assertIn("data/public-external/visual_candidates_external_wave2.jsonl", paths)
        self.assertIn("data/cku-public/visual_candidates_expansion_wave3.jsonl", paths)
        self.assertIn("data/public-external/assets_wave2.jsonl", paths)
        self.assertEqual(baseline["counts"]["candidates"], 1000)
        self.assertEqual(baseline["counts"]["external_assets"], 500)
        self.assertEqual(baseline["counts"]["mappings"], 1000)
        self.assertEqual(baseline["counts"]["batches"], 5)
        complete_ids = {row["asset_id"] for row in self.rows}
        self.assertIn("VA-CVE-101", complete_ids)
        self.assertIn("VA-CVE-500", complete_ids)
        self.assertIn("VA-CVA-301", complete_ids)
        self.assertIn("VA-CVA-500", complete_ids)
        wave2_path = ROOT / "data" / "public-external" / "visual_candidates_external_wave2.jsonl"
        wave3_path = ROOT / "data" / "cku-public" / "visual_candidates_expansion_wave3.jsonl"
        for path in (wave2_path, wave3_path):
            wave_ids = {"VA-" + json.loads(line)["mapping_id"]
                        for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}
            self.assertTrue(wave_ids)
            self.assertTrue(wave_ids <= complete_ids)


class BaselineFreezeTests(unittest.TestCase):
    def _root(self, tmp):
        root = Path(tmp)
        for relative in FILES_TO_COPY:
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, target)
        return root

    def test_baseline_detects_input_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root(tmp)
            created = create_baseline_manifest(root)
            self.assertEqual(created["expected_mapping_count"], 1000)
            self.assertEqual(verify_baseline(root)["baseline_id"], created["baseline_id"])
            target = root / "research" / "sources.json"
            target.write_text(target.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "baseline drift"):
                verify_baseline(root)
            with self.assertRaisesRegex(ValueError, "baseline drift"):
                create_baseline_manifest(root)
            refreshed = create_baseline_manifest(root, force=True)
            self.assertNotEqual(refreshed["baseline_id"], created["baseline_id"])

    def test_temp_root_build_matches_repository_layer(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root(tmp)
            create_baseline_manifest(root)
            manifest = build(root)
            rows = load_complete_assets(root / "data" / "complete-assets" / "visual_assets_v1.jsonl")
            self.assertEqual(len(rows), 1000)
            self.assertEqual(manifest["remaining_to_10000"], 9000)
            self.assertEqual(manifest["by_domain"], self.manifest_by_domain())
            self.assertEqual(rows, load_complete_assets(DEFAULT_OUTPUT))

    @staticmethod
    def manifest_by_domain():
        return json.loads(DEFAULT_MANIFEST.read_text(encoding="utf-8"))["by_domain"]


if __name__ == "__main__":
    unittest.main()
