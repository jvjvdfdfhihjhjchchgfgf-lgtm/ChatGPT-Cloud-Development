"""Checkpointed incremental import for local research records (idempotent, isolated).

Research cards (source notes, enrichment, deep-research) are imported into a
persistent append-only JSONL queue. Each record is written immediately, so a
process crash never loses completed imports; re-running skips unchanged records
(幂等) and continues a checkpointed task after interruption. Malformed records
are isolated and reported, never silently dropped or promoted to formal assets.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from task_store import TaskStore

ROOT = Path(__file__).resolve().parent
DEFAULT_QUEUE = ROOT / "data" / "research-queue" / "research_records.jsonl"
DEFAULT_DB = ROOT / "build" / "research-import.sqlite"
RESEARCH_FILES = ("research/source-notes.json", "research/enrichment.json", "research/deep-research.json")
MAX_RECORD_BYTES = 256 * 1024


def _record_id(item: dict) -> str:
    for key in ("id", "asset_id", "record_id"):
        value = item.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return hashlib.sha256(json.dumps(item, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def load_records(root: Path = ROOT) -> list[dict]:
    root = Path(root)
    records: list[dict] = []
    for relative in RESEARCH_FILES:
        path = root / relative
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError(f"{relative}: expected JSON array")
        for index, item in enumerate(data):
            if not isinstance(item, dict):
                raise ValueError(f"{relative}[{index}]: expected object")
            records.append({
                "source_file": relative,
                "source_index": index,
                "record_id": _record_id(item),
                "payload": item,
            })
    return records


def _fingerprint(record: dict) -> str:
    return hashlib.sha256(json.dumps(record["payload"], ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def _load_queue(path: Path) -> dict[str, dict]:
    path = Path(path)
    if not path.exists():
        return {}
    queue: dict[str, dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        queue[item["record_id"]] = item
    return queue


def _validate(record: dict) -> None:
    if not record["record_id"]:
        raise ValueError("record without id")
    if len(json.dumps(record["payload"], ensure_ascii=False)) > MAX_RECORD_BYTES:
        raise ValueError(f"record {record['record_id']} exceeds {MAX_RECORD_BYTES} bytes")


def _import_one(record: dict, queue: dict[str, dict], queue_file: Path) -> dict:
    fingerprint = _fingerprint(record)
    existing = queue.get(record["record_id"])
    if existing is not None and existing.get("fingerprint") == fingerprint:
        return {"record_id": record["record_id"], "status": "unchanged"}
    _validate(record)
    entry = {
        "record_id": record["record_id"],
        "source_file": record["source_file"],
        "source_index": record["source_index"],
        "fingerprint": fingerprint,
        "payload": record["payload"],
    }
    queue[record["record_id"]] = entry
    with queue_file.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")
    return {"record_id": record["record_id"], "status": "imported"}


def import_records(root: Path = ROOT, queue_path: Path = DEFAULT_QUEUE,
                   db_path: Path = DEFAULT_DB) -> dict:
    root = Path(root)
    records = load_records(root)
    queue_file = Path(queue_path)
    queue_file.parent.mkdir(parents=True, exist_ok=True)
    queue = _load_queue(queue_file)
    store = TaskStore(db_path)
    task = store.create("import_research_records", {"queue": str(queue_file), "records": len(records)})

    def handler(item, index):
        return _import_one(item, queue, queue_file)

    try:
        task = store.run(task["task_id"], handler, items=records)
        imported = sum(1 for row in store.results(task["task_id"]) if row["result"]["status"] == "imported")
        unchanged = sum(1 for row in store.results(task["task_id"]) if row["result"]["status"] == "unchanged")
        failed = []
    except Exception as exc:
        imported = unchanged = 0
        failed = [f"{type(exc).__name__}: {exc}"]
    return {
        "schema_version": 1,
        "mode": "checkpointed_incremental_import",
        "source_records": len(records),
        "imported": imported,
        "unchanged": unchanged,
        "failed": len(failed),
        "errors": failed,
        "queue_records": len(_load_queue(queue_file)),
        "task_id": task["task_id"],
        "notice": "Research records are queue entries only; they are not formal assets and carry no approval state.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    imp = sub.add_parser("import", help="import local research records into the persistent queue")
    imp.add_argument("--root", type=Path, default=ROOT)
    imp.add_argument("--queue", type=Path, default=DEFAULT_QUEUE)
    imp.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = parser.parse_args(argv)
    try:
        result = import_records(args.root, args.queue, args.db)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
