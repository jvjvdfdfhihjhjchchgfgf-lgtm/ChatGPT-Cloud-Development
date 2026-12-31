"""Promote human-accepted CKU visual candidates into a formal visual-asset table.

Promotion is intentionally separate from candidate generation and pre-review.
Only the latest human accept decision for a mapping can be promoted; AI-assisted
decisions and rejects never promote.
"""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3

from cku_visual import load_all
from cku_visual_batch import DEFAULT_BATCHES, promotable_batches
from cku_visual_review import promotable
from external_public_sources import load_all_assets

ROOT = Path(__file__).resolve().parent
DEFAULT_DB = ROOT / "build" / "cku-public.sqlite"
DEFAULT_OUT = ROOT / "build" / "visual-assets.sqlite"
DEFAULT_DECISIONS = ROOT / "data" / "cku-public" / "visual_review_decisions.jsonl"

SCHEMA = """
CREATE TABLE IF NOT EXISTS visual_assets (
    visual_asset_id TEXT PRIMARY KEY,
    mapping_id TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    source_asset_id TEXT NOT NULL,
    source_ids TEXT NOT NULL,
    source_licenses TEXT NOT NULL,
    definition TEXT NOT NULL,
    visual_features TEXT NOT NULL,
    dimension_tags TEXT NOT NULL,
    prompt TEXT NOT NULL,
    negative_prompt TEXT NOT NULL,
    provenance TEXT NOT NULL,
    quality_status TEXT NOT NULL,
    review_status TEXT NOT NULL,
    reviewer TEXT NOT NULL,
    decision_id TEXT NOT NULL,
    schema_version INTEGER NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS promotion_log (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    mapping_id TEXT NOT NULL,
    decision_id TEXT NOT NULL,
    action TEXT NOT NULL,
    reviewer TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS visual_assets_source ON visual_assets(source_asset_id);
"""


def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _public_ids(db_path):
    con = sqlite3.connect(db_path)
    try:
        ids = {row[0] for row in con.execute("SELECT asset_id FROM cku_assets WHERE public_safe=1")}
    finally:
        con.close()
    ids.update(item["asset_id"] for item in load_all_assets())
    return ids


def promote(db_path=DEFAULT_DB, decisions_path=DEFAULT_DECISIONS, out_path=DEFAULT_OUT,
            dry_run=False, batch_path=DEFAULT_BATCHES):
    candidates = {item["mapping_id"]: item for item in load_all()}
    accepted_by_id = {item["mapping_id"]: item for item in promotable(decisions_path)}
    for batch in promotable_batches(batch_path):
        for mapping_id in batch["mapping_ids"]:
            accepted_by_id.setdefault(mapping_id, {
                "mapping_id": mapping_id,
                "decision_id": batch["batch_id"],
                "reviewer": batch["reviewer"],
                "reason": batch["reason"],
                "batch_id": batch["batch_id"],
            })
    accepted = list(accepted_by_id.values())
    public_ids = _public_ids(db_path)
    prepared = []
    rejected = []
    for decision in accepted:
        mapping_id = decision["mapping_id"]
        candidate = candidates.get(mapping_id)
        if candidate is None:
            rejected.append({"mapping_id": mapping_id, "reason": "unknown mapping"})
            continue
        if candidate["source_asset_id"] not in public_ids:
            rejected.append({"mapping_id": mapping_id, "reason": "source asset not in public DB"})
            continue
        if candidate["not_formal_asset"] is not True:
            rejected.append({"mapping_id": mapping_id, "reason": "candidate was not marked non-formal"})
            continue
        prepared.append((candidate, decision))
    if dry_run:
        return {"dry_run": True, "promotable": len(prepared), "rejected": rejected,
                "formal_assets_written": 0, "notice": "No database was written."}
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    now = _now()
    written = 0
    with closing(sqlite3.connect(out_path)) as db:
        db.executescript(SCHEMA)
        with db:
            for candidate, decision in prepared:
                visual_asset_id = "VA-" + candidate["mapping_id"]
                db.execute(
                    """INSERT INTO visual_assets
                    (visual_asset_id,mapping_id,title,source_asset_id,source_ids,source_licenses,
                     definition,visual_features,dimension_tags,prompt,negative_prompt,provenance,
                     quality_status,review_status,reviewer,decision_id,schema_version,created_at)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                    ON CONFLICT(mapping_id) DO UPDATE SET
                     title=excluded.title, source_asset_id=excluded.source_asset_id,
                     source_ids=excluded.source_ids, source_licenses=excluded.source_licenses,
                     definition=excluded.definition, visual_features=excluded.visual_features,
                     dimension_tags=excluded.dimension_tags, prompt=excluded.prompt,
                     negative_prompt=excluded.negative_prompt, provenance=excluded.provenance,
                     quality_status=excluded.quality_status, review_status=excluded.review_status,
                     reviewer=excluded.reviewer, decision_id=excluded.decision_id,
                     created_at=excluded.created_at
                    WHERE visual_assets.decision_id <> excluded.decision_id""",
                    (
                        visual_asset_id, candidate["mapping_id"], candidate["source_name_en"],
                        candidate["source_asset_id"], json.dumps(candidate["source_ids"], ensure_ascii=False),
                        json.dumps(candidate["source_license"], ensure_ascii=False),
                        candidate["source_fact"], json.dumps(candidate["visual_features"], ensure_ascii=False),
                        json.dumps(candidate["dimension_tags"], ensure_ascii=False),
                        candidate["prompt"], candidate["negative_prompt"],
                        json.dumps({"mapping_id": candidate["mapping_id"],
                                    "visual_feature_origin": candidate["visual_feature_origin"],
                                    "source_fact": candidate["source_fact"],
                                    "limitations": "映射字段经人工批次接受；视觉特征为设计推演，不是来源事实；升级为完整资产后的 research/domain/usage 等字段为规则派生，未单独人工审核。"}, ensure_ascii=False),
                        "researched", "human_accepted", decision["reviewer"], decision["decision_id"], 1, now,
                    ),
                )
                already_logged = db.execute(
                    "SELECT 1 FROM promotion_log WHERE mapping_id=? AND decision_id=? AND action='promoted'",
                    (candidate["mapping_id"], decision["decision_id"]),
                ).fetchone()
                if already_logged is None:
                    db.execute(
                        "INSERT INTO promotion_log (mapping_id,decision_id,action,reviewer,created_at) VALUES (?,?,?,?,?)",
                        (candidate["mapping_id"], decision["decision_id"], "promoted", decision["reviewer"], now),
                    )
                written += 1
    return {"dry_run": False, "promotable": len(prepared), "rejected": rejected,
            "formal_assets_written": written, "out": str(out_path),
            "notice": "Only explicit human accept decisions were promoted; quality_status is researched, not verified/approved."}


def stats(out_path=DEFAULT_OUT):
    out_path = Path(out_path)
    if not out_path.exists():
        return {"formal_visual_assets": 0, "notice": "no promotion database yet"}
    with closing(sqlite3.connect(out_path)) as db:
        count = db.execute("SELECT COUNT(*) FROM visual_assets").fetchone()[0]
        by_status = db.execute("SELECT quality_status, COUNT(*) FROM visual_assets GROUP BY quality_status").fetchall()
        logs = db.execute("SELECT COUNT(*) FROM promotion_log").fetchone()[0]
    return {"formal_visual_assets": count, "by_quality_status": dict(by_status), "promotion_log_rows": logs,
            "notice": "Formal visual assets promoted only by explicit human accept decisions."}


def export_jsonl(out_path=DEFAULT_OUT, jsonl_path=None):
    out_path = Path(out_path)
    if not out_path.exists():
        raise ValueError("promotion database does not exist")
    jsonl_path = Path(jsonl_path or (ROOT / "data" / "cku-public" / "visual_assets.jsonl"))
    with closing(sqlite3.connect(out_path)) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute("SELECT * FROM visual_assets ORDER BY visual_asset_id").fetchall()
    lines = []
    for row in rows:
        item = dict(row)
        for key in ("source_ids", "source_licenses", "visual_features", "dimension_tags", "provenance"):
            item[key] = json.loads(item[key])
        lines.append(json.dumps(item, ensure_ascii=False, sort_keys=True))
    jsonl_path.parent.mkdir(parents=True, exist_ok=True)
    jsonl_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return {"formal_visual_assets": len(lines), "jsonl": str(jsonl_path)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    promote_p = sub.add_parser("run")
    promote_p.add_argument("--db", type=Path, default=DEFAULT_DB)
    promote_p.add_argument("--decisions", type=Path, default=DEFAULT_DECISIONS)
    promote_p.add_argument("--out", type=Path, default=DEFAULT_OUT)
    promote_p.add_argument("--batches", type=Path, default=DEFAULT_BATCHES)
    promote_p.add_argument("--dry-run", action="store_true")
    stats_p = sub.add_parser("stats")
    stats_p.add_argument("--out", type=Path, default=DEFAULT_OUT)
    export_p = sub.add_parser("export")
    export_p.add_argument("--out", type=Path, default=DEFAULT_OUT)
    export_p.add_argument("--jsonl", type=Path, default=ROOT / "data" / "cku-public" / "visual_assets.jsonl")
    args = parser.parse_args(argv)
    try:
        if args.command == "run":
            if not args.db.exists():
                raise ValueError("public CKU DB missing; run cku_import.py build-public first")
            result = promote(args.db, args.decisions, args.out, args.dry_run, args.batches)
        elif args.command == "export":
            result = export_jsonl(args.out, args.jsonl)
        else:
            result = stats(args.out)
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
