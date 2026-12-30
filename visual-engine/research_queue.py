"""Identify taxonomy categories with no catalog asset; produce research tasks.

Queue entries are research targets, never counted as assets or evidence.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AXES = ("definition", "visual_features", "source_evidence", "dimensions", "applications")


def load_inputs(root=ROOT):
    root = Path(root)
    taxonomy = json.loads((root / "research" / "taxonomy.json").read_text(encoding="utf-8"))
    mapping = json.loads((root / "research" / "asset-categories.json").read_text(encoding="utf-8"))
    if not isinstance(taxonomy, list) or not isinstance(mapping, dict):
        raise ValueError("invalid taxonomy or category mapping")
    return taxonomy, mapping


def build_queue(root=ROOT):
    taxonomy, mapping = load_inputs(root)
    counts = Counter(mapping.values())
    entries = []
    for domain in taxonomy:
        if not isinstance(domain, dict):
            raise ValueError("invalid taxonomy domain")
        for category in domain.get("categories", []):
            count = counts.get(category["category_id"], 0)
            if count > 0:
                continue
            entries.append({
                "domain_id": domain["domain_id"],
                "domain": domain["domain"],
                "category_id": category["category_id"],
                "category": category["name"],
                "current_asset_count": count,
                "priority": "P2",
                "research_axes": list(AXES),
                "required_evidence": "A verified source row and explicit visual features before any Asset can leave candidate status.",
                "status": "queued",
                "counts_as_asset": False,
            })
    return {
        "queue_schema_version": 1,
        "generated_from": ["research/taxonomy.json", "research/asset-categories.json"],
        "total_categories": sum(len(domain.get("categories", [])) for domain in taxonomy),
        "covered_categories": sum(1 for _, count in counts.items() if count > 0),
        "empty_category_count": len(entries),
        "queue": entries,
        "notice": "A queue item is not a visual asset. Do not count these entries toward the formal asset total.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = build_queue()
        if args.output:
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
