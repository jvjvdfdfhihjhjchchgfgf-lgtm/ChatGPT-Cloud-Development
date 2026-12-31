"""Validate and summarize public CKU visual-mapping candidates.

These are design derivations, not source facts and not formal visual assets.
"""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from dimension_registry import load_dimensions
from external_public_sources import load_all_assets

ROOT = Path(__file__).resolve().parent
CANDIDATES = ROOT / "data" / "cku-public" / "visual_candidates.jsonl"
AUTO_CANDIDATES = ROOT / "data" / "cku-public" / "visual_candidates_auto.jsonl"
EXPANSION_CANDIDATES = ROOT / "data" / "cku-public" / "visual_candidates_expansion.jsonl"
EXTERNAL_CANDIDATES = ROOT / "data" / "public-external" / "visual_candidates_external.jsonl"
EXTERNAL_WAVE2_CANDIDATES = ROOT / "data" / "public-external" / "visual_candidates_external_wave2.jsonl"
CKU_WAVE3_CANDIDATES = ROOT / "data" / "cku-public" / "visual_candidates_expansion_wave3.jsonl"
EXTERNAL_ASSETS = ROOT / "data" / "public-external" / "assets.jsonl"
PUBLIC_SOURCE_IDS = {"S02", "S03", "S04", "S05", "S06", "S07", "S08", "S09"}
ALLOWED_STATUSES = {"creative_candidate", "auto_candidate"}
REQUIRED = (
    "mapping_id", "source_asset_id", "source_name_en", "source_ids", "source_license",
    "source_fact", "visual_feature_origin", "visual_features", "dimension_tags",
    "structural_rule", "visual_language", "color_palette", "lighting", "composition",
    "prompt", "negative_prompt", "visual_use_domains", "validation_status",
    "not_formal_asset", "limitations", "created_at",
)


def load(path=CANDIDATES):
    path = Path(path)
    candidates = []
    seen = set()
    dimension_ids = {item.dimension_id for item in load_dimensions()}
    with path.open(encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid visual candidate line {number}: {exc}") from exc
            missing = [key for key in REQUIRED if key not in item]
            if missing:
                raise ValueError(f"visual candidate {number} missing: {', '.join(missing)}")
            if item["mapping_id"] in seen:
                raise ValueError(f"duplicate visual mapping: {item['mapping_id']}")
            seen.add(item["mapping_id"])
            if item["validation_status"] not in ALLOWED_STATUSES or item["not_formal_asset"] is not True:
                raise ValueError(f"visual candidate {item['mapping_id']} must remain a candidate")
            if item["validation_status"] == "auto_candidate" and item.get("review_status") != "pending_review":
                raise ValueError(f"auto candidate {item['mapping_id']} must be pending_review")
            if item["visual_feature_origin"] != "design_derivation":
                raise ValueError(f"visual candidate {item['mapping_id']} must declare design derivation")
            if not item["source_ids"] or any(source not in PUBLIC_SOURCE_IDS for source in item["source_ids"]):
                raise ValueError(f"visual candidate {item['mapping_id']} has non-public source")
            if not item["visual_features"] or not item["prompt"]:
                raise ValueError(f"visual candidate {item['mapping_id']} lacks visual content")
            unknown_dimensions = sorted(set(item["dimension_tags"]) - dimension_ids)
            if unknown_dimensions:
                raise ValueError(f"visual candidate {item['mapping_id']} has unknown dimensions: {', '.join(unknown_dimensions)}")
            candidates.append(item)
    if not candidates:
        raise ValueError("no visual candidates")
    return candidates


def load_all():
    items = load(CANDIDATES)
    for path in (
        AUTO_CANDIDATES,
        EXPANSION_CANDIDATES,
        EXTERNAL_CANDIDATES,
        EXTERNAL_WAVE2_CANDIDATES,
        CKU_WAVE3_CANDIDATES,
    ):
        if path.exists():
            items += load(path)
    ids = [item["mapping_id"] for item in items]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate visual mapping across candidate files")
    return items


def _formal_mapping_ids():
    path = ROOT / "data" / "cku-public" / "visual_assets.jsonl"
    if not path.exists():
        return set()
    ids = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            ids.add(json.loads(line)["mapping_id"])
    return ids


def stats(path=None):
    items = load(path) if path else load_all()
    formal_ids = _formal_mapping_ids() if not path else set()
    pending_ids = {
        item["mapping_id"] for item in items
        if item.get("review_status") == "pending_review" and item["mapping_id"] not in formal_ids
    }
    promoted_ids = {item["mapping_id"] for item in items if item["mapping_id"] in formal_ids}
    return {
        "candidates": len(items),
        "curated_candidates": sum(1 for item in items if item["validation_status"] == "creative_candidate"),
        "auto_candidates": sum(1 for item in items if item["validation_status"] == "auto_candidate"),
        "pending_review": len(pending_ids),
        "promoted_mappings": len(promoted_ids) if not path else 0,
        "formal_assets": 0,
        "source_asset_ids": sorted({item["source_asset_id"] for item in items}),
        "source_ids": sorted({source for item in items for source in item["source_ids"]}),
        "dimension_coverage": sorted({tag for item in items for tag in item["dimension_tags"]}),
        "notice": (
            "All entries are candidate-layer records; none count as formal visual assets. "
            "pending_review excludes mapping_ids promoted into data/cku-public/visual_assets.jsonl; "
            "promoted_mappings counts candidate records linked to that mapping layer."
        ),
    }


def validate_db(path, db_path):
    items = load(path) if path else load_all()
    with closing(sqlite3.connect(db_path)) as db:
        existing = {row[0] for row in db.execute("SELECT asset_id FROM cku_assets WHERE public_safe=1")}
    existing.update(item["asset_id"] for item in load_all_assets())
    missing = sorted({item["source_asset_id"] for item in items} - existing)
    if missing:
        raise ValueError("visual candidate source assets missing from public DB: " + ", ".join(missing))
    return {"valid": True, "candidates": len(items), "linked_assets": len({item["source_asset_id"] for item in items}),
            "notice": "Links checked against the public CKU subset; content is still a creative candidate."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    stats_p = sub.add_parser("stats")
    stats_p.add_argument("--file", type=Path)
    check_p = sub.add_parser("validate")
    check_p.add_argument("--file", type=Path)
    check_p.add_argument("--db", type=Path, default=ROOT / "build" / "cku-public.sqlite")
    args = parser.parse_args(argv)
    try:
        if args.command == "stats":
            result = stats(args.file)
        else:
            if not args.db.exists():
                raise ValueError("public CKU DB missing; run cku_import.py build-public first")
            result = validate_db(args.file, args.db)
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
