"""Query and audit the human-accepted formal visual assets."""
import argparse
from collections import Counter
import json
from pathlib import Path

from external_public_sources import load_assets as load_external_assets

ROOT = Path(__file__).resolve().parent
DEFAULT_PATH = ROOT / "data" / "cku-public" / "visual_assets.jsonl"
REQUIRED = (
    "visual_asset_id", "mapping_id", "title", "source_asset_id", "source_ids",
    "source_licenses", "definition", "visual_features", "dimension_tags", "prompt",
    "negative_prompt", "quality_status", "review_status", "reviewer", "decision_id",
)
DOMAIN_CODES = {
    "BIO": "生物与生命科学", "MED": "医学与人体科学", "CHM": "化学与分子科学",
    "MAT": "材料科学与工程", "OPT": "光学与色彩科学", "JWL": "珠宝与首饰艺术",
    "MFG": "制造科学与工业技术", "PSY": "心理学与行为科学", "SOC": "社会与文化科学",
    "PHI": "哲学与逻辑", "GIS": "地理与空间信息科学",
    "S06": "NASA Images API", "S07": "Cleveland Museum of Art Open Access",
    "S09": "OpenAlex",
}
# Approximate bridge from CKU source domains to the project's 20 visual domains.
VISUAL_DOMAIN_BRIDGE = {
    "BIO": ["微观生物", "植物形态", "仿生学"],
    "MED": ["微观生物"],
    "CHM": ["材料科学"],
    "MAT": ["材料科学"],
    "OPT": ["材料科学", "电影摄影"],
    "JWL": ["珠宝金工"],
    "MFG": ["工业设计"],
    "PSY": ["哲学意识"],
    "SOC": ["世界神话", "艺术史"],
    "PHI": ["哲学意识"],
    "GIS": ["地质矿物"],
    "LIB": ["艺术史"],
}


def load(path=DEFAULT_PATH):
    path = Path(path)
    rows = []
    with path.open(encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid formal visual asset line {number}: {exc}") from exc
            missing = [key for key in REQUIRED if key not in item]
            if missing:
                raise ValueError(f"formal visual asset {number} missing: {', '.join(missing)}")
            rows.append(item)
    ids = [item["visual_asset_id"] for item in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate visual_asset_id")
    return rows


def _domain_code(asset):
    parts = asset.get("source_asset_id", "").split("-")
    return parts[1] if len(parts) > 1 else "UNKNOWN"


def stats(path=DEFAULT_PATH):
    rows = load(path)
    by_domain = Counter(_domain_code(item) for item in rows)
    by_source = Counter(source for item in rows for source in item.get("source_ids", []))
    by_quality = Counter(item["quality_status"] for item in rows)
    by_review = Counter(item["review_status"] for item in rows)
    by_reviewer = Counter(item["reviewer"] for item in rows)
    dimension_coverage = sorted({tag for item in rows for tag in item.get("dimension_tags", [])})
    external_domains = {item["asset_id"]: item["primary_domain"] for item in load_external_assets()}
    by_external = Counter(
        external_domains[item["source_asset_id"]]
        for item in rows if item["source_asset_id"] in external_domains
    )
    return {
        "formal_visual_assets": len(rows),
        "by_cku_domain": dict(sorted(by_domain.items())),
        "by_cku_domain_name": {code: DOMAIN_CODES.get(code, code) for code in sorted(by_domain)},
        "by_external_visual_domain": dict(sorted(by_external.items())),
        "by_source": dict(sorted(by_source.items())),
        "by_quality_status": dict(sorted(by_quality.items())),
        "by_review_status": dict(sorted(by_review.items())),
        "by_reviewer": dict(sorted(by_reviewer.items())),
        "dimension_coverage": dimension_coverage,
        "unique_source_assets": len({item["source_asset_id"] for item in rows}),
        "unique_mappings": len({item["mapping_id"] for item in rows}),
    }


def search(query="", domain=None, limit=50, path=DEFAULT_PATH):
    if type(limit) is not int or not 1 <= limit <= 500:
        raise ValueError("limit must be 1..500")
    rows = load(path)
    q = (query or "").casefold()
    results = []
    for item in rows:
        if domain and _domain_code(item) != domain:
            continue
        text = " ".join([
            item["visual_asset_id"], item["mapping_id"], item["title"], item["source_asset_id"],
            item["definition"], item["prompt"], *item.get("visual_features", []),
            *item.get("dimension_tags", []),
        ]).casefold()
        if q and q not in text:
            continue
        results.append(item)
    return {"query": query, "domain": domain, "count": len(results), "items": results[:limit]}


def show(visual_asset_id, path=DEFAULT_PATH):
    for item in load(path):
        if item["visual_asset_id"] == visual_asset_id:
            return item
    raise ValueError("unknown visual_asset_id")


def audit(path=DEFAULT_PATH, output=None):
    rows = load(path)
    result = stats(path)
    taxonomy = json.loads((ROOT / "research" / "taxonomy.json").read_text(encoding="utf-8"))
    visual_domains = [domain["domain"] for domain in taxonomy]
    covered_set = {name for code in result["by_cku_domain"] for name in VISUAL_DOMAIN_BRIDGE.get(code, [])}
    covered_set.update(result["by_external_visual_domain"])
    covered = sorted(covered_set)
    missing = [name for name in visual_domains if name not in covered]
    source_counts = Counter(item["source_asset_id"] for item in rows)
    duplicates = {key: count for key, count in source_counts.items() if count > 1}
    prompts = [item["prompt"] for item in rows]
    result.update({
        "approx_visual_domains_covered": covered,
        "approx_visual_domains_missing": missing,
        "duplicate_source_asset_ids": duplicates,
        "unique_prompts": len(set(prompts)),
        "average_prompt_chars": round(sum(len(prompt) for prompt in prompts) / len(prompts), 1),
        "formal_assets_with_sources": sum(bool(item["source_ids"]) for item in rows),
        "formal_assets_with_36_dimension_tags": sum(bool(item["dimension_tags"]) for item in rows),
        "notice": "Domain bridge is approximate. CKU-domain and external visual-domain mappings are both included; visual features are design derivations, not independent scientific verification.",
    })
    if output:
        output = Path(output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    stats_p = sub.add_parser("stats")
    stats_p.add_argument("--path", type=Path, default=DEFAULT_PATH)
    search_p = sub.add_parser("search")
    search_p.add_argument("query", nargs="?", default="")
    search_p.add_argument("--domain")
    search_p.add_argument("--limit", type=int, default=50)
    search_p.add_argument("--path", type=Path, default=DEFAULT_PATH)
    show_p = sub.add_parser("show")
    show_p.add_argument("visual_asset_id")
    show_p.add_argument("--path", type=Path, default=DEFAULT_PATH)
    audit_p = sub.add_parser("audit")
    audit_p.add_argument("--path", type=Path, default=DEFAULT_PATH)
    audit_p.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "stats":
            result = stats(args.path)
        elif args.command == "search":
            result = search(args.query, args.domain, args.limit, args.path)
        elif args.command == "show":
            result = show(args.visual_asset_id, args.path)
        else:
            result = audit(args.path, args.output)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
