"""Read-only preflight for legacy seed -> formal Asset schema v1 migration.

This command never edits source JSON or SQLite. It identifies lossless mappings,
manual-review fields, source-reference gaps and duplicate-name candidates.
"""
import argparse
from collections import Counter, defaultdict
from dataclasses import MISSING, fields
import json
from pathlib import Path
import re
import sys

from domain_schema import Asset, ModelError

ROOT = Path(__file__).resolve().parent
ASSET_FILES = ("seed.json", "domain-seeds.json", "creative_seeds_115.json")
SAFE_MAP = {
    "asset_id": "asset_id",
    "name": "canonical_name",
    "domain": "domain",
    "visual_features": "visual_features",
    "creative_applications": "usage_scenarios",
    "aliases": "aliases",
}
REVIEW_MAP = {
    "category": "legacy_category",
    "source_type": "legacy_source_type",
    "review_status": "legacy_review_status",
    "research_status": "legacy_research_status",
    "provenance": "legacy_provenance",
    "roles": "legacy_roles",
    "usage": "legacy_usage",
}
REQUIRED_ASSET_FIELDS = tuple(
    item.name for item in fields(Asset)
    if item.default is MISSING and item.default_factory is MISSING
)


def _normalize_name(value):
    return re.sub(r"[^\w\u4e00-\u9fff]", "", value.casefold()) if isinstance(value, str) else ""


def load_legacy(root=ROOT):
    root = Path(root)
    rows = []
    for filename in ASSET_FILES:
        path = root / "assets" / filename
        if not path.exists():
            continue
        try:
            records = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"invalid assets/{filename}: {exc}") from exc
        if not isinstance(records, list):
            raise ValueError(f"assets/{filename}: expected JSON array")
        for index, record in enumerate(records):
            if not isinstance(record, dict):
                raise ValueError(f"assets/{filename}[{index}]: expected object")
            rows.append({"file": filename, "index": index, "record": record})
    if not rows:
        raise ValueError("no legacy asset records found")
    return rows


def _source_notes(root, asset_ids):
    path = Path(root) / "research" / "source-notes.json"
    if not path.exists():
        return {}
    try:
        notes = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid research/source-notes.json: {exc}") from exc
    if not isinstance(notes, list):
        raise ValueError("research/source-notes.json: expected JSON array")
    linked = defaultdict(list)
    for note in notes:
        if isinstance(note, dict) and note.get("asset_id") in asset_ids:
            linked[note["asset_id"]].append(note)
    return linked


def preflight(root=ROOT):
    rows = load_legacy(root)
    ids = defaultdict(list)
    names = defaultdict(list)
    for row in rows:
        record = row["record"]
        asset_id = record.get("asset_id")
        if isinstance(asset_id, str) and asset_id:
            ids[asset_id].append(row)
        normalized = _normalize_name(record.get("name") or record.get("canonical_name"))
        if normalized:
            names[normalized].append(row)

    valid_ids = set(ids)
    notes = _source_notes(root, valid_ids)
    records = []
    formal_valid = 0
    status_counts = Counter()
    field_counts = Counter()
    gap_counts = Counter()

    for row in rows:
        old = row["record"]
        target = {new: old[legacy] for legacy, new in SAFE_MAP.items() if legacy in old}
        missing_draft_fields = sorted(set(REQUIRED_ASSET_FIELDS) - set(target))
        gap_counts.update(missing_draft_fields)
        # Preserve these as review metadata only. They are never promoted to
        # evidence_level/quality_status or treated as a formal source reference.
        review_values = {new: old[legacy] for legacy, new in REVIEW_MAP.items() if legacy in old}
        mapped_legacy_fields = set(SAFE_MAP) | set(REVIEW_MAP)
        unmapped_legacy_fields = sorted(set(old) - mapped_legacy_fields)
        try:
            Asset.from_dict(old)
            valid = True
            error = None
            formal_valid += 1
            status = "already_formal_v1"
        except ModelError as exc:
            valid = False
            error = str(exc)
            status = "manual_enrichment_required"
        for key in SAFE_MAP:
            field_counts[key] += int(key in old and bool(old[key]))
        status_counts[status] += 1
        asset_id = old.get("asset_id")
        records.append({
            "file": row["file"],
            "record_index": row["index"],
            "asset_id": asset_id,
            "legacy_name": old.get("name", old.get("canonical_name")),
            "preflight_status": status,
            "formal_schema_valid": valid,
            "schema_error": error,
            "safe_draft_mapping": target,
            "missing_formal_fields_after_safe_mapping": missing_draft_fields,
            "review_only_fields": review_values,
            "unmapped_legacy_fields_preserved_in_source": unmapped_legacy_fields,
            "source_note_rows": len(notes.get(asset_id, [])),
            "source_note_is_formal_source_ref": False,
            "migration_applied": False,
        })

    duplicate_ids = [
        {"asset_id": key, "locations": [{"file": r["file"], "record_index": r["index"]} for r in group]}
        for key, group in sorted(ids.items()) if len(group) > 1
    ]
    duplicate_names = []
    for group in names.values():
        if len(group) > 1:
            duplicate_names.append({
                "normalized_name": _normalize_name(group[0]["record"].get("name") or group[0]["record"].get("canonical_name")),
                "records": [{"asset_id": r["record"].get("asset_id"), "file": r["file"], "name": r["record"].get("name")} for r in group],
                "action": "manual_duplicate_review; keep IDs until references are migrated",
            })
    duplicate_names.sort(key=lambda item: item["normalized_name"])

    return {
        "report_schema_version": 1,
        "mode": "read_only_preflight",
        "formal_asset_schema_version": 1,
        "summary": {
            "legacy_records": len(rows),
            "unique_nonempty_ids": len(valid_ids),
            "duplicate_id_groups": len(duplicate_ids),
            "normalized_name_groups": len(names),
            "duplicate_name_groups": len(duplicate_names),
            "already_formal_v1": formal_valid,
            "requires_manual_enrichment": len(rows) - formal_valid,
            "source_note_linked_asset_ids": len(notes),
            "formal_migration_applied": False,
        },
        "safe_field_presence_counts": dict(sorted(field_counts.items())),
        "missing_formal_fields_after_safe_mapping_counts": dict(sorted(gap_counts.items())),
        "preflight_status_counts": dict(sorted(status_counts.items())),
        "duplicate_ids": duplicate_ids,
        "duplicate_names": duplicate_names,
        "records": records,
        "migration_policy": [
            "No source JSON or database was changed.",
            "name/domain/visual_features/asset_id and existing creative_applications/aliases are listed as safe draft mappings only.",
            "category and source_type remain review-only metadata; neither proves a formal asset type, source, evidence level or quality status.",
            "A source note is not a formal Source ID and does not prove access, factual correctness, independent review or approval.",
            "Missing formal fields must be researched or reviewed by a person; no placeholder facts or approval states are synthesized.",
            "Duplicate names are candidates only; preserve stable IDs until an explicit reference migration is reviewed and tested.",
        ],
    }


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="exit 2 if any record is not a valid formal Asset v1")
    parser.add_argument("--output", type=Path, help="write JSON report to a new file; refuses to overwrite")
    args = parser.parse_args(argv)
    try:
        report = preflight(root)
    except ValueError as exc:
        parser.error(str(exc))
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        try:
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(rendered)
        except OSError as exc:
            parser.error(f"cannot create report: {exc}")
    else:
        print(rendered, end="")
    return 2 if args.strict and report["summary"]["requires_manual_enrichment"] else 0


if __name__ == "__main__":
    sys.exit(main())
