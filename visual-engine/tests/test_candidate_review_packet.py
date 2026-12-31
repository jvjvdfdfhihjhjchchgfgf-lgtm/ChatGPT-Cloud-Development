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

    def test_index_reports_two_pending_packets_without_acceptance(self):
        self.assertEqual(self.index["status"], "pending_human_review")
        self.assertEqual(self.index["human_accepted"], 0)
        self.assertFalse(self.index["promoted"])
        self.assertEqual({item["request_id"] for item in self.index["packets"]},
                         {"REVIEW-external_wave2", "REVIEW-cku_wave3"})
        for item in self.index["packets"]:
            self.assertEqual(item["status"], "pending_human_review")
            self.assertTrue((Path(self.tmp.name) / f"{item['request_id']}.md").exists())
            self.assertTrue((Path(self.tmp.name) / f"{item['request_id']}.json").exists())
        for packet in self.packets.values():
            self.assertEqual(packet["status"], "pending_human_review")
            self.assertEqual(packet["human_accepted"], 0)
            self.assertFalse(packet["promoted"])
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
        saved = {item["request_id"]: json.loads((OUTPUT_DIR / f"{item['request_id']}.json").read_text(encoding="utf-8"))
                 for item in saved_index["packets"]}
        self.assertEqual(set(saved), {"REVIEW-external_wave2", "REVIEW-cku_wave3"})
        for request_id, packet in saved.items():
            self.assertEqual(packet["sample_ids"], self.packets[request_id]["sample_ids"])
            self.assertEqual(packet["high_risk_ids"], self.packets[request_id]["high_risk_ids"])
            self.assertEqual(packet["union_review_ids"], self.packets[request_id]["union_review_ids"])
            self.assertEqual(packet["manifest_hash"], self.packets[request_id]["manifest_hash"])
        self.assertEqual(json.loads(PIPELINE_OUTPUT.read_text(encoding="utf-8"))["pending_candidates"], 600)

    def test_markdown_contains_ids_and_human_instructions(self):
        external_md = (Path(self.tmp.name) / "REVIEW-external_wave2.md").read_text(encoding="utf-8")
        cku_md = (Path(self.tmp.name) / "REVIEW-cku_wave3.md").read_text(encoding="utf-8")
        for mapping_id in ("CVE-440", "CVE-106"):
            self.assertIn(mapping_id, external_md)
        for mapping_id in ("CVA-384", "CVA-394", "CVA-434", "CVA-450", "CVA-442"):
            self.assertIn(mapping_id, cku_md)
        self.assertIn("pending_human_review", external_md)
        self.assertIn("pending_human_review", cku_md)
        self.assertIn("Criminal Law", cku_md)
        self.assertIn("全部 200 条仍为 pending_review", cku_md)


if __name__ == "__main__":
    unittest.main()
