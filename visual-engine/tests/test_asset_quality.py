import unittest

from asset_quality import assess_asset, audit_assets


NOW = "2026-12-30T12:00:00Z"


def asset(**changes):
    value = {
        "asset_id": "A1", "canonical_name": "薄膜干涉", "language": "zh", "domain": "物理",
        "asset_type": "optical_phenomenon", "definition": "反射光发生相干叠加。",
        "visual_description": "表面出现随视角变化的彩色条带。",
        "visual_features": ["角度相关色带"], "dimension_tags": ["surface", "light"],
        "usage_scenarios": ["视觉研究"], "combination_rules": [], "incompatibilities": [],
        "related_assets": [], "source_refs": ["SRC-1"], "evidence_level": "source_documented",
        "confidence": 0.6, "quality_status": "researched", "created_at": NOW,
        "updated_at": NOW, "schema_version": 1,
    }
    value.update(changes)
    return value


def source(status="accessible", source_id="SRC-1"):
    return {
        "source_id": source_id, "title": "Test source", "source_type": "fixture",
        "source_url_or_identifier": "https://fixture.example/source", "accessed_at": NOW,
        "verification_status": status, "relevant_claims": ["claim"], "schema_version": 1,
    }


class AssetQualityTests(unittest.TestCase):
    def test_schema_invalid_legacy_asset_is_not_promoted(self):
        legacy = {"asset_id": "D1", "name": "引力透镜", "domain": "物理", "visual_features": ["弧形光带"]}
        result = assess_asset(legacy)
        self.assertFalse(result["schema_valid"])
        self.assertFalse(result["ready_for_curator_review"])
        self.assertFalse(result["promotion_performed"])

    def test_source_documented_asset_with_accessible_source_is_ready_for_review(self):
        result = assess_asset(asset(), [source("accessible")])
        self.assertTrue(result["checks"]["evidence_consistent"])
        self.assertTrue(result["ready_for_curator_review"])
        self.assertFalse(result["promotion_performed"])

    def test_not_checked_source_cannot_support_documented_evidence(self):
        result = assess_asset(asset(), [source("not_checked")])
        self.assertFalse(result["ready_for_curator_review"])
        self.assertIn("source_status_below_claimed_evidence_level", result["finding_codes"])

    def test_source_reference_without_claim_link_is_not_enough(self):
        result = assess_asset(asset(), [source("accessible") | {"relevant_claims": []}])
        self.assertFalse(result["checks"]["evidence_consistent"])
        self.assertIn("source_claims_missing", result["finding_codes"])

    def test_reviewed_and_verified_require_matching_source_states(self):
        reviewed = assess_asset(asset(evidence_level="reviewed"), [source("accessible")])
        self.assertFalse(reviewed["checks"]["evidence_consistent"])
        verified = assess_asset(asset(evidence_level="verified", quality_status="verified"), [source("verified")])
        self.assertTrue(verified["checks"]["evidence_consistent"])
        self.assertFalse(verified["ready_for_curator_review"])
        self.assertIn("approval_status_is_caller_declared_without_review_attestation", verified["finding_codes"])
        self.assertFalse(verified["promotion_performed"])

    def test_original_design_is_explicit_and_needs_no_source(self):
        result = assess_asset(asset(source_refs=[], evidence_level="original_design"))
        self.assertTrue(result["checks"]["evidence_consistent"])
        self.assertTrue(result["ready_for_curator_review"])

    def test_dangling_optional_reference_blocks_even_original_design(self):
        result = assess_asset(asset(source_refs=["MISSING"], evidence_level="original_design"))
        self.assertFalse(result["checks"]["references_resolve"])
        self.assertFalse(result["ready_for_curator_review"])

    def test_rejected_asset_is_blocked(self):
        result = assess_asset(asset(quality_status="rejected"), [source()])
        self.assertFalse(result["checks"]["status_allowed"])
        self.assertFalse(result["ready_for_curator_review"])

    def test_duplicate_source_ids_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "duplicate source_id"):
            assess_asset(asset(), [source(), source()])

    def test_batch_summary_keeps_no_promotion_invariant(self):
        report = audit_assets([asset(), {"asset_id": "LEGACY", "name": "old"}], [source()])
        self.assertEqual(report["asset_records"], 2)
        self.assertEqual(report["schema_valid_records"], 1)
        self.assertEqual(report["promotion_count"], 0)
        self.assertFalse(report["records"][0]["promotion_performed"])


if __name__ == "__main__":
    unittest.main()
