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

    def test_pipeline_is_1000_but_only_400_count_toward_target(self):
        report = self.report
        self.assertTrue(report["all_checks_passed"], report["checks"])
        self.assertEqual(report["release_status"], "PARTIAL")
        self.assertEqual(report["complete_visual_assets"], 400)
        self.assertEqual(report["pending_candidates"], 600)
        self.assertEqual(report["pipeline_total"], 1000)
        self.assertEqual(report["counts_toward_10000"], 400)
        self.assertEqual(report["remaining_to_1000_complete"], 600)
        self.assertEqual(report["remaining_to_10000"], 9600)
        self.assertEqual(report["target_1000"], 1000)
        self.assertEqual(report["target_10000"], 10000)

    def test_pending_waves_remain_pending_and_do_not_overlap_complete_assets(self):
        complete_ids = {row["asset_id"] for row in load_complete_assets()}
        accepted = {row["mapping_id"] for row in load_mappings()}
        pending_ids = {row["mapping"]["mapping_id"] for row in self.pending}
        self.assertEqual(len(self.pending), 600)
        self.assertEqual(len(pending_ids), 600)
        self.assertFalse(pending_ids & accepted)
        self.assertFalse({"VA-" + item for item in pending_ids} & complete_ids)
        for row in self.pending:
            mapping = row["mapping"]
            self.assertEqual(mapping["review_status"], "pending_review")
            self.assertIs(mapping["not_formal_asset"], True)
            self.assertEqual(mapping["validation_status"], "auto_candidate")
            self.assertEqual(mapping["visual_feature_origin"], "design_derivation")

    def test_wave_counts_and_review_requests_do_not_claim_human_acceptance(self):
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
        for item in requests:
            self.assertEqual(item["status"], "pending_human_review")
            self.assertEqual(item["human_accepted"], 0)
            self.assertFalse(item["promoted"])
            wave_rows = [row["mapping"] for row in self.pending if row["wave"] == item["wave"]]
            self.assertEqual(item["manifest_hash"], _manifest_hash(wave_rows))
        self.assertEqual(by_wave["external_wave2"]["review_status"], "pending_human_review")
        self.assertEqual(by_wave["cku_wave3"]["review_status"], "pending_human_review")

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
            self.assertEqual(row["pipeline_approx"], row["complete_assets"] + row["pending_candidates_approx"])
        self.assertIn("珠宝金工", self.report["domains_below_50_after_pending"])

    def test_committed_report_matches_checks(self):
        saved = json.loads(OUTPUT.read_text(encoding="utf-8"))
        self.assertTrue(saved["all_checks_passed"])
        self.assertEqual(saved["pipeline_total"], 1000)
        self.assertEqual(saved["counts_toward_10000"], 400)
        self.assertTrue(saved["limitations"])
        self.assertIn("not complete assets", saved["notice"])


if __name__ == "__main__":
    unittest.main()
