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
    "data/public-external/assets.jsonl",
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

    def test_400_strict_assets_cover_400_accepted_mappings(self):
        mappings = load_mappings()
        self.assertEqual(len(self.rows), EXPECTED_MAPPING_COUNT)
        self.assertEqual(len(self.rows), 400)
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
        for row in self.rows:
            review = row["review"]
            self.assertEqual(review["review_scope"], "visual_mapping")
            self.assertEqual(review["mapping_review_status"], "human_accepted")
            self.assertEqual(review["reviewer_kind"], "human")
            self.assertEqual(review["enrichment_review_status"], "not_human_reviewed")
            self.assertIn("research", review["enrichment_fields"])
            self.assertNotIn("research", review["reviewed_fields"])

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
        self.assertEqual(result["by_domain_method"]["external_source_domain"], 100)
        self.assertEqual(result["by_domain_method"]["cku_visual_domain_rule"], 300)

    def test_external_assets_keep_external_visual_domain(self):
        external = [row for row in self.rows if row["asset_id"].startswith("VA-CVE-")]
        self.assertEqual(len(external), 100)
        for row in external:
            self.assertEqual(row["research"]["domain_assignment"]["method"], "external_source_domain")
            self.assertTrue(row["research"]["source_url"].startswith("https://"))

    def test_manifest_and_status_stay_partial(self):
        manifest = self.manifest
        self.assertEqual(manifest["complete_visual_asset_count"], 400)
        self.assertEqual(manifest["target_10000"], 10000)
        self.assertEqual(manifest["remaining_to_10000"], 9600)
        self.assertEqual(manifest["release_status"], "PARTIAL")
        self.assertTrue(manifest["all_mappings_upgraded"])
        self.assertEqual(manifest["schema_valid_count"], 400)
        self.assertEqual(manifest["review"]["mapping_human_accepted"], 400)
        self.assertEqual(manifest["review"]["enrichment_human_reviewed"], 0)
        self.assertEqual(manifest["research"]["with_mechanism"], 0)
        baseline = verify_baseline()
        self.assertEqual(manifest["mapping_baseline_id"], baseline["baseline_id"])

    def test_wave2_candidates_are_not_in_baseline_or_complete_layer(self):
        baseline = verify_baseline()
        self.assertFalse(any("wave2" in entry["path"] for entry in baseline["files"].values()))
        self.assertEqual(baseline["counts"]["candidates"], 400)
        complete_ids = {row["asset_id"] for row in self.rows}
        wave2_path = ROOT / "data" / "public-external" / "visual_candidates_external_wave2.jsonl"
        if wave2_path.exists():
            wave2_ids = {"VA-" + json.loads(line)["mapping_id"]
                         for line in wave2_path.read_text(encoding="utf-8").splitlines() if line.strip()}
            self.assertTrue(wave2_ids)
            self.assertFalse(wave2_ids & complete_ids)
        self.assertNotIn("VA-CVE-101", complete_ids)
        self.assertNotIn("VA-CVE-500", complete_ids)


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
            self.assertEqual(created["expected_mapping_count"], 400)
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
            self.assertEqual(len(rows), 400)
            self.assertEqual(manifest["remaining_to_10000"], 9600)
            self.assertEqual(manifest["by_domain"], self.manifest_by_domain())
            self.assertEqual(rows, load_complete_assets(DEFAULT_OUTPUT))

    @staticmethod
    def manifest_by_domain():
        return json.loads(DEFAULT_MANIFEST.read_text(encoding="utf-8"))["by_domain"]


if __name__ == "__main__":
    unittest.main()
