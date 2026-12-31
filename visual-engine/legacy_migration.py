"""Idempotent legacy seed -> formal Asset v1 migration (rule-derived, not human review).

Legacy seeds (63 records in assets/*.json) are converted into strict Asset v1
records so the complete layer can carry them. This is a rule-derived migration:
missing facts are never synthesized. Records keep their original asset_id, their
source-note provenance where present, and an explicit review scope of
"legacy_seed_migration" with reviewer_kind="system_rule". Enrichment fields are
labelled not_human_reviewed; quality_status stays "candidate" because no
documented facts were researched.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from dimension_engine import dimensions as dimension_evidence
from domain_schema import Asset
from migration_preflight import load_legacy

ROOT = Path(__file__).resolve().parent

ASSET_FILES = ("seed.json", "domain-seeds.json", "creative_seeds_115.json")
CREATED_AT = "2026-12-31T00:00:00Z"


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _read_notes(root: Path) -> dict[str, list[dict]]:
    path = Path(root) / "research" / "source-notes.json"
    if not path.exists():
        return {}
    notes = json.loads(path.read_text(encoding="utf-8"))
    linked: dict[str, list[dict]] = {}
    for note in notes:
        if isinstance(note, dict) and note.get("asset_id"):
            linked.setdefault(note["asset_id"], []).append(note)
    return linked


def _definition_for(record: dict, notes: list[dict]) -> tuple[str, str]:
    for note in notes:
        fact = (note.get("fact") or note.get("source_fact") or "").strip()
        if fact:
            return fact, "source_note_documented_fact"
    features = "；".join(record.get("visual_features", []))
    applications = "；".join(record.get("creative_applications", []))
    return (
        f"视觉种子条目：{record.get('name', '')}；视觉特征：{features or '无'}；"
        f"创意应用：{applications or '无'}。此为规则派生的结构性描述，不是已核验的科学事实。",
        "legacy_seed_rule_derived_description",
    )


def _dimension_tags(record: dict) -> list[str]:
    tags: list[str] = []
    for dimension_id, evidence in dimension_evidence(record).items():
        if evidence:
            tags.append(dimension_id)
    return sorted(set(tags))


def _source_refs(record: dict, notes: list[dict]) -> list[str]:
    refs: list[str] = []
    for note in notes:
        for ref in note.get("source_refs", []):
            if isinstance(ref, str) and ref and ref not in refs:
                refs.append(ref)
    return refs


def migrate_record(record: dict, notes: list[dict]) -> dict:
    definition, fact_status = _definition_for(record, notes)
    visual_description = "；".join(record.get("visual_features", [])) or record.get("name", "")
    tags = _dimension_tags(record)
    aliases = [item for item in record.get("aliases", []) if isinstance(item, str) and item]
    review = {
        "review_scope": "legacy_seed_migration",
        "reviewer": "system",
        "reviewer_kind": "system_rule",
        "reviewed_fields": ["asset_id", "name", "domain", "visual_features", "aliases"],
        "enrichment_review_status": "not_human_reviewed",
        "enrichment_fields": [
            "definition", "visual_description", "dimension_tags", "usage_scenarios",
            "combination_rules", "research", "physical_properties", "aesthetic_properties",
        ],
        "accepted_at": CREATED_AT,
        "notice": (
            "Legacy seeds were migrated by deterministic rules; no person reviewed the "
            "upgraded fields. The migration preserves original IDs and provenance only."
        ),
    }
    payload = {
        "asset_id": record["asset_id"],
        "canonical_name": record.get("name", record.get("canonical_name", "")),
        "language": "zh",
        "domain": record.get("domain", ""),
        "subdomain": record.get("category") or None,
        "asset_type": record.get("source_type", "visual_asset"),
        "definition": definition,
        "visual_description": visual_description,
        "visual_features": list(record.get("visual_features", [])),
        "dimension_tags": tags,
        "usage_scenarios": list(record.get("creative_applications", [])),
        "combination_rules": [
            "跨域转译时保留主体可识别结构与已迁移的视觉特征，不宣称事实等价。",
        ],
        "incompatibilities": [],
        "related_assets": [],
        "source_refs": _source_refs(record, notes),
        "evidence_level": "derived",
        "confidence": 0.3,
        "quality_status": "candidate",
        "created_at": CREATED_AT,
        "updated_at": CREATED_AT,
        "aliases": aliases,
        "physical_properties": {},
        "aesthetic_properties": {},
        "research": {
            "fact": definition,
            "fact_status": fact_status,
            "mechanism": "",
            "mechanism_status": "not_documented_in_selected_public_metadata",
            "visual_atoms": list(record.get("visual_features", [])),
            "creative_translation": "；".join(record.get("creative_applications", [])),
            "structural_rule": "",
            "limits": (
                "迁移自 legacy 种子的规则派生条目；视觉特征为设计推演，"
                "没有独立事实核验、审美评价或人工审核。"
            ),
            "visual_feature_origin": "design_derivation",
            "source_asset_id": record["asset_id"],
            "source_url": "",
            "source_attribution": "legacy seed provenance",
            "source_licenses": [],
            "domain_assignment": {
                "method": "legacy_seed_domain",
                "rule": "assets/*.json record domain field",
                "notice": "Legacy seed domain is preserved from the seed record, not reclassified.",
            },
        },
        "review": review,
        "schema_version": 1,
    }
    try:
        model = Asset.from_dict(payload)
    except Exception as exc:
        raise ValueError(f"legacy asset {record['asset_id']} violates Asset schema: {exc}") from exc
    if model.to_dict() != payload:
        raise ValueError(f"legacy asset {record['asset_id']} did not round-trip through Asset")
    return payload


def migrate(root: Path = ROOT) -> dict:
    root = Path(root)
    output_dir = root / "data" / "legacy-migration"
    output_file = output_dir / "legacy_assets_v1.jsonl"
    report_file = output_dir / "migration_report.json"
    rows = load_legacy(root)
    notes = _read_notes(root)
    ids: list[str] = []
    payloads: list[dict] = []
    for row in rows:
        record = row["record"]
        payload = migrate_record(record, notes.get(record.get("asset_id"), []))
        payloads.append(payload)
        ids.append(payload["asset_id"])
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate legacy asset_id after migration")
    payloads.sort(key=lambda item: item["asset_id"])
    by_status = Counter(item["review"]["review_scope"] for item in payloads)
    fact_statuses = Counter(item["research"]["fact_status"] for item in payloads)
    report = {
        "schema_version": 1,
        "mode": "rule_derived_migration",
        "generated_at": _now(),
        "legacy_records": len(rows),
        "migrated_records": len(payloads),
        "already_formal_before": 0,
        "by_migration_status": dict(sorted(by_status.items())),
        "fact_status_counts": dict(sorted(fact_statuses.items())),
        "with_documented_definition": sum(
            1 for item in payloads if item["research"]["fact_status"] == "source_note_documented_fact"
        ),
        "output": str(output_file.relative_to(root)),
        "migration_policy": [
            "Original asset_ids, names, domains, features and aliases are preserved.",
            "Definitions without a documented source note are rule-derived structural descriptions, never synthesized facts.",
            "review_scope is legacy_seed_migration with reviewer_kind=system_rule; enrichment is not human-reviewed.",
            "quality_status stays candidate; no promotion to researched/verified/approved is claimed.",
            "Re-running produces identical records (idempotent); source JSON is never modified.",
        ],
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file.write_text(
        "\n".join(json.dumps(item, ensure_ascii=False, sort_keys=True) for item in payloads) + "\n",
        encoding="utf-8",
    )
    report_file.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def load_migrated(path: Path = ROOT / "data" / "legacy-migration" / "legacy_assets_v1.jsonl") -> list[dict]:
    path = Path(path)
    if not path.exists():
        raise ValueError(f"legacy migration layer missing: {path}; run `python legacy_migration.py migrate`")
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    ids: set[str] = set()
    for item in rows:
        model = Asset.from_dict(item)
        if model.to_dict() != item:
            raise ValueError(f"legacy asset {item['asset_id']} did not round-trip through Asset")
        if item["asset_id"] in ids:
            raise ValueError(f"duplicate legacy asset_id: {item['asset_id']}")
        ids.add(item["asset_id"])
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("migrate", help="run the idempotent legacy seed migration")
    sub.add_parser("load", help="validate the migrated legacy layer")
    args = parser.parse_args(argv)
    try:
        if args.command == "migrate":
            result = migrate()
        else:
            rows = load_migrated()
            result = {"migrated_records": len(rows), "valid": True}
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
