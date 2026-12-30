import unittest

from domain_schema import (
    Asset, Concept, Dimension, DirectorPlan, EvaluationCriterion,
    EvaluationResult, ModelError, Source, Task,
)


NOW = "2026-12-30T12:00:00Z"


def asset_payload():
    return {
        "asset_id": "ASSET-001", "canonical_name": "薄膜干涉", "language": "zh",
        "domain": "物理", "asset_type": "optical_phenomenon",
        "definition": "薄膜上下表面的反射光发生相干叠加。",
        "visual_description": "薄层表面呈现随观察角度变化的彩色条带。",
        "visual_features": ["角度相关色带", "局部反射高光"],
        "dimension_tags": ["surface", "light", "color"],
        "usage_scenarios": ["材料视觉研究"],
        "combination_rules": ["保留角度变化线索"],
        "incompatibilities": [], "related_assets": [], "source_refs": ["SRC-001"],
        "evidence_level": "source_documented", "confidence": 0.75,
        "quality_status": "researched", "created_at": NOW, "updated_at": NOW,
        "aliases": ["薄膜干涉色"], "physical_properties": {"mechanism": "interference"},
        "aesthetic_properties": {"surface": "iridescent"}, "schema_version": 1,
    }


class DomainSchemaTests(unittest.TestCase):
    def test_asset_round_trip(self):
        model = Asset.from_dict(asset_payload())
        payload = model.to_dict()
        self.assertEqual(payload["asset_id"], asset_payload()["asset_id"])
        self.assertEqual(Asset.from_dict(payload).to_dict(), payload)

    def test_asset_requires_explicit_evidence_and_quality_fields(self):
        value = asset_payload()
        del value["source_refs"]
        with self.assertRaisesRegex(ModelError, "missing fields: source_refs"):
            Asset.from_dict(value)

    def test_asset_rejects_unknown_key_and_bad_confidence(self):
        value = asset_payload()
        value["invented_field"] = True
        with self.assertRaisesRegex(ModelError, "unknown fields"):
            Asset.from_dict(value)
        value = asset_payload()
        value["confidence"] = True
        with self.assertRaisesRegex(ModelError, "finite number"):
            Asset.from_dict(value)

    def test_timezone_is_required(self):
        value = asset_payload()
        value["created_at"] = "2026-12-30T12:00:00"
        with self.assertRaisesRegex(ModelError, "timezone"):
            Asset.from_dict(value)

    def test_schema_version_and_nested_json_are_strict(self):
        value = asset_payload()
        value["schema_version"] = 2
        with self.assertRaisesRegex(ModelError, "schema version 1"):
            Asset.from_dict(value)
        value = asset_payload()
        value["physical_properties"] = {"invalid": object()}
        with self.assertRaisesRegex(ModelError, "JSON-compatible"):
            Asset.from_dict(value)

    def test_source_status_and_claims(self):
        source = Source.from_dict({
            "source_id": "SRC-001", "title": "Optics handbook", "source_type": "institutional",
            "source_url_or_identifier": "https://example.org/optics", "accessed_at": NOW,
            "verification_status": "not_checked", "relevant_claims": ["interference"],
        })
        self.assertEqual(source.to_dict()["verification_status"], "not_checked")
        with self.assertRaisesRegex(ModelError, "unsupported status"):
            Source.from_dict({**source.to_dict(), "verification_status": "verified_by_magic"})

    def test_dimension_weight_and_rules(self):
        dim = Dimension.from_dict({
            "dimension_id": "surface", "name": "表面", "definition": "可见界面特征",
            "option_values": ["smooth", "textured"], "related_assets": ["ASSET-001"],
            "compatibility_rules": [], "conflict_rules": ["avoid contradictory roughness"],
            "weight": 0.5, "combination_limits": {"max": 2}, "typical_applications": ["KV"],
            "lexical_cues": ["表面", "纹理"],
        })
        self.assertEqual(dim.name, "表面")
        self.assertEqual(dim.lexical_cues, ["表面", "纹理"])

    def test_concept_and_director_models(self):
        concept = Concept.from_dict({
            "concept_id": "CON-001", "title": "薄层光谱回廊", "core_idea": "把薄膜干涉转译为空间色带。",
            "narrative": "观察者移动时色带发生变化。", "asset_ids": ["ASSET-001"],
            "dimension_configuration": {"surface": "thin-film", "light": "grazing"},
            "cross_domain_logic": "optics-to-space", "visual_signature": "随视角迁移的窄彩带",
            "originality_notes": "原创设计推演，不是实验记录。", "target_market": "展览视觉",
            "output_prompt": "构建一段薄层光谱回廊。", "provenance": {"assets": ["ASSET-001"]},
        })
        self.assertEqual(concept.asset_ids, ["ASSET-001"])
        plan = DirectorPlan.from_dict({
            "subject": "薄层光谱回廊", "composition": "中央纵深", "camera": "广角",
            "perspective": "单点透视", "lighting": "侧向掠射光", "material": "薄膜与玻璃",
            "color": "低饱和光谱色", "atmosphere": "安静", "scale": "建筑尺度",
            "motion": "观察视角变化", "visual_hierarchy": "回廊轮廓优先",
            "style_constraints": ["留白"], "output_format": "16:9",
            "negative_constraints": ["无文字"],
        })
        self.assertEqual(plan.output_format, "16:9")

    def test_evaluation_nested_criterion_round_trip(self):
        result = EvaluationResult.from_dict({
            "evaluation_id": "EV-1", "target_id": "CON-001", "target_type": "prompt",
            "criteria": {"clarity": {
                "score": 0.8, "rationale": "主体和机制明确。", "issues": [],
                "evidence": ["output_prompt includes subject"], "suggestions": ["state output ratio"],
                "method": "deterministic_rule", "confidence": 0.9,
            }},
            "overall_score": 0.8, "method": "deterministic_rule", "confidence": 0.8,
            "created_at": NOW,
        })
        payload = result.to_dict()
        self.assertEqual(payload["criteria"]["clarity"]["method"], "deterministic_rule")
        self.assertEqual(EvaluationResult.from_dict(payload).overall_score, 0.8)

    def test_task_progress_retry_and_status(self):
        task = Task.from_dict({
            "task_id": "JOB-1", "task_type": "asset_import", "status": "pending",
            "payload": {"file": "assets.json"}, "progress": 0,
            "checkpoint": {"next_index": 0}, "errors": [],
        })
        self.assertEqual(task.status, "pending")
        with self.assertRaisesRegex(ModelError, "retry_count"):
            Task.from_dict({**task.to_dict(), "retry_count": -1})
        with self.assertRaisesRegex(ModelError, "unsupported status"):
            Task.from_dict({**task.to_dict(), "status": "done-ish"})

    def test_legacy_assets_are_not_implicitly_promoted(self):
        legacy = {"asset_id": "D01_1", "name": "引力透镜", "domain": "天体物理",
                  "category": "研究种子", "visual_features": ["弧形光带"], "source_type": "research_seed"}
        with self.assertRaisesRegex(ModelError, "missing fields"):
            Asset.from_dict(legacy)

    def test_model_error_is_value_error(self):
        with self.assertRaises(ValueError):
            Asset.from_dict([])


if __name__ == "__main__":
    unittest.main()
