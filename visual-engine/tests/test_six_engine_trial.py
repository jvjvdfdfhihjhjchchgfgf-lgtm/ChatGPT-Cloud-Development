import json
from pathlib import Path
import tempfile
import unittest

from domain_schema import Concept, DirectorPlan, EvaluationResult
from six_engine_trial import DEFAULT_OUTPUT, run_trial


class SixEngineTrialTests(unittest.TestCase):
    def test_current_complete_assets_pass_structural_trial(self):
        report = run_trial(created_at="2026-12-31T09:00:00Z")
        self.assertTrue(report["all_checks_passed"], report["checks"])
        self.assertEqual(report["release_status"], "PARTIAL")
        self.assertEqual(report["target"]["complete_visual_assets"], 1000)
        self.assertEqual(report["target"]["remaining_to_10000"], 9000)
        self.assertEqual(report["layers"]["complete_asset"], 1000)
        self.assertEqual(report["layers"]["legacy_seed"], 63)
        self.assertEqual(report["layers"]["visual_mapping"], 1000)
        engines = report["engines"]
        self.assertEqual(set(engines), {"research", "asset", "dimension", "concept", "director", "evaluation"})
        self.assertEqual(engines["research"]["with_mechanism"], 0)
        self.assertEqual(engines["research"]["mapping_human_accepted"], 1000)
        self.assertEqual(engines["research"]["enrichment_human_reviewed"], 0)
        self.assertEqual(engines["asset"]["complete_visual_assets"], 1000)
        self.assertEqual(engines["asset"]["domains_missing"], [])
        self.assertTrue(engines["dimension"]["unknowns_preserved"])
        self.assertEqual(engines["concept"]["concept_count"], 3)
        self.assertGreaterEqual(engines["concept"]["concept_count"], 1)
        self.assertEqual(engines["director"]["plan_count"], 3)
        self.assertEqual(engines["evaluation"]["evaluation_count"], 3)

    def test_trial_concepts_validate_against_typed_models_and_keep_review_scope(self):
        report = run_trial(created_at="2026-12-31T09:00:00Z")
        for item in report["engines"]["concept"]["concept_ids"]:
            self.assertTrue(item.startswith("CON-"))
        brief = {
            "subject": "VA-CVA-001",
            "profile": "concept",
            "keywords": ["星云"],
            "count": 2,
            "goal": "以生物矿化结构为主体、星云光色为对照的高端科普展览主视觉",
        }
        from typed_delivery import deliver
        delivery = deliver(brief, created_at="2026-12-31T09:00:00Z", layer="complete_asset")
        self.assertEqual(delivery["asset_layer"], "complete_asset")
        self.assertEqual(len(delivery["items"]), 2)
        for item in delivery["items"]:
            concept = Concept.from_dict(item["concept"])
            DirectorPlan.from_dict(item["director_plan"])
            EvaluationResult.from_dict(item["evaluation_result"])
            for asset in concept.provenance["assets"]:
                self.assertEqual(asset["asset_layer"], "complete_asset")
                self.assertEqual(asset["mapping_review_status"], "human_accepted")
                self.assertEqual(asset["enrichment_review_status"], "not_human_reviewed")
            self.assertFalse(concept.provenance["unlinked_assets"])
            self.assertTrue(concept.provenance["research_links"])

    def test_written_trial_report_matches_schema_and_limitations(self):
        saved = json.loads(DEFAULT_OUTPUT.read_text(encoding="utf-8"))
        self.assertTrue(saved["all_checks_passed"])
        self.assertEqual(saved["release_status"], "PARTIAL")
        for limitation in saved["limitations"]:
            self.assertIsInstance(limitation, str)
        self.assertTrue(any("rule-derived" in item for item in saved["limitations"]))
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "trial.json"
            report = run_trial(created_at="2026-12-31T09:00:00Z")
            target.write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
            self.assertTrue(json.loads(target.read_text(encoding="utf-8"))["all_checks_passed"])


if __name__ == "__main__":
    unittest.main()
