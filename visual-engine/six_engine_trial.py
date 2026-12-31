"""Run a deterministic six-engine trial on the complete Asset v1 layer.

The trial exercises Research -> Asset -> Dimension -> Concept -> Director ->
Evaluation on the 1,000 upgraded complete visual assets. It checks structural
traceability and explicit-unknown preservation only. It is not a human review,
factual verification, aesthetic judgement or image-quality evaluation.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from asset_catalog import engine_records, stats as catalog_stats
from asset_engine import search as asset_search
from complete_assets import audit as complete_audit
from dimension_engine import decompose_brief, dimensions as dimension_evidence
from domain_schema import Concept, DirectorPlan, EvaluationResult
from research_audit import audit as research_audit
from typed_delivery import deliver as typed_deliver

ROOT = Path(__file__).resolve().parent
DEFAULT_OUTPUT = ROOT / "data" / "complete-assets" / "six_engine_trial.json"
TRIAL_SUBJECT = "VA-CVA-001"
TRIAL_PROFILE = "concept"
TRIAL_KEYWORDS = ["星云"]
TRIAL_GOAL = "以生物矿化结构为主体、星云光色为对照的高端科普展览主视觉"
TRIAL_BRIEF = "暗场透射光，冷色玻璃质感，微观结构居中，浅景深"


def run_trial(created_at: str | None = None) -> dict:
    created_at = created_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    research = research_audit(ROOT)
    complete = research.get("complete_visual_assets") or complete_audit(ROOT)
    layers = catalog_stats()
    records = engine_records("complete_asset")
    asset_hits = asset_search("Biomineralization", layer="complete_asset")
    selected = next((item for item in records if item["asset_id"] == TRIAL_SUBJECT), None)
    if selected is None:
        raise ValueError(f"trial subject {TRIAL_SUBJECT} missing from complete asset layer")

    decomposition = decompose_brief(TRIAL_BRIEF)
    unknowns_preserved = all(
        value.get("inferred_value") is None for value in decomposition["dimensions"].values()
    )
    subject_dimensions = {
        key: value for key, value in dimension_evidence(selected).items() if value
    }

    brief = {
        "subject": TRIAL_SUBJECT,
        "profile": TRIAL_PROFILE,
        "keywords": TRIAL_KEYWORDS,
        "count": 3,
        "goal": TRIAL_GOAL,
    }
    delivery = typed_deliver(brief, created_at=created_at, layer="complete_asset")
    items = delivery["items"]
    if not items:
        raise ValueError("six-engine trial produced no concepts")
    valid_models = True
    evaluation_scores = []
    cross_domain_all = True
    provenance_complete_all = True
    for item in items:
        try:
            concept = Concept.from_dict(item["concept"])
            plan = DirectorPlan.from_dict(item["director_plan"])
            evaluation = EvaluationResult.from_dict(item["evaluation_result"])
        except Exception:
            valid_models = False
            continue
        evaluation_scores.append(evaluation.overall_score)
        cross_domain_all = cross_domain_all and bool(
            concept.provenance.get("assets")
            and len({asset["domain"] for asset in concept.provenance["assets"]}) >= 2
        )
        provenance_complete_all = provenance_complete_all and not concept.provenance.get("unlinked_assets")
        if plan.subject != selected["name"]:
            valid_models = False

    checks = {
        "complete_asset_layer_1063": complete.get("complete_visual_assets") == 1063,
        "all_complete_assets_schema_valid": complete.get("schema_valid_count") == 1063,
        "all_20_visual_domains_covered": not complete.get("domains_missing"),
        "all_source_refs_resolved": not complete.get("unresolved_source_refs"),
        "research_mechanism_not_invented": research["complete_visual_assets"]["research_fields"]["with_mechanism"] == 0,
        "mapping_human_acceptance_preserved": complete.get("review", {}).get("mapping_human_accepted") == 1000,
        "enrichment_not_claimed_human_reviewed": complete.get("review", {}).get("enrichment_human_reviewed") == 0,
        "complete_asset_search_hits_trial_subject": any(
            hit["asset_id"] == TRIAL_SUBJECT for hit in asset_hits
        ),
        "dimension_unknowns_preserved": unknowns_preserved,
        "typed_models_valid": valid_models,
        "multi_domain_concepts": cross_domain_all,
        "research_links_complete": provenance_complete_all,
        "status_stays_partial": (
            complete.get("release_status") == "PARTIAL" and layers.get("release_status") == "PARTIAL"
        ),
    }
    return {
        "schema_version": 1,
        "dataset": "six-engine-trial-complete-assets-v1",
        "created_at": created_at,
        "release_status": "PARTIAL",
        "target": {
            "complete_visual_assets": complete.get("complete_visual_assets", 0),
            "target_10000": complete.get("target_10000", 10000),
            "remaining_to_10000": complete.get("remaining_to_10000", 10000),
        },
        "layers": layers["by_layer"],
        "engines": {
            "research": {
                "registered_sources": research["source_registry"]["registered_sources"],
                "research_source_references": research["source_registry"]["research_source_reference_count"],
                "unresolved_research_source_ids": research["source_registry"]["unresolved_research_source_ids"],
                "by_source_ref": complete.get("by_source_ref", {}),
                "fact_status_counts": complete.get("research_fields", {}).get("fact_status_counts", {}),
                "with_mechanism": complete.get("research_fields", {}).get("with_mechanism", 0),
                "mapping_human_accepted": complete.get("review", {}).get("mapping_human_accepted", 0),
                "enrichment_human_reviewed": complete.get("review", {}).get("enrichment_human_reviewed", 0),
            },
            "asset": {
                "complete_visual_assets": complete.get("complete_visual_assets", 0),
                "schema_valid_count": complete.get("schema_valid_count", 0),
                "domains_covered": len(complete.get("domains_covered", [])),
                "domains_missing": complete.get("domains_missing", []),
                "by_domain": complete.get("by_domain", {}),
                "by_domain_rule_kind": complete.get("by_domain_rule_kind", {}),
                "by_evidence_level": complete.get("by_evidence_level", {}),
                "by_quality_status": complete.get("by_quality_status", {}),
                "search_hits_for_trial_subject": len(asset_hits),
            },
            "dimension": {
                "brief": TRIAL_BRIEF,
                "matched_dimension_ids": decomposition["matched_dimension_ids"],
                "unknown_dimension_count": len(decomposition["unknown_dimension_ids"]),
                "unknowns_preserved": unknowns_preserved,
                "subject_asset_id": TRIAL_SUBJECT,
                "subject_feature_hits": subject_dimensions,
            },
            "concept": {
                "brief": brief,
                "asset_layer": delivery.get("asset_layer"),
                "concept_count": len(items),
                "concept_ids": [item["concept"]["concept_id"] for item in items],
                "asset_ids": [item["concept"]["asset_ids"] for item in items],
            },
            "director": {
                "plan_count": len(items),
                "subjects": [item["director_plan"]["subject"] for item in items],
                "output_formats": [item["director_plan"]["output_format"] for item in items],
                "camera": [item["director_plan"]["camera"] for item in items],
            },
            "evaluation": {
                "evaluation_count": len(items),
                "evaluation_ids": [item["evaluation_result"]["evaluation_id"] for item in items],
                "overall_scores": evaluation_scores,
                "method": "deterministic_rule",
                "notice": "Scores check prompt text and structural traceability only; not aesthetic, factual, originality or image-quality evaluation.",
            },
        },
        "checks": checks,
        "all_checks_passed": all(checks.values()),
        "notice": (
            "Deterministic six-engine trial on the complete Asset v1 layer. PASS means the structural trial "
            "checks hold; it does not mean human acceptance of enrichment fields, factual verification, "
            "aesthetic quality or completion of the 10,000-asset target."
        ),
        "limitations": [
            "Complete assets are 1,000 schema-valid upgrades of human-accepted visual mappings (400 full-review baseline + 400 external_wave2 + 200 cku_wave3 sampled risk-based acceptance); enrichment fields are rule-derived and not independently human-reviewed.",
            "Mechanism fields remain empty because selected public metadata does not document them.",
            "Visual-domain assignment for CKU rows is a deterministic retrieval rule, not expert taxonomy review; cku_wave3 rule-approximate domains and 19 placeholder source facts were explicitly accepted as risks.",
            "The 10,000 complete visual-asset target remains unmet (9,000 short); release status stays PARTIAL.",
        ],
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--stdout-only", action="store_true")
    args = parser.parse_args(argv)
    try:
        report = run_trial()
        if not args.stdout_only:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if report["all_checks_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
