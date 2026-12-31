"""Unified local CLI for the visual-engine project.

Commands report only real local data. The CLI does not deploy, fetch pages, call
paid models, or turn candidate/legacy data into approved assets.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys

from asset_catalog import LAYERS, load_catalog, search as catalog_search, stats as catalog_stats
from asset_engine import catalog, search
from asset_quality import assess_asset
from complete_assets import audit as complete_assets_audit, show_complete
from core import build_database, load_assets
from cku_import import search as knowledge_search, stats as knowledge_stats
from formal_visual_assets import (
    audit as formal_visual_audit,
    search as formal_visual_search,
    show as formal_visual_show,
    stats as formal_visual_stats,
)
from dimension_engine import decompose_brief
from dimension_registry import load_dimensions
from research_audit import audit
from source_registry import load_sources
from task_store import TaskStore
from typed_delivery import deliver as typed_deliver
from concept_search import generate

ROOT = Path(__file__).resolve().parent
VERSION = "1.0-development"


def _print(value):
    print(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True))


def status_payload(root=ROOT):
    root = Path(root)
    result = audit(root)
    task_path = root / "build" / "tasks.sqlite"
    tasks = TaskStore(task_path).stats() if task_path.exists() else {"total": 0, "by_status": {}, "result_rows": 0}
    cku_path = root / "build" / "cku-public.sqlite"
    knowledge = knowledge_stats(cku_path) if cku_path.exists() else {
        "available": False, "public_assets": 0,
        "notice": "public CKU knowledge index not built",
    }
    formal_path = root / "data" / "cku-public" / "visual_assets.jsonl"
    formal_visual = formal_visual_stats(formal_path) if formal_path.exists() else {
        "formal_visual_assets": 0, "notice": "formal visual assets file not built",
    }
    complete = result.get("complete_visual_assets") or complete_assets_audit(root)
    return {
        "version": VERSION,
        "release_status": "PARTIAL",
        "assets": result["assets"],
        "source_registry": result["source_registry"],
        "formal_asset_quality_gate": result["formal_asset_quality_gate"],
        "dimension_registry": result["dimension_registry"],
        "knowledge": knowledge,
        "formal_visual_assets": formal_visual,
        "complete_visual_assets": complete,
        "catalog": catalog_stats(),
        "target": {
            "complete_visual_assets": complete.get("complete_visual_assets", 0),
            "target_10000": 10000,
            "remaining_to_10000": complete.get("remaining_to_10000", 10000),
            "release_status": "PARTIAL",
        },
        "tasks": tasks,
        "notice": "PARTIAL development build. Complete visual assets (complete_asset layer) are the only layer counted toward 10,000; counts are repository facts and do not establish factual review, aesthetic quality, or V1.0 completion.",
    }


def search_payload(query="", domain=None, limit=50, layer=None):
    if type(limit) is not int or not 1 <= limit <= 500:
        raise ValueError("limit must be 1..500")
    if layer:
        if layer not in LAYERS:
            raise ValueError("unknown asset layer: " + layer)
        return catalog_search(query or "", layer=layer, domain=domain, limit=limit)
    rows = search(query=query, domain=domain)
    return {"query": query, "domain": domain, "count": len(rows), "items": rows[:limit]}


def show_payload(asset_id, layer=None):
    if layer:
        if layer not in LAYERS:
            raise ValueError("unknown asset layer: " + layer)
        for row in load_catalog({layer}):
            if row["asset_id"] == asset_id:
                return row
        if layer == "complete_asset":
            try:
                return {"catalog_id": f"asset:{asset_id}", "asset_layer": "complete_asset",
                        "asset_id": asset_id, "payload": show_complete(asset_id)}
            except ValueError:
                pass
        raise ValueError("unknown asset_id")
    rows = catalog()
    for item in rows:
        if item.get("asset_id") == asset_id:
            return item
    raise ValueError("unknown asset_id")


def validate_payload(root=ROOT, require_formal=False):
    report = audit(root)
    formal = report["formal_asset_quality_gate"]
    complete = report.get("complete_visual_assets") or complete_assets_audit(root)
    if require_formal:
        if complete.get("complete_visual_assets", 0) == 0:
            raise ValueError("no formal complete Asset v1 records are valid")
        if complete.get("schema_valid_count") != complete.get("complete_visual_assets"):
            raise ValueError("complete Asset v1 layer contains schema-invalid records")
    return {
        "valid": True,
        "schema_version": 1,
        "assets": report["assets"],
        "taxonomy": report["taxonomy"],
        "source_registry": report["source_registry"],
        "formal_asset_quality_gate": formal,
        "complete_visual_assets": complete,
        "dimension_registry": report["dimension_registry"],
        "notice": "Structural/reference validation only. No factual, reviewer-identity, originality or aesthetic validation. Complete Asset v1 records are schema-validated separately from legacy mappings.",
    }


def init_payload(root=ROOT):
    root = Path(root)
    assets = load_assets(root / "assets")
    path = build_database(assets, root / "build" / "assets.sqlite")
    TaskStore(root / "build" / "tasks.sqlite")
    return {"initialized": True, "assets": len(assets), "database": str(path), "tasks_database": str(root / "build" / "tasks.sqlite"), "notice": "Local SQLite initialized from existing JSON; no research approval or migration was performed."}


def doctor_payload(root=ROOT):
    root = Path(root)
    required = ["assets/seed.json", "research/taxonomy.json", "research/dimensions.json", "domain_schema.py"]
    checks = {name: (root / name).exists() for name in required}
    build = root / "build"
    checks["build_directory_writable"] = build.exists() and os.access(build, os.W_OK)
    try:
        dimensions = load_dimensions(root)
        dimensions_ok = len(dimensions) == 36
    except ValueError:
        dimensions_ok = False
    checks["dimension_registry_36"] = dimensions_ok
    return {"ok": all(checks.values()), "checks": checks, "notice": "Local structural doctor only; no network or credential checks."}


def create_audit_task(asset_ids, db_path):
    if not isinstance(asset_ids, list) or not asset_ids or any(not isinstance(item, str) or not item for item in asset_ids):
        raise ValueError("at least one asset id is required")
    known = {item["asset_id"] for item in catalog()}
    missing = sorted(set(asset_ids) - known)
    if missing:
        raise ValueError(f"unknown asset ids: {', '.join(missing)}")
    return TaskStore(db_path).create("audit_assets", {"items": asset_ids, "items_kind": "asset_ids", "handler": "asset_quality.assess_asset"})


def run_audit_task(task_id, db_path):
    store = TaskStore(db_path)
    task = store.load(task_id)
    if task["task_type"] != "audit_assets":
        raise ValueError("unsupported task type for this CLI")
    index = {item["asset_id"]: item for item in catalog()}
    sources = load_sources()
    return store.run(task_id, lambda asset_id, _index: assess_asset(index[asset_id], sources))


def export_payload(layer, out_dir):
    from asset_catalog import LAYERS, engine_records
    from complete_assets import load_complete_assets
    if layer not in LAYERS:
        raise ValueError("unknown asset layer: " + str(layer))
    if layer == "complete_asset":
        records = load_complete_assets() + _legacy_complete_records()
    else:
        records = engine_records(layer)
    target = Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)
    jsonl = target / "assets.jsonl"
    jsonl.write_text(
        "\n".join(json.dumps(item, ensure_ascii=False, sort_keys=True) for item in records) + "\n",
        encoding="utf-8",
    )
    manifest = target / "export_manifest.json"
    manifest.write_text(json.dumps({
        "schema_version": 1,
        "mode": "read_only_export",
        "layer": layer,
        "records": len(records),
        "exported_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "notice": "Export is a read-only snapshot; importing it back never promotes records to formal assets.",
    }, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"layer": layer, "records": len(records), "jsonl": str(jsonl), "manifest": str(manifest)}


def _legacy_complete_records():
    path = ROOT / "data" / "legacy-migration" / "legacy_assets_v1.jsonl"
    if not path.exists():
        return []
    from legacy_migration import load_migrated
    try:
        return load_migrated(path)
    except (ValueError, OSError):
        return []


def import_payload(in_path, staging_dir):
    """Validate an exported JSONL into a staging area; nothing is promoted."""
    source = Path(in_path)
    if not source.exists():
        raise ValueError(f"import source missing: {source}")
    records = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines() if line.strip()]
    valid, invalid = 0, []
    from domain_schema import Asset
    for index, item in enumerate(records, 1):
        try:
            Asset.from_dict(item)
            valid += 1
        except Exception as exc:
            invalid.append({"line": index, "error": str(exc)})
    target = Path(staging_dir)
    target.mkdir(parents=True, exist_ok=True)
    staged = target / "staged_import.jsonl"
    staged.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
    return {
        "mode": "staging_only_no_promotion",
        "validated": valid,
        "invalid": len(invalid),
        "errors": invalid[:20],
        "staged": str(staged),
        "notice": "Import validates records into a staging file only; no record becomes a formal asset.",
    }


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="report real repository and task status")
    sub.add_parser("report", help="alias for status")
    sub.add_parser("init", help="initialize local SQLite from JSON assets")
    sub.add_parser("doctor", help="check local structural prerequisites")

    export_parser = sub.add_parser("export", help="export one catalog layer to JSONL + manifest")
    export_parser.add_argument("--layer", choices=("complete_asset", "legacy_seed", "research_atom", "visual_mapping"), default="complete_asset")
    export_parser.add_argument("--out", type=Path, required=True)

    import_parser = sub.add_parser("import", help="validate an exported JSONL into a staging area (no promotion)")
    import_parser.add_argument("path", type=Path)
    import_parser.add_argument("--staging", type=Path, required=True)

    search_parser = sub.add_parser("search", help="catalog search")
    search_parser.add_argument("--query", default="")
    search_parser.add_argument("--domain")
    search_parser.add_argument("--limit", type=int, default=50)
    search_parser.add_argument("--layer", choices=LAYERS)

    show_parser = sub.add_parser("show", help="show one enriched catalog record")
    show_parser.add_argument("asset_id")
    show_parser.add_argument("--layer", choices=LAYERS)

    validate_parser = sub.add_parser("validate", help="structural and reference validation")
    validate_parser.add_argument("--require-formal", action="store_true")

    sub.add_parser("dimensions", help="list 36 dimension IDs")
    brief_parser = sub.add_parser("dimension-brief", help="lexical 36-dimension brief decomposition")
    brief_parser.add_argument("brief")

    concept_parser = sub.add_parser("concept", help="deterministic cross-domain candidates")
    concept_parser.add_argument("--subject", required=True)
    concept_parser.add_argument("--keyword", action="append", default=[])
    concept_parser.add_argument("--count", type=int, default=3)

    director_parser = sub.add_parser("director", help="typed concept/director/evaluation adapter")
    director_parser.add_argument("brief", type=Path)
    director_parser.add_argument("--created-at")
    director_parser.add_argument("--output", type=Path)

    knowledge_parser = sub.add_parser("knowledge", help="public CKU knowledge layer")
    knowledge_sub = knowledge_parser.add_subparsers(dest="knowledge_command", required=True)
    knowledge_search_p = knowledge_sub.add_parser("search")
    knowledge_search_p.add_argument("query")
    knowledge_search_p.add_argument("--limit", type=int, default=20)
    knowledge_search_p.add_argument("--db", type=Path, default=ROOT / "build" / "cku-public.sqlite")
    knowledge_search_p.add_argument("--include-restricted", action="store_true")
    knowledge_stats_p = knowledge_sub.add_parser("stats")
    knowledge_stats_p.add_argument("--db", type=Path, default=ROOT / "build" / "cku-public.sqlite")

    formal_parser = sub.add_parser("visual-assets", help="human-accepted formal visual assets")
    formal_sub = formal_parser.add_subparsers(dest="formal_command", required=True)
    formal_stats_p = formal_sub.add_parser("stats")
    formal_stats_p.add_argument("--path", type=Path, default=ROOT / "data" / "cku-public" / "visual_assets.jsonl")
    formal_search_p = formal_sub.add_parser("search")
    formal_search_p.add_argument("query", nargs="?", default="")
    formal_search_p.add_argument("--domain")
    formal_search_p.add_argument("--limit", type=int, default=50)
    formal_search_p.add_argument("--path", type=Path, default=ROOT / "data" / "cku-public" / "visual_assets.jsonl")
    formal_show_p = formal_sub.add_parser("show")
    formal_show_p.add_argument("visual_asset_id")
    formal_show_p.add_argument("--path", type=Path, default=ROOT / "data" / "cku-public" / "visual_assets.jsonl")
    formal_audit_p = formal_sub.add_parser("audit")
    formal_audit_p.add_argument("--path", type=Path, default=ROOT / "data" / "cku-public" / "visual_assets.jsonl")
    formal_audit_p.add_argument("--output", type=Path)

    task_parser = sub.add_parser("task", help="persistent resumable local tasks")
    task_sub = task_parser.add_subparsers(dest="task_command", required=True)
    task_list = task_sub.add_parser("list")
    task_list.add_argument("--status")
    task_list.add_argument("--limit", type=int, default=100)
    task_list.add_argument("--db", type=Path, default=ROOT / "build" / "tasks.sqlite")
    task_create = task_sub.add_parser("create")
    task_create.add_argument("--asset-id", action="append", required=True)
    task_create.add_argument("--db", type=Path, default=ROOT / "build" / "tasks.sqlite")
    task_run = task_sub.add_parser("run")
    task_run.add_argument("task_id")
    task_run.add_argument("--db", type=Path, default=ROOT / "build" / "tasks.sqlite")
    task_resume = task_sub.add_parser("resume")
    task_resume.add_argument("task_id")
    task_resume.add_argument("--db", type=Path, default=ROOT / "build" / "tasks.sqlite")
    task_cancel = task_sub.add_parser("cancel")
    task_cancel.add_argument("task_id")
    task_cancel.add_argument("--db", type=Path, default=ROOT / "build" / "tasks.sqlite")
    task_results = task_sub.add_parser("results")
    task_results.add_argument("task_id")
    task_results.add_argument("--limit", type=int, default=100)
    task_results.add_argument("--db", type=Path, default=ROOT / "build" / "tasks.sqlite")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command in {"status", "report"}:
            _print(status_payload())
        elif args.command == "init":
            _print(init_payload())
        elif args.command == "export":
            _print(export_payload(args.layer, args.out))
        elif args.command == "import":
            _print(import_payload(args.path, args.staging))
        elif args.command == "doctor":
            result = doctor_payload()
            _print(result)
            return 0 if result["ok"] else 1
        elif args.command == "search":
            _print(search_payload(args.query, args.domain, args.limit, args.layer))
        elif args.command == "show":
            _print(show_payload(args.asset_id, args.layer))
        elif args.command == "validate":
            _print(validate_payload(require_formal=args.require_formal))
        elif args.command == "dimensions":
            items = load_dimensions()
            _print({"dimension_count": len(items), "dimension_ids": [item.dimension_id for item in items], "weights_calibrated": False})
        elif args.command == "dimension-brief":
            _print(decompose_brief(args.brief))
        elif args.command == "concept":
            _print(generate(args.subject, keywords=args.keyword, count=args.count))
        elif args.command == "director":
            result = typed_deliver(json.loads(args.brief.read_text(encoding="utf-8")), created_at=args.created_at)
            if args.output:
                with args.output.open("x", encoding="utf-8") as stream:
                    stream.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
            _print(result)
        elif args.command == "knowledge":
            if not args.db.exists():
                raise ValueError(f"knowledge DB missing: {args.db}; run cku_import.py build-public --dataset data/cku-public --out-sqlite {args.db}")
            if args.knowledge_command == "search":
                _print(knowledge_search(args.db, args.query, args.limit, not args.include_restricted))
            else:
                _print(knowledge_stats(args.db))
        elif args.command == "visual-assets":
            if args.formal_command == "stats":
                _print(formal_visual_stats(args.path))
            elif args.formal_command == "search":
                _print(formal_visual_search(args.query, args.domain, args.limit, args.path))
            elif args.formal_command == "show":
                _print(formal_visual_show(args.visual_asset_id, args.path))
            else:
                _print(formal_visual_audit(args.path, args.output))
        elif args.command == "task":
            store = TaskStore(args.db)
            if args.task_command == "list":
                _print({"tasks": store.list(args.status, args.limit), "stats": store.stats()})
            elif args.task_command == "create":
                _print(create_audit_task(args.asset_id, args.db))
            elif args.task_command in {"run", "resume"}:
                _print(run_audit_task(args.task_id, args.db))
            elif args.task_command == "cancel":
                _print(store.cancel(args.task_id))
            elif args.task_command == "results":
                _print({"task": store.load(args.task_id), "results": store.results(args.task_id, args.limit)})
        return 0
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
        return 2


if __name__ == "__main__":
    sys.exit(main())
