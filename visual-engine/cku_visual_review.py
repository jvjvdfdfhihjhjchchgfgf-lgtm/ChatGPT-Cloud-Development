"""Deterministic pre-review and promotion gate for CKU visual candidates.

Audit checks are structural/source-link checks, not human review. Promotion
requires an explicit human decision record; auto candidates never promote alone.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3

from cku_visual import load_all, EXTERNAL_ASSETS
from dimension_registry import load_dimensions
from external_public_sources import load_all_assets

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "data" / "cku-public" / "visual_review_report.json"
DECISIONS = ROOT / "data" / "cku-public" / "visual_review_decisions.jsonl"
PUBLIC_SOURCES = {"S02", "S03", "S04", "S05", "S06", "S07", "S08", "S09"}


def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _public_assets(db_path):
    con = sqlite3.connect(db_path)
    try:
        rows = con.execute("SELECT asset_id, name_en, name_zh, primary_domain FROM cku_assets WHERE public_safe=1").fetchall()
    finally:
        con.close()
    result = {row[0]: {"name_en": row[1], "name_zh": row[2], "domain": row[3]} for row in rows}
    for item in load_all_assets():
        result[item["asset_id"]] = {
            "name_en": item["name_en"], "name_zh": item.get("name_zh", ""),
            "domain": item["primary_domain"],
        }
    return result


def audit(db_path, output=None, formal_db=None):
    candidates = load_all()
    public = _public_assets(db_path)
    promoted = 0
    if formal_db:
        formal_db = Path(formal_db)
        if formal_db.exists():
            con = sqlite3.connect(formal_db)
            try:
                promoted = con.execute("SELECT COUNT(*) FROM visual_assets").fetchone()[0]
            finally:
                con.close()
    dimensions = {item.dimension_id for item in load_dimensions()}
    source_counts = {}
    for item in candidates:
        source_counts[item["source_asset_id"]] = source_counts.get(item["source_asset_id"], 0) + 1
    rows = []
    counts = {"ready_for_human_review": 0, "auto_pre_review": 0, "needs_fix": 0, "curated": 0, "auto_pending": 0}
    for item in candidates:
        checks = {
            "source_link": item["source_asset_id"] in public,
            "public_sources": bool(item["source_ids"]) and set(item["source_ids"]) <= PUBLIC_SOURCES,
            "dimensions": bool(item["dimension_tags"]) and set(item["dimension_tags"]) <= dimensions,
            "visual_features": len(item["visual_features"]) >= 2,
            "prompt": isinstance(item["prompt"], str) and len(item["prompt"].strip()) >= 40,
            "not_formal": item["not_formal_asset"] is True,
            "unique_source": source_counts[item["source_asset_id"]] == 1,
        }
        passed = all(checks.values())
        if item["validation_status"] == "creative_candidate":
            recommendation = "curated" if passed else "needs_fix"
            counts["curated" if passed else "needs_fix"] += 1
        elif passed:
            recommendation = "auto_pre_review"
            counts["auto_pre_review"] += 1
        else:
            recommendation = "needs_fix"
            counts["needs_fix"] += 1
        rows.append({
            "mapping_id": item["mapping_id"],
            "source_asset_id": item["source_asset_id"],
            "source_name_en": item["source_name_en"],
            "validation_status": item["validation_status"],
            "review_status": item.get("review_status", "curated_seed"),
            "checks": checks,
            "recommendation": recommendation,
            "formal_asset": False,
        })
    report = {
        "schema_version": 1,
        "generated_at": _now(),
        "candidates": len(rows),
        "counts": counts,
        "promoted_formal_assets": promoted,
        "notice": "Pre-review is deterministic and not human approval. Raw candidate files keep historical pending_review markers; promotion is derived from verified human batch decisions recorded in the mapping layer.",
        "records": rows,
    }
    if output:
        output = Path(output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def record_decision(mapping_id, decision, reviewer, reason, reviewer_kind="human", path=DECISIONS):
    if decision not in {"accept", "reject"}:
        raise ValueError("decision must be accept or reject")
    if reviewer_kind not in {"human", "ai_assisted"}:
        raise ValueError("reviewer_kind must be human or ai_assisted")
    if not isinstance(reviewer, str) or not reviewer.strip() or not isinstance(reason, str) or not reason.strip():
        raise ValueError("reviewer and reason are required")
    candidates = {item["mapping_id"]: item for item in load_all()}
    if mapping_id not in candidates:
        raise ValueError("unknown mapping_id")
    record = {
        "decision_id": f"DEC-{mapping_id}-{len(read_decisions(path)) + 1:04d}",
        "mapping_id": mapping_id,
        "decision": decision,
        "reviewer": reviewer.strip(),
        "reviewer_kind": reviewer_kind,
        "reason": reason.strip(),
        "created_at": _now(),
        "promoted": False,
    }
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    return record


def read_decisions(path=DECISIONS):
    path = Path(path)
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def promotable(decisions_path=DECISIONS):
    decisions = read_decisions(decisions_path)
    latest = {}
    for record in decisions:
        if record.get("reviewer_kind") == "human":
            latest[record["mapping_id"]] = record
    return [
        {"mapping_id": key, "decision_id": value["decision_id"], "reviewer": value["reviewer"], "reason": value["reason"]}
        for key, value in latest.items() if value.get("decision") == "accept"
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    audit_p = sub.add_parser("audit")
    audit_p.add_argument("--db", type=Path, default=ROOT / "build" / "cku-public.sqlite")
    audit_p.add_argument("--output", type=Path, default=REPORT)
    audit_p.add_argument("--formal-db", type=Path, default=ROOT / "build" / "visual-assets.sqlite")
    decide_p = sub.add_parser("decide")
    decide_p.add_argument("mapping_id")
    decide_p.add_argument("--decision", choices=("accept", "reject"), required=True)
    decide_p.add_argument("--reviewer", required=True)
    decide_p.add_argument("--reason", required=True)
    decide_p.add_argument("--reviewer-kind", choices=("human", "ai_assisted"), default="human")
    decide_p.add_argument("--path", type=Path, default=DECISIONS)
    status_p = sub.add_parser("promotable")
    status_p.add_argument("--path", type=Path, default=DECISIONS)
    args = parser.parse_args(argv)
    try:
        if args.command == "audit":
            if not args.db.exists():
                raise ValueError("public CKU DB missing; run cku_import.py build-public first")
            result = audit(args.db, args.output, args.formal_db)
        elif args.command == "decide":
            result = record_decision(args.mapping_id, args.decision, args.reviewer, args.reason,
                                     args.reviewer_kind, args.path)
        else:
            result = {"promotable": promotable(args.path), "promoted": False,
                      "notice": "Human accept decisions only; no automatic promotion is performed by this command."}
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
