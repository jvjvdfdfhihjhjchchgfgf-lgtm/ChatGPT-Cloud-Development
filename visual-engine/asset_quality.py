"""Deterministic evidence-consistency gate for formal assets.

This is not a factuality, expert-review, originality or image-aesthetic evaluator.
It never changes an asset or promotes caller-declared status values.
"""
from collections import Counter
import json
from pathlib import Path

from domain_schema import Asset, ModelError, Source
from source_registry import load_sources

ROOT = Path(__file__).resolve().parent
SOURCE_BACKED = {"source_documented", "reviewed", "verified"}
BLOCKED_STATUSES = {"rejected", "deprecated"}
CLAIMED_APPROVAL_STATUSES = {"verified", "approved"}


def assess_asset(record, sources=()):
    """Assess schema and evidence consistency; return findings without mutation."""
    try:
        asset = record if isinstance(record, Asset) else Asset.from_dict(record)
    except (ModelError, TypeError) as exc:
        return {
            "asset_id": record.get("asset_id") if isinstance(record, dict) else getattr(record, "asset_id", None),
            "schema_valid": False,
            "checks": {"references_resolve": False, "evidence_consistent": False,
                          "status_allowed": False, "review_attestation_present": False},
            "finding_codes": ["formal_schema_invalid"],
            "schema_error": str(exc),
            "ready_for_curator_review": False,
            "promotion_performed": False,
            "notice": "Invalid input remains unchanged; no facts or fields were synthesized.",
        }

    index = {}
    for value in sources:
        source = value if isinstance(value, Source) else Source.from_dict(value)
        if source.source_id in index:
            raise ValueError(f"duplicate source_id: {source.source_id}")
        index[source.source_id] = source

    findings = []
    unresolved = sorted(set(asset.source_refs) - set(index))
    refs_resolve = not unresolved
    if unresolved:
        findings.append("source_reference_unresolved")

    linked = [index[ref] for ref in asset.source_refs if ref in index]
    evidence_consistent = False
    if asset.evidence_level in SOURCE_BACKED:
        if not asset.source_refs:
            findings.append("source_evidence_without_source_refs")
        elif not refs_resolve:
            findings.append("source_evidence_incomplete")
        else:
            states = [source.verification_status for source in linked]
            claims_complete = bool(linked) and all(source.relevant_claims for source in linked)
            if not claims_complete:
                findings.append("source_claims_missing")
            if asset.evidence_level == "source_documented":
                status_ok = all(state in {"accessible", "reviewed", "verified"} for state in states)
            elif asset.evidence_level == "reviewed":
                status_ok = all(state in {"reviewed", "verified"} for state in states)
            else:
                status_ok = all(state == "verified" for state in states)
            evidence_consistent = status_ok and claims_complete
            if not status_ok:
                findings.append("source_status_below_claimed_evidence_level")
    elif asset.evidence_level == "original_design":
        evidence_consistent = refs_resolve
        if not evidence_consistent:
            findings.append("original_design_has_unresolved_optional_sources")
    elif asset.evidence_level == "derived":
        evidence_consistent = bool(asset.related_assets or asset.source_refs) and refs_resolve
        if not asset.related_assets and not asset.source_refs:
            findings.append("derived_asset_missing_parent_or_source_refs")
        elif not evidence_consistent:
            findings.append("derived_asset_reference_unresolved")
    else:
        findings.append("evidence_level_unverified")

    status_allowed = asset.quality_status not in BLOCKED_STATUSES
    if not status_allowed:
        findings.append("quality_status_blocked")
    review_attestation_present = False
    if asset.quality_status in CLAIMED_APPROVAL_STATUSES:
        findings.append("approval_status_is_caller_declared_without_review_attestation")

    ready = (
        evidence_consistent and refs_resolve and status_allowed
        and asset.quality_status in {"candidate", "researched"}
    )
    return {
        "asset_id": asset.asset_id,
        "schema_valid": True,
        "quality_status": asset.quality_status,
        "evidence_level": asset.evidence_level,
        "checks": {
            "references_resolve": refs_resolve,
            "evidence_consistent": evidence_consistent,
            "status_allowed": status_allowed,
            "review_attestation_present": review_attestation_present,
        },
        "unresolved_source_ref_ids": unresolved,
        "linked_source_statuses": {source.source_id: source.verification_status for source in linked},
        "finding_codes": findings,
        "ready_for_curator_review": ready,
        "promotion_performed": False,
        "notice": "Passing means only that supplied schema/links/status metadata are internally consistent and ready for human review. It does not verify claims, source authenticity, reviewer identity, originality or image quality.",
    }


def audit_assets(records, sources=()):
    sources = list(sources)
    results = [assess_asset(record, sources) for record in records]
    finding_counts = Counter(code for result in results for code in result["finding_codes"])
    return {
        "asset_records": len(results),
        "schema_valid_records": sum(result["schema_valid"] for result in results),
        "ready_for_curator_review_records": sum(result["ready_for_curator_review"] for result in results),
        "promotion_count": sum(result["promotion_performed"] for result in results),
        "finding_counts": dict(sorted(finding_counts.items())),
        "records": results,
        "notice": "Deterministic consistency checks only; caller-supplied statuses are not authenticated or independently fact-checked.",
    }


def catalog_records(root=ROOT):
    root = Path(root)
    records = []
    for filename in ("seed.json", "domain-seeds.json", "creative_seeds_115.json"):
        path = root / "assets" / filename
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
            raise ValueError(f"assets/{filename}: expected array of objects")
        records.extend(data)
    return records


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        result = audit_assets(catalog_records(args.root), load_sources(args.root))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
