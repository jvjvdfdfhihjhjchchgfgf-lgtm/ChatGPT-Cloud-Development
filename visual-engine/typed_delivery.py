"""Convert existing deterministic creative delivery into typed records.

This adapter preserves explicit unknowns and provenance. It does not claim that
its lexical candidates are semantically original, fact-verified, or aesthetic.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from asset_engine import catalog
from compiler import PROFILES
from creative_delivery import deliver as legacy_deliver
from dimension_engine import decompose_brief
from domain_schema import Concept, DirectorPlan, EvaluationCriterion, EvaluationResult


def _records_for(records, layer):
    if records is not None:
        return records
    if layer:
        from asset_catalog import engine_records
        return engine_records(layer)
    return catalog()


def _profile_data(profile):
    if profile not in PROFILES:
        raise ValueError("unsupported profile")
    aspect, composition, lighting = PROFILES[profile]
    return aspect, composition, lighting


def _evaluate_concept(concept, plan, prompt, source_links, dimension_config, created_at):
    ids_present = all(asset_id in {entry.get("asset_id") for entry in concept.provenance.get("assets", [])}
                      for asset_id in concept.asset_ids)
    results = {
        "subject_present": EvaluationCriterion(
            score=1.0 if plan.subject in prompt else 0.0,
            rationale="Checks whether the selected subject name appears in the prompt text.",
            issues=[] if plan.subject in prompt else ["subject_name_missing"],
            evidence=[plan.subject] if plan.subject in prompt else [],
            suggestions=[] if plan.subject in prompt else ["Include the selected subject label explicitly."],
            method="deterministic_rule", confidence=1.0,
        ),
        "traceable_asset_ids": EvaluationCriterion(
            score=1.0 if ids_present else 0.0,
            rationale="Checks that each selected asset ID is retained in concept provenance.",
            issues=[] if ids_present else ["asset_provenance_incomplete"],
            evidence=list(concept.asset_ids),
            suggestions=[] if ids_present else ["Restore missing asset provenance."],
            method="deterministic_rule", confidence=1.0,
        ),
        "source_link_coverage": EvaluationCriterion(
            score=1.0 if not concept.provenance.get("unlinked_assets") else 0.0,
            rationale="Checks whether current research links cover every selected asset.",
            issues=[] if not concept.provenance.get("unlinked_assets") else ["research_card_link_missing"],
            evidence=[link.get("id", link.get("name", "source-card")) for link in source_links],
            suggestions=[] if not concept.provenance.get("unlinked_assets") else ["Keep the item as a candidate and add source/research links where available."],
            method="deterministic_rule", confidence=1.0,
        ),
        "unknown_dimensions_preserved": EvaluationCriterion(
            score=1.0 if all(value.get("inferred_value") is None for value in dimension_config.values()) else 0.0,
            rationale="Checks that lexical brief decomposition does not fill unmatched dimension values.",
            issues=[] if all(value.get("inferred_value") is None for value in dimension_config.values()) else ["dimension_value_was_inferred"],
            evidence=[dimension_id for dimension_id, value in dimension_config.items() if value.get("status") == "matched"],
            suggestions=[] if all(value.get("inferred_value") is None for value in dimension_config.values()) else ["Preserve unmatched dimensions as unknown until explicitly resolved."],
            method="deterministic_rule", confidence=1.0,
        ),
        "prompt_present": EvaluationCriterion(
            score=1.0 if bool(prompt.strip()) else 0.0,
            rationale="Checks only that the generated text is non-empty.",
            issues=[] if prompt.strip() else ["empty_prompt"],
            evidence=[f"characters:{len(prompt)}"] if prompt.strip() else [],
            suggestions=[] if prompt.strip() else ["Provide a non-empty output prompt."],
            method="deterministic_rule", confidence=1.0,
        ),
    }
    overall = sum(item.score for item in results.values()) / len(results)
    return EvaluationResult(
        evaluation_id=f"EV-{concept.concept_id}",
        target_id=concept.concept_id,
        target_type="prompt_text_and_structure",
        criteria=results,
        overall_score=overall,
        method="deterministic_rule",
        confidence=1.0,
        created_at=created_at,
    )


def deliver(brief, created_at=None, records=None, layer=None):
    if not isinstance(brief, dict):
        raise ValueError("brief must be an object")
    target_market = brief.get("target_market", "未指定")
    legacy_brief = {key: value for key, value in brief.items() if key != "target_market"}
    if "target_market" in brief and (not isinstance(target_market, str) or not target_market.strip()):
        raise ValueError("target_market must be a non-empty string when supplied")

    raw = legacy_deliver(legacy_brief, records=records, layer=layer)
    assets = {item["asset_id"]: item for item in _records_for(records, layer)}
    dimension_result = decompose_brief(legacy_brief["goal"])
    created_at = created_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    outputs = []
    for template in raw["templates"]:
        role_ids = template["roles"]
        if "subject" not in role_ids or any(asset_id not in assets for asset_id in role_ids.values()):
            raise ValueError("delivery references unknown or missing subject assets")
        selected = [assets[asset_id] for asset_id in role_ids.values()]
        domains = sorted({asset["domain"] for asset in selected})
        asset_ids = list(role_ids.values())
        identity = {"brief": legacy_brief, "target_market": target_market, "roles": role_ids}
        digest = hashlib.sha256(json.dumps(identity, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()[:16]
        concept_id = f"CON-{digest}"
        source_links = template["research_links"]
        dimension_configuration = dimension_result["dimensions"]
        provenance_assets = []
        for asset in selected:
            entry = {
                "asset_id": asset["asset_id"],
                "domain": asset["domain"],
                "source_type": asset["source_type"],
                "research_status": asset.get("research_status", "not_independently_verified"),
            }
            for key in ("asset_layer", "evidence_level"):
                if key in asset:
                    entry[key] = asset[key]
            if isinstance(asset.get("review"), dict) and asset["review"]:
                entry["mapping_review_status"] = asset["review"].get("mapping_review_status")
                entry["enrichment_review_status"] = asset["review"].get("enrichment_review_status")
            provenance_assets.append(entry)
        provenance = {
            "assets": provenance_assets,
            "research_links": source_links,
            "unlinked_assets": template["unlinked_assets"],
            "generation_method": "deterministic_keyword_candidate_and_role_compilation",
        }
        concept = Concept(
            concept_id=concept_id,
            title=" × ".join(asset["name"] for asset in selected),
            core_idea=legacy_brief["goal"],
            narrative="用户给定目标的确定性跨域视觉草案；未补写目标中没有的信息。",
            asset_ids=asset_ids,
            dimension_configuration=dimension_configuration,
            cross_domain_logic=("跨领域角色分配：" + " / ".join(domains)
                                + "；使用资产中的可见特征做设计转译，不声称领域事实等价。"),
            visual_signature="；".join(feature for asset in selected for feature in asset["visual_features"][:2]),
            originality_notes="模板候选；未证明全球唯一性、版权清洁或专家原创性。",
            target_market=target_market,
            output_prompt=template["prompt"],
            evaluation={"source_link_coverage": template["checks"]["source_links_complete"]},
            provenance=provenance,
        )
        aspect, composition, lighting = _profile_data(legacy_brief["profile"])
        roles = template["roles"]
        material_asset = assets.get(roles.get("material"), assets.get(roles.get("structure")))
        evidence = dimension_configuration
        plan = DirectorPlan(
            subject=assets[roles["subject"]]["name"],
            composition=composition,
            camera="未指定：当前 profile 只提供构图说明，不包含镜头焦段。",
            perspective="未指定：需要用户选择视点。",
            lighting=lighting,
            material=("；".join(material_asset["visual_features"][:3]) if material_asset else "未指定：当前角色组合未提供材料资产。"),
            color=("；".join(evidence["color"]["evidence_terms"]) if evidence["color"]["evidence_terms"] else "未指定：brief 没有命中色彩线索。"),
            atmosphere=("；".join(evidence["atmosphere"]["evidence_terms"]) if evidence["atmosphere"]["evidence_terms"] else "未指定：brief 没有命中气氛线索。"),
            scale=("；".join(evidence["scale"]["evidence_terms"]) if evidence["scale"]["evidence_terms"] else "未指定：brief 没有命中尺度线索。"),
            motion=("；".join(evidence["motion"]["evidence_terms"]) if evidence["motion"]["evidence_terms"] else "未指定：brief 没有命中运动线索。"),
            visual_hierarchy="主体优先；其余层级由模板提示词描述。",
            style_constraints=["保留来源资产的可见特征边界", "跨域转译只描述视觉，不宣称事实等价"],
            output_format=aspect,
            negative_constraints=["避免无意义文字", "避免水印", "避免无关联元素堆叠"],
            generation_model_adaptation={"mode": "generic_natural_language", "model_specific_parameters": "未指定"},
        )
        evaluation = _evaluate_concept(concept, plan, template["prompt"], source_links, dimension_configuration, created_at)
        outputs.append({
            "concept": concept.to_dict(),
            "director_plan": plan.to_dict(),
            "evaluation_result": evaluation.to_dict(),
        })
    result = {
        "brief": legacy_brief,
        "target_market": target_market,
        "items": outputs,
        "notice": "Typed deterministic adapter. Scores are structural rule checks only; no aesthetic, factuality, originality or image-quality evaluation was performed.",
    }
    if layer:
        result["asset_layer"] = layer
    return result


def main():
    from asset_catalog import LAYERS
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("--created-at", help="ISO-8601 timestamp for reproducible evaluation records")
    parser.add_argument("--layer", choices=LAYERS, help="asset layer to draw from (default: legacy catalog)")
    args = parser.parse_args()
    try:
        result = deliver(json.loads(args.brief.read_text(encoding="utf-8")),
                         created_at=args.created_at, layer=args.layer)
    except (OSError, json.JSONDecodeError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
