"""Human batch review with sampling and manifest verification.

A batch is not an auto-approval: it requires a human reviewer, an explicit
reason, a sampled review set and a hash of the exact candidate payloads.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path

from cku_visual import load_all

ROOT = Path(__file__).resolve().parent
DEFAULT_BATCHES = ROOT / "data" / "cku-public" / "visual_batch_decisions.jsonl"


def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _manifest_hash(items):
    payload = [
        {
            "mapping_id": item["mapping_id"],
            "source_asset_id": item["source_asset_id"],
            "source_ids": item["source_ids"],
            "source_license": item["source_license"],
            "visual_features": item["visual_features"],
            "dimension_tags": item["dimension_tags"],
            "prompt": item["prompt"],
            "negative_prompt": item["negative_prompt"],
            "validation_status": item["validation_status"],
        }
        for item in sorted(items, key=lambda value: value["mapping_id"])
    ]
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def read_batches(path=DEFAULT_BATCHES):
    path = Path(path)
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def create_batch(mapping_ids, sampled_ids, reviewer, reason, reviewer_kind="human",
                 full_review=False, path=DEFAULT_BATCHES, created_at=None):
    if not isinstance(mapping_ids, list) or not mapping_ids or any(not isinstance(item, str) or not item for item in mapping_ids):
        raise ValueError("mapping_ids must be a non-empty list of strings")
    if len(set(mapping_ids)) != len(mapping_ids):
        raise ValueError("mapping_ids must be unique")
    if not isinstance(sampled_ids, list) or not sampled_ids or any(item not in mapping_ids for item in sampled_ids):
        raise ValueError("sampled_ids must be a non-empty subset of mapping_ids")
    if len(set(sampled_ids)) != len(sampled_ids):
        raise ValueError("sampled_ids must be unique")
    if reviewer_kind not in {"human", "ai_assisted"}:
        raise ValueError("reviewer_kind must be human or ai_assisted")
    if not isinstance(reviewer, str) or not reviewer.strip() or not isinstance(reason, str) or not reason.strip():
        raise ValueError("reviewer and reason are required")
    candidates = {item["mapping_id"]: item for item in load_all()}
    unknown = sorted(set(mapping_ids) - set(candidates))
    if unknown:
        raise ValueError("unknown mapping_ids: " + ", ".join(unknown))
    minimum = len(mapping_ids) if full_review else max(1, math.ceil(len(mapping_ids) * 0.1))
    if len(sampled_ids) < minimum:
        raise ValueError(f"need at least {minimum} sampled ids (use --full-review to require all)")
    items = [candidates[mapping_id] for mapping_id in mapping_ids]
    now = created_at or _now()
    digest = _manifest_hash(items)
    batch_id = "BATCH-" + hashlib.sha256((digest + now + reviewer).encode("utf-8")).hexdigest()[:16]
    record = {
        "batch_id": batch_id,
        "decision": "accept",
        "reviewer": reviewer.strip(),
        "reviewer_kind": reviewer_kind,
        "reason": reason.strip(),
        "mapping_ids": list(mapping_ids),
        "sampled_ids": list(sampled_ids),
        "sample_rate": len(sampled_ids) / len(mapping_ids),
        "full_review": bool(full_review),
        "manifest_hash": digest,
        "created_at": now,
        "promoted": False,
    }
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    return record


def promotable_batches(path=DEFAULT_BATCHES):
    candidates = {item["mapping_id"]: item for item in load_all()}
    result = []
    for batch in read_batches(path):
        if batch.get("reviewer_kind") != "human" or batch.get("decision") != "accept":
            continue
        ids = batch.get("mapping_ids", [])
        if not ids or any(mapping_id not in candidates for mapping_id in ids):
            continue
        if _manifest_hash([candidates[mapping_id] for mapping_id in ids]) != batch.get("manifest_hash"):
            continue
        result.append(batch)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    create_p = sub.add_parser("create")
    create_p.add_argument("--ids", nargs="+", required=True)
    create_p.add_argument("--sample", nargs="+", required=True)
    create_p.add_argument("--reviewer", required=True)
    create_p.add_argument("--reason", required=True)
    create_p.add_argument("--reviewer-kind", choices=("human", "ai_assisted"), default="human")
    create_p.add_argument("--full-review", action="store_true")
    create_p.add_argument("--path", type=Path, default=DEFAULT_BATCHES)
    list_p = sub.add_parser("list")
    list_p.add_argument("--path", type=Path, default=DEFAULT_BATCHES)
    args = parser.parse_args(argv)
    try:
        if args.command == "create":
            result = create_batch(args.ids, args.sample, args.reviewer, args.reason,
                                  args.reviewer_kind, args.full_review, args.path)
        else:
            result = {"batches": read_batches(args.path), "promotable_batches": promotable_batches(args.path)}
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
