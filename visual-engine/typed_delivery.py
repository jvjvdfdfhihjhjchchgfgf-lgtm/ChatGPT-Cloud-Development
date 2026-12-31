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


def _criterion(score, rationale, issues, evidence, suggestions):
    return EvaluationCriterion(score=score, rationale=rationale, issues=issues, evidence=evidence,
                              suggestions=suggestions, method="deterministic_rule", confidence=1.0)


def _evaluate_concept(concept, plan, prompt, source_links, dimension_config, created_at, brief_goal="", roles=None):
    ids_present = all(asset_id in {entry.get("asset_id") for entry in concept.provenance.get("assets", [])}
                      for asset_id in concept.asset_ids)
    ids = concept.asset_ids
    domains = {entry.get("domain") for entry in concept.provenance.get("assets", [])}
    provenance_assets = concept.provenance.get("assets", [])
    source_refs = [ref for entry in provenance_assets for ref in entry.get("source_refs", [])]
    dimension_values_all_none = all(value.get("inferred_value") is None for value in dimension_config.values())
    results = {
        "subject_present": _criterion(
            1.0 if plan.subject in prompt else 0.0,
            "Checks whether the selected subject name appears in the prompt text.",
            [] if plan.subject in prompt else ["subject_name_missing"],
            [plan.subject] if plan.subject in prompt else [],
            [] if plan.subject in prompt else ["Include the selected subject label explicitly."]),
        "traceable_asset_ids": _criterion(
            1.0 if ids_present else 0.0,
            "Checks that each selected asset ID is retained in concept provenance.",
            [] if ids_present else ["asset_provenance_incomplete"],
            list(ids), [] if ids_present else ["Restore missing asset provenance."]),
        "source_link_coverage": _criterion(
            1.0 if not concept.provenance.get("unlinked_assets") else 0.0,
            "Checks whether current research links cover every selected asset.",
            [] if not concept.provenance.get("unlinked_assets") else ["research_card_link_missing"],
            [link.get("id", link.get("name", "source-card")) for link in source_links],
            [] if not concept.provenance.get("unlinked_assets") else ["Keep the item as a candidate and add source/research links where available."]),
        "unknown_dimensions_preserved": _criterion(
            1.0 if dimension_values_all_none else 0.0,
            "Checks that lexical brief decomposition does not fill unmatched dimension values.",
            [] if dimension_values_all_none else ["dimension_value_was_inferred"],
            [dimension_id for dimension_id, value in dimension_config.items() if value.get("status") == "matched"],
            [] if dimension_values_all_none else ["Preserve unmatched dimensions as unknown until explicitly resolved."]),
        "prompt_present": _criterion(
            1.0 if bool(prompt.strip()) else 0.0,
            "Checks only that the generated text is non-empty.",
            [] if prompt.strip() else ["empty_prompt"],
            [f"characters:{len(prompt)}"] if prompt.strip() else [],
            [] if prompt.strip() else ["Provide a non-empty output prompt."]),
        "cross_domain_composition": _criterion(
            1.0 if len(domains) >= 2 else 0.0,
            "Checks that the concept combines assets from at least two distinct domains.",
            [] if len(domains) >= 2 else ["single_domain_concept"],
            sorted(domains),
            [] if len(domains) >= 2 else ["Select a secondary asset from a different domain."]),
        "negative_constraints_present": _criterion(
            1.0 if plan.negative_constraints else 0.0,
            "Checks that the director plan declares explicit negative constraints.",
            [] if plan.negative_constraints else ["missing_negative_constraints"],
            list(plan.negative_constraints),
            [] if plan.negative_constraints else ["Declare what must be avoided in the output."]),
        "visual_signature_present": _criterion(
            1.0 if bool(concept.visual_signature.strip()) else 0.0,
            "Checks that the concept records an explicit visual signature.",
            [] if concept.visual_signature.strip() else ["missing_visual_signature"],
            [concept.visual_signature[:60]],
            [] if concept.visual_signature.strip() else ["Record the combined visual signature of the selected assets."]),
        "originality_notes_present": _criterion(
            1.0 if bool(concept.originality_notes.strip()) else 0.0,
            "Checks that originality limits are stated instead of silently claiming originality.",
            [] if concept.originality_notes.strip() else ["missing_originality_notes"],
            [concept.originality_notes[:60]],
            [] if concept.originality_notes.strip() else ["State originality limits explicitly."]),
        "dimension_configuration_complete": _criterion(
            1.0 if len(dimension_config) == 36 else 0.0,
            "Checks that all 36 dimensions are present with explicit status.",
            [] if len(dimension_config) == 36 else ["dimension_configuration_incomplete"],
            [f"dimensions:{len(dimension_config)}"],
            [] if len(dimension_config) == 36 else ["Ensure the 36-dimension configuration is complete."]),
        "provenance_covers_all_assets": _criterion(
            1.0 if ids_present else 0.0,
            "Checks that provenance covers every asset referenced by the concept.",
            [] if ids_present else ["provenance_missing_assets"],
            list(ids),
            [] if ids_present else ["Add provenance entries for all selected assets."]),
        "source_refs_resolvable": _criterion(
            1.0 if not source_refs or all(isinstance(ref, str) and ref for ref in source_refs) else 0.0,
            "Checks that declared source references are non-empty string IDs (registry resolution is reported by research_audit).",
            [] if not source_refs or all(isinstance(ref, str) and ref for ref in source_refs) else ["invalid_source_ref"],
            sorted(set(source_refs)),
            [] if not source_refs or all(isinstance(ref, str) and ref for ref in source_refs) else ["Fix malformed source references."]),
        "aspect_ratio_present": _criterion(
            1.0 if plan.output_format and plan.output_format != "未指定" else 0.0,
            "Checks that the director plan declares an output format/aspect ratio.",
            [] if plan.output_format and plan.output_format != "未指定" else ["missing_aspect_ratio"],
            [plan.output_format],
            [] if plan.output_format and plan.output_format != "未指定" else ["Declare the output aspect ratio."]),
        "style_constraints_present": _criterion(
            1.0 if plan.style_constraints else 0.0,
            "Checks that the director plan declares style constraints.",
            [] if plan.style_constraints else ["missing_style_constraints"],
            list(plan.style_constraints),
            [] if plan.style_constraints else ["Declare style constraints."]),
        "visual_hierarchy_present": _criterion(
            1.0 if bool(plan.visual_hierarchy.strip()) else 0.0,
            "Checks that the director plan declares a visual hierarchy.",
            [] if plan.visual_hierarchy.strip() else ["missing_visual_hierarchy"],
            [plan.visual_hierarchy[:60]],
            [] if plan.visual_hierarchy.strip() else ["Declare the visual hierarchy."]),
        "prompt_length_sufficient": _criterion(
            1.0 if len(prompt) >= 80 else 0.0,
            "Checks that the output prompt carries enough structural detail.",
            [] if len(prompt) >= 80 else ["prompt_too_short"],
            [f"characters:{len(prompt)}"],
            [] if len(prompt) >= 80 else ["Expand the prompt with explicit constraints."]),
        "brief_goal_present": _criterion(
            1.0 if bool(brief_goal.strip()) else 0.0,
            "Checks that the user goal is carried into the concept core idea.",
            [] if brief_goal.strip() else ["missing_brief_goal"],
            [brief_goal[:60]],
            [] if brief_goal.strip() else ["Carry the user goal into the concept."]),
        "roles_complete": _criterion(
            1.0 if len(roles) >= 2 and "subject" in roles else 0.0,
            "Checks that a subject role and at least one supporting role were assigned.",
            [] if len(roles) >= 2 and "subject" in roles else ["incomplete_roles"],
            sorted(roles),
            [] if len(roles) >= 2 and "subject" in roles else ["Ensure a supporting role is assigned."]),
        "target_market_recorded": _criterion(
            1.0 if bool(concept.target_market.strip()) else 0.0,
            "Checks that the target market is recorded.",
            [] if concept.target_market.strip() else ["missing_target_market"],
            [concept.target_market[:60]],
            [] if concept.target_market.strip() else ["Record the target market."]),
        "cross_domain_logic_explained": _criterion(
            1.0 if bool(concept.cross_domain_logic.strip()) else 0.0,
            "Checks that the cross-domain logic is explained in the concept.",
            [] if concept.cross_domain_logic.strip() else ["missing_cross_domain_logic"],
            [concept.cross_domain_logic[:60]],
            [] if concept.cross_domain_logic.strip() else ["Explain how the domains combine."]),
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
        material_text = "；".join(material_asset["visual_features"][:3]) if material_asset else "未指定：当前角色组合未提供材料资产。"
        plan = DirectorPlan(
            subject=assets[roles["subject"]]["name"],
            composition=composition,
            camera="未指定：当前 profile 只提供构图说明，不包含镜头焦段。",
            perspective="未指定：需要用户选择视点。",
            lighting=lighting,
            material=material_text,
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
        plan_short = DirectorPlan(
            subject=plan.subject,
            composition=composition.split("；")[0],
            camera=plan.camera,
            perspective=plan.perspective,
            lighting=lighting.split("；")[0],
            material=material_text.split("；")[0],
            color=("；".join(evidence["color"]["evidence_terms"][:1]) if evidence["color"]["evidence_terms"] else plan.color),
            atmosphere=plan.atmosphere,
            scale=plan.scale,
            motion=plan.motion,
            visual_hierarchy="主体优先。",
            style_constraints=plan.style_constraints[:1],
            output_format=aspect,
            negative_constraints=plan.negative_constraints[:1],
            generation_model_adaptation=plan.generation_model_adaptation,
        )
        variable_table = {
            "aspect_ratio": aspect,
            "camera": "未指定：需用户选择焦段/机位",
            "lighting_intensity": "未指定",
            "color_temperature": "未指定",
            "motion_intensity": "未指定",
            "composition_density": "未指定",
            "subject_scale": "未指定",
            "narrative_depth": "未指定",
            "negative_constraints": list(plan.negative_constraints),
        }
        evaluation = _evaluate_concept(concept, plan, template["prompt"], source_links, dimension_configuration,
                                      created_at, brief_goal=legacy_brief["goal"], roles=roles)
        outputs.append({
            "concept": concept.to_dict(),
            "director_plan": plan.to_dict(),
            "director_plan_short": plan_short.to_dict(),
            "director_plan_high": plan.to_dict(),
            "variable_table": variable_table,
            "evaluation_result": evaluation.to_dict(),
        })
    result = {
        "brief": legacy_brief,
        "target_market": target_market,
        "items": outputs,
        "notice": "Typed deterministic adapter. Scores are structural rule checks only; no aesthetic, factuality, originality or image-quality evaluation was performed.",
        "image_evaluation_refused": True,
        "image_evaluation_reason": "No real image or visual model is available; image-quality evaluation is refused, not imputed.",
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
