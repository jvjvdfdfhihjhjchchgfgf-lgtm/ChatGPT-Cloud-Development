"""Deterministic research lookup and cross-domain concept sketches."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def catalog(root=ROOT):
    from core import load_assets
    assets = load_assets(root / "assets")
    read = lambda name: json.loads((root / "research" / name).read_text(encoding="utf-8"))
    mapping = read("asset-categories.json")
    notes = read("source-notes.json")
    categories = {c["category_id"]: c["name"] for d in read("taxonomy.json") for c in d["categories"]}
    result = []
    for a in assets:
        cid = mapping[a["asset_id"]]
        result.append({**a, "category_id": cid, "category_name": categories[cid],
                       "source_notes": [n for n in notes if n["asset_id"] == a["asset_id"]]})
    return sorted(result, key=lambda a: a["asset_id"])


def layer_catalog(layer="complete_asset"):
    """Return engine-shaped records from the unified catalog layer."""
    from asset_catalog import engine_records
    return engine_records(layer)


def lookup(records, query="", domain=None, sourced=False):
    """Substring search over searchable fields; source notes are not proof of review."""
    q = query.casefold().strip()
    return [a for a in records if
            (not domain or a["domain"] == domain) and
            (not sourced or a["source_notes"]) and
            (not q or q in " ".join([a["asset_id"], a["name"], a["domain"],
             a["category_name"], *a["visual_features"], *a.get("creative_applications", [])]).casefold())]


def compose(records, first, second):
    """Produce a transparent two-asset sketch, not a verified scientific claim."""
    index = {a["asset_id"]: a for a in records}
    if first not in index or second not in index:
        raise ValueError("unknown asset id")
    a, b = index[first], index[second]
    if a["domain"] == b["domain"]:
        raise ValueError("choose assets from different domains")
    return {
        "type": "creative_sketch",
        "title": a["name"] + " × " + b["name"],
        "inputs": [{"asset_id": x["asset_id"], "domain": x["domain"],
                    "features": x["visual_features"], "source_notes": x["source_notes"],
                    "review_status": x.get("review_status", "未评审")} for x in (a, b)],
        "direction": f"以{a['name']}的{a['visual_features'][0]}为主体结构，"
                     f"以{b['name']}的{b['visual_features'][0]}为表面或空间语言。",
        "boundary": "创意组合草案；不是科学事实或已验证的成品提示词，需人工评审。"
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--query", default="")
    p.add_argument("--domain")
    p.add_argument("--sourced", action="store_true")
    p.add_argument("--compose", nargs=2, metavar=("ASSET_A", "ASSET_B"))
    args = p.parse_args()
    records = catalog()
    try:
        result = compose(records, *args.compose) if args.compose else lookup(records, args.query, args.domain, args.sourced)
    except ValueError as e:
        p.error(str(e))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
