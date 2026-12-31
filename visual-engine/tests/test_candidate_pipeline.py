import json
from pathlib import Path
import unittest

from candidate_pipeline import OUTPUT, WAVES, build_report, load_pending_waves
from cku_visual import load as load_candidate_file
from cku_visual_batch import _manifest_hash
from complete_assets import load_complete_assets, load_mappings


class CandidatePipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_report()
        cls.pending = load_pending_waves()

    def test_pipeline_is_1000_complete_and_zero_pending(self):
        report = self.report
        self.assertTrue(report["all_checks_passed"], report["checks"])
        self.assertEqual(report["release_status"], "PARTIAL")
        self.assertEqual(report["complete_visual_assets"], 1000)
        self.assertEqual(report["pending_candidates"], 0)
        self.assertEqual(report["pipeline_total"], 1000)
        self.assertEqual(report["counts_toward_10000"], 1000)
        self.assertEqual(report["remaining_to_1000_complete"], 0)
        self.assertEqual(report["remaining_to_10000"], 9000)
        self.assertTrue(report["milestone_1000_reached"])
        self.assertEqual(report["target_1000"], 1000)
        self.assertEqual(report["target_10000"], 10000)

    def test_wave_candidates_promoted_while_raw_files_keep_historical_markers(self):
        complete_ids = {row["asset_id"] for row in load_complete_assets()}
        accepted = {row["mapping_id"] for row in load_mappings()}
        wave_ids = {row["mapping"]["mapping_id"] for row in self.pending}
        self.assertEqual(len(self.pending), 600)
        self.assertEqual(len(wave_ids), 600)
        self.assertEqual(len(accepted), 1000)
        self.assertEqual(len(complete_ids), 1000)
        self.assertTrue(wave_ids <= accepted)
        self.assertTrue({"VA-" + item for item in wave_ids} <= complete_ids)
        self.assertEqual(self.report["promoted_wave_candidates"], 600)
        self.assertEqual(self.report["raw_wave_candidates"], 600)
        for row in self.pending:
            mapping = row["mapping"]
            self.assertEqual(mapping["review_status"], "pending_review")
            self.assertIs(mapping["not_formal_asset"], True)
            self.assertEqual(mapping["validation_status"], "auto_candidate")
            self.assertEqual(mapping["visual_feature_origin"], "design_derivation")

    def test_review_requests_report_verified_human_acceptance_and_promotion(self):
        by_wave = self.report["by_wave"]
        self.assertEqual(set(by_wave), {"external_wave2", "cku_wave3"})
        self.assertEqual(by_wave["external_wave2"]["candidates"], 400)
        self.assertEqual(by_wave["cku_wave3"]["candidates"], 200)
        cku_wave = [row["mapping"] for row in self.pending if row["wave"] == "cku_wave3"]
        self.assertEqual(cku_wave[0]["mapping_id"], "CVA-301")
        self.assertEqual(cku_wave[-1]["mapping_id"], "CVA-500")
        requests = self.report["review_requests"]
        self.assertEqual({item["request_id"] for item in requests},
                         {"REVIEW-external_wave2", "REVIEW-cku_wave3"})
        expected = {
            "REVIEW-external_wave2": ("BATCH-b782f1884794144f", 400, 41, 0.1025),
            "REVIEW-cku_wave3": ("BATCH-5089a71f248e3190", 200, 59, 0.295),
        }
        for item in requests:
            batch_id, accepted, sampled, rate = expected[item["request_id"]]
            self.assertEqual(item["status"], "accepted_and_promoted")
            self.assertEqual(item["human_accepted"], accepted)
            self.assertTrue(item["promoted"])
            self.assertEqual(item["accepted_batch_id"], batch_id)
            self.assertEqual(item["reviewer"], "user")
            self.assertEqual(item["reviewer_kind"], "human")
            self.assertFalse(item["full_review"])
            self.assertEqual(item["sampled_count"], sampled)
            self.assertAlmostEqual(item["actual_sample_rate"], rate)
            wave_rows = [row["mapping"] for row in self.pending if row["wave"] == item["wave"]]
            self.assertEqual(item["manifest_hash"], _manifest_hash(wave_rows))
            wave = by_wave[item["wave"]]
            self.assertEqual(wave["promoted_mappings"], accepted)
            self.assertEqual(wave["promoted_complete_assets"], accepted)
            self.assertEqual(wave["pending_candidates"], 0)
            self.assertEqual(wave["review_status"], "accepted_and_promoted")
            self.assertEqual(wave["batch"]["batch_id"], batch_id)
            self.assertTrue(wave["batch"]["promoted"])
        self.assertEqual(by_wave["external_wave2"]["review_status"], "accepted_and_promoted")
        self.assertEqual(by_wave["cku_wave3"]["review_status"], "accepted_and_promoted")

    def test_pending_files_validate_and_planned_domains_are_recorded(self):
        total = 0
        for wave in WAVES:
            path = Path(wave["candidate_file"])
            self.assertTrue(path.exists())
            count = len(load_candidate_file(path))
            self.assertEqual(count, self.report["by_wave"][wave["wave"]]["candidates"])
            total += count
        self.assertEqual(total, len(self.pending))
        self.assertEqual(set(self.report["by_wave"]["external_wave2"]["by_planned_domain"]), {
            "东方幻想", "哲学意识", "天体物理", "建筑空间", "数学拓扑",
            "未来科幻", "海洋科学", "生成艺术", "量子物理", "高级时装",
        })
        self.assertIn("工业设计", self.report["by_wave"]["cku_wave3"]["by_planned_domain"])
        self.assertEqual(len(self.report["by_domain"]), 20)
        for domain, row in self.report["by_domain"].items():
            self.assertEqual(row["pending_candidates_approx"], 0)
            self.assertEqual(row["pipeline_approx"], row["complete_assets"])
        self.assertEqual(set(self.report["domains_below_50_complete"]), {
            "仿生学", "地质矿物", "植物形态", "珠宝金工", "世界神话", "电影摄影",
        })
        self.assertEqual(self.report["domains_below_50_complete"], self.report["domains_below_50_after_pending"])

    def test_committed_report_matches_checks(self):
        saved = json.loads(OUTPUT.read_text(encoding="utf-8"))
        self.assertTrue(saved["all_checks_passed"])
        self.assertEqual(saved["pipeline_total"], 1000)
        self.assertEqual(saved["counts_toward_10000"], 1000)
        self.assertEqual(saved["pending_candidates"], 0)
        self.assertTrue(saved["milestone_1000_reached"])
        self.assertTrue(saved["limitations"])
        self.assertIn("0 candidates remain pending", saved["notice"])


if __name__ == "__main__":
    unittest.main()
