import json
from pathlib import Path
import tempfile
import unittest

from candidate_pipeline import OUTPUT as PIPELINE_OUTPUT, build_report, load_pending_waves
from candidate_review_packet import (
    HIGH_RISK_RULES,
    OUTPUT_DIR,
    build_packets,
    sample_key,
)
from cku_visual_batch import _manifest_hash


class CandidateReviewPacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generated_at = "2026-12-31T12:00:00Z"
        cls.tmp = tempfile.TemporaryDirectory()
        cls.index = build_packets(Path(cls.tmp.name), cls.generated_at)
        cls.packets = {
            item["request_id"]: json.loads((Path(cls.tmp.name) / f"{item['request_id']}.json").read_text(encoding="utf-8"))
            for item in cls.index["packets"]
        }
        cls.pending = load_pending_waves()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_index_reports_two_accepted_packets_with_batch_resolution(self):
        self.assertEqual(self.index["status"], "accepted_and_promoted")
        self.assertEqual(self.index["human_accepted"], 600)
        self.assertTrue(self.index["promoted"])
        self.assertEqual({item["request_id"] for item in self.index["packets"]},
                         {"REVIEW-external_wave2", "REVIEW-cku_wave3"})
        expected = {
            "REVIEW-external_wave2": ("BATCH-b782f1884794144f", 400),
            "REVIEW-cku_wave3": ("BATCH-5089a71f248e3190", 200),
        }
        for item in self.index["packets"]:
            batch_id, accepted = expected[item["request_id"]]
            self.assertEqual(item["status"], "accepted_and_promoted")
            self.assertEqual(item["human_accepted"], accepted)
            self.assertTrue(item["promoted"])
            self.assertEqual(item["batch_id"], batch_id)
            self.assertTrue((Path(self.tmp.name) / f"{item['request_id']}.md").exists())
            self.assertTrue((Path(self.tmp.name) / f"{item['request_id']}.json").exists())
        for packet in self.packets.values():
            batch_id, accepted = expected[packet["request_id"]]
            self.assertEqual(packet["status"], "accepted_and_promoted")
            self.assertEqual(packet["human_accepted"], accepted)
            self.assertTrue(packet["promoted"])
            resolution = packet["resolution"]
            self.assertEqual(resolution["batch_id"], batch_id)
            self.assertEqual(resolution["reviewer"], "user")
            self.assertEqual(resolution["reviewer_kind"], "human")
            self.assertEqual(resolution["decision"], "accept")
            self.assertFalse(resolution["full_review"])
            self.assertTrue(resolution["promoted"])
            self.assertTrue(resolution["reason"])
            self.assertIsNone(packet["decision_template"]["reviewer"])
            self.assertIsNone(packet["decision_template"]["decision"])
            for row in packet["items"]:
                self.assertIsNone(row["decision"])
                self.assertIsNone(row["reason"])

    def test_sampling_is_deterministic_ten_percent(self):
        self.assertEqual(self.packets["REVIEW-external_wave2"]["sample_count"], 40)
        self.assertEqual(self.packets["REVIEW-cku_wave3"]["sample_count"], 20)
        self.assertEqual(self.packets["REVIEW-external_wave2"]["candidate_count"], 400)
        self.assertEqual(self.packets["REVIEW-cku_wave3"]["candidate_count"], 200)
        for request_id, packet in self.packets.items():
            sample_ids = set(packet["sample_ids"])
            self.assertEqual(len(sample_ids), packet["sample_count"])
            self.assertTrue(sample_ids <= {row["mapping_id"] for row in packet["items"] if row["sample_included"]})
            wave_rows = [row["mapping"] for row in self.pending if "REVIEW-" + row["wave"] == request_id]
            expected = sorted(wave_rows, key=lambda item: sample_key(packet["wave"], item["mapping_id"]))[:packet["sample_count"]]
            self.assertEqual(packet["sample_ids"], [item["mapping_id"] for item in expected])
        # same seed/input yields identical selection (compare packet content, not temp paths)
        with tempfile.TemporaryDirectory() as other:
            build_packets(Path(other), self.generated_at)
            for item in self.index["packets"]:
                request_id = item["request_id"]
                first = json.loads((Path(self.tmp.name) / f"{request_id}.json").read_text(encoding="utf-8"))
                second = json.loads((Path(other) / f"{request_id}.json").read_text(encoding="utf-8"))
                self.assertEqual(second, first)

    def test_high_risk_items_are_full_reviewed_and_marked(self):
        external = self.packets["REVIEW-external_wave2"]
        cku = self.packets["REVIEW-cku_wave3"]
        self.assertEqual(external["high_risk_ids"], ["CVE-106"])
        self.assertEqual(external["union_review_count"], 41)
        self.assertEqual(cku["high_risk_count"], 42)
        self.assertEqual(cku["union_review_count"], 59)
        self.assertIn("few_visual_features", {reason for item in cku["items"] for reason in item["risk_reasons"]})
        self.assertIn("heuristic_keyword_domain", {reason for item in cku["items"] for reason in item["risk_reasons"]})
        self.assertIn("sparse_source_fact", {reason for item in cku["items"] for reason in item["risk_reasons"]})
        self.assertIn("placeholder_source_fact", {reason for item in cku["items"] for reason in item["risk_reasons"]})
        self.assertIn("CVA-450", cku["high_risk_ids"])
        self.assertIn("CVA-442", cku["high_risk_ids"])
        for packet in (external, cku):
            for item in packet["items"]:
                self.assertTrue(item["sample_included"] or item["high_risk"])
                self.assertEqual(item["review_status"], "pending_review")
                self.assertIs(item["not_formal_asset"], True)
                if item["high_risk"]:
                    self.assertIn(item["mapping_id"], packet["high_risk_ids"])
                    self.assertTrue(set(item["risk_reasons"]) <= set(HIGH_RISK_RULES))
        self.assertAlmostEqual(external["resolution"]["sample_rate_actual"], 0.1025)
        self.assertAlmostEqual(cku["resolution"]["sample_rate_actual"], 0.295)

    def test_manifest_hashes_and_review_ids_match_pipeline_and_saved_packets(self):
        report = build_report()
        pipeline_hashes = {item["request_id"]: item["manifest_hash"] for item in report["review_requests"]}
        wave_rows = {wave: [row["mapping"] for row in self.pending if row["wave"] == wave]
                     for wave in ("external_wave2", "cku_wave3")}
        for wave, request_id in (("external_wave2", "REVIEW-external_wave2"), ("cku_wave3", "REVIEW-cku_wave3")):
            packet = self.packets[request_id]
            self.assertEqual(packet["manifest_hash"], pipeline_hashes[request_id])
            self.assertEqual(packet["manifest_hash"], _manifest_hash(wave_rows[wave]))
        saved_index = json.loads((OUTPUT_DIR / "index.json").read_text(encoding="utf-8"))
        self.assertEqual(saved_index["status"], "accepted_and_promoted")
        self.assertEqual(saved_index["human_accepted"], 600)
        self.assertTrue(saved_index["promoted"])
        saved = {item["request_id"]: json.loads((OUTPUT_DIR / f"{item['request_id']}.json").read_text(encoding="utf-8"))
                 for item in saved_index["packets"]}
        self.assertEqual(set(saved), {"REVIEW-external_wave2", "REVIEW-cku_wave3"})
        for request_id, packet in saved.items():
            self.assertEqual(packet["status"], "accepted_and_promoted")
            self.assertEqual(packet["sample_ids"], self.packets[request_id]["sample_ids"])
            self.assertEqual(packet["high_risk_ids"], self.packets[request_id]["high_risk_ids"])
            self.assertEqual(packet["union_review_ids"], self.packets[request_id]["union_review_ids"])
            self.assertEqual(packet["manifest_hash"], self.packets[request_id]["manifest_hash"])
            self.assertEqual(packet["resolution"]["batch_id"], self.packets[request_id]["resolution"]["batch_id"])
        self.assertEqual(json.loads(PIPELINE_OUTPUT.read_text(encoding="utf-8"))["pending_candidates"], 0)

    def test_markdown_contains_ids_batch_resolution_and_scope_notice(self):
        external_md = (Path(self.tmp.name) / "REVIEW-external_wave2.md").read_text(encoding="utf-8")
        cku_md = (Path(self.tmp.name) / "REVIEW-cku_wave3.md").read_text(encoding="utf-8")
        for mapping_id in ("CVE-440", "CVE-106"):
            self.assertIn(mapping_id, external_md)
        for mapping_id in ("CVA-384", "CVA-394", "CVA-434", "CVA-450", "CVA-442"):
            self.assertIn(mapping_id, cku_md)
        for markdown, batch_id, accepted, union in (
            (external_md, "BATCH-b782f1884794144f", 400, 41),
            (cku_md, "BATCH-5089a71f248e3190", 200, 59),
        ):
            self.assertIn("accepted_and_promoted", markdown)
            self.assertIn(f"human_accepted={accepted}", markdown)
            self.assertIn(batch_id, markdown)
            self.assertIn("人工确认结果", markdown)
            self.assertIn(f"人工审核覆盖并集 {union} 条", markdown)
            self.assertIn("未逐条全量复核", markdown)
            self.assertIn("not_human_reviewed", markdown)
        self.assertIn("Criminal Law", cku_md)
        self.assertIn("确认 external_wave2 整批接受", external_md)
        self.assertIn("接受规则近似域与占位事实风险", cku_md)


if __name__ == "__main__":
    unittest.main()
