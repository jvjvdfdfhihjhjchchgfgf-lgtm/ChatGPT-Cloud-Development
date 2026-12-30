"""Local Source registry and asset-reference audit; no network access is made."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from domain_schema import ModelError, Source

ROOT = Path(__file__).resolve().parent
SOURCE_FILE = "research/sources.json"


def load_sources(root=ROOT):
    path = Path(root) / SOURCE_FILE
    if not path.exists():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid {SOURCE_FILE}: {exc}") from exc
    if not isinstance(raw, list):
        raise ValueError(f"{SOURCE_FILE}: expected JSON array")
    result = []
    seen = set()
    for index, item in enumerate(raw):
        try:
            source = Source.from_dict(item)
        except ModelError as exc:
            raise ValueError(f"{SOURCE_FILE}[{index}]: {exc}") from exc
        if source.source_id in seen:
            raise ValueError(f"{SOURCE_FILE}[{index}]: duplicate source_id {source.source_id}")
        seen.add(source.source_id)
        result.append(source)
    return result


def audit_references(assets, sources):
    """Report registry link coverage; caller-declared states remain unverified claims."""
    index = {}
    for source in sources:
        item = source if isinstance(source, Source) else Source.from_dict(source)
        if item.source_id in index:
            raise ValueError(f"duplicate source_id: {item.source_id}")
        index[item.source_id] = item

    records = []
    dangling = Counter()
    linked_statuses = Counter()
    refs_total = 0
    legacy_without_refs = 0
    for item in assets:
        if hasattr(item, "asset_id") and hasattr(item, "source_refs"):
            asset_id, refs = item.asset_id, item.source_refs
        elif isinstance(item, dict):
            asset_id, refs = item.get("asset_id"), item.get("source_refs", [])
        else:
            raise ValueError("asset records must be formal Asset objects or JSON objects")
        if not isinstance(refs, list) or any(not isinstance(ref, str) or not ref for ref in refs):
            raise ValueError(f"asset {asset_id}: source_refs must be a list of non-empty IDs")
        if not refs:
            legacy_without_refs += 1
        unresolved = sorted({ref for ref in refs if ref not in index})
        refs_total += len(refs)
        dangling.update(unresolved)
        statuses = {ref: index[ref].verification_status for ref in refs if ref in index}
        linked_statuses.update(statuses.values())
        records.append({
            "asset_id": asset_id,
            "source_ref_ids": refs,
            "resolved_source_ref_ids": sorted(statuses),
            "unresolved_source_ref_ids": unresolved,
            "caller_declared_source_statuses": statuses,
        })
    return {
        "asset_records": len(records),
        "registered_sources": len(index),
        "source_reference_count": refs_total,
        "assets_without_source_refs": legacy_without_refs,
        "unresolved_reference_count": sum(dangling.values()),
        "unresolved_source_ids": sorted(dangling),
        "linked_source_status_counts": dict(sorted(linked_statuses.items())),
        "records": records,
        "notice": "Registry links and verification_status are caller-declared metadata. This audit makes no network request and does not verify claims or reviewer identity.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="visual-engine project root")
    args = parser.parse_args(argv)
    try:
        sources = load_sources(args.root)
        raw_assets = []
        for name in ("seed.json", "domain-seeds.json", "creative_seeds_115.json"):
            path = args.root / "assets" / name
            if path.exists():
                raw_assets.extend(json.loads(path.read_text(encoding="utf-8")))
        result = audit_references(raw_assets, sources)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
