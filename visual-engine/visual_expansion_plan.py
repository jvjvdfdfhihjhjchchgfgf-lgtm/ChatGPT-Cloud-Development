"""Plan the 300 / 1,000 / 10,000 formal visual-asset milestones.

Counts are approximate CKU-domain bridges, not an automatic promotion or a
claim that every visual domain is covered by public CKU.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

from cku_visual import load_all
from external_public_sources import load_assets as load_external_assets
from formal_visual_assets import load as load_formal

ROOT = Path(__file__).resolve().parent
DEFAULT_OUT = ROOT / "data" / "cku-public" / "visual_expansion_plan.json"
MILESTONE_PER_DOMAIN = {"300": 15, "1000": 50, "10000": 500}
CKU_TO_VISUAL = {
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


def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _domain_code(asset):
    parts = asset.get("source_asset_id", "").split("-")
    return parts[1] if len(parts) > 1 else "UNKNOWN"


def plan(formal_path=None, output=DEFAULT_OUT):
    formal = load_formal(formal_path) if formal_path else load_formal()
    formal_mapping_ids = {item["mapping_id"] for item in formal}
    candidates = [
        item for item in load_all()
        if item.get("review_status") == "pending_review"
        and item["mapping_id"] not in formal_mapping_ids
    ]
    taxonomy = json.loads((ROOT / "research" / "taxonomy.json").read_text(encoding="utf-8"))
    visual_domains = [item["domain"] for item in taxonomy]

    by_cku = {}
    for item in formal:
        code = _domain_code(item)
        entry = by_cku.setdefault(code, {"formal": 0, "pending": 0})
        entry["formal"] += 1
    for item in candidates:
        code = _domain_code(item)
        entry = by_cku.setdefault(code, {"formal": 0, "pending": 0})
        entry["pending"] += 1
    for code, entry in by_cku.items():
        entry["pipeline"] = entry["formal"] + entry["pending"]
        entry["approx_visual_domains"] = CKU_TO_VISUAL.get(code, [])

    external_domains = {item["asset_id"]: item["primary_domain"] for item in load_external_assets()}
    direct_formal = {}
    direct_pending = {}
    for item in formal:
        domain = external_domains.get(item["source_asset_id"])
        if domain:
            direct_formal[domain] = direct_formal.get(domain, 0) + 1
    for item in candidates:
        domain = external_domains.get(item["source_asset_id"])
        if domain:
            direct_pending[domain] = direct_pending.get(domain, 0) + 1

    visual = {}
    for name in visual_domains:
        formal_approx = sum(
            by_cku.get(code, {}).get("formal", 0)
            for code, names in CKU_TO_VISUAL.items() if name in names
        ) + direct_formal.get(name, 0)
        pending_approx = sum(
            by_cku.get(code, {}).get("pending", 0)
            for code, names in CKU_TO_VISUAL.items() if name in names
        ) + direct_pending.get(name, 0)
        visual[name] = {
            "formal_approx": formal_approx,
            "pending_approx": pending_approx,
            "pipeline_approx": formal_approx + pending_approx,
            "target_300": MILESTONE_PER_DOMAIN["300"],
            "target_1000": MILESTONE_PER_DOMAIN["1000"],
            "target_10000": MILESTONE_PER_DOMAIN["10000"],
        }
    covered = [name for name in visual_domains if visual[name]["pipeline_approx"] > 0]
    missing = [name for name in visual_domains if name not in covered]
    result = {
        "schema_version": 1,
        "generated_at": _now(),
        "formal_visual_assets": len(formal),
        "pending_candidates": len(candidates),
        "pipeline_total": len(formal) + len(candidates),
        "milestone_per_visual_domain": MILESTONE_PER_DOMAIN,
        "by_cku_domain": dict(sorted(by_cku.items())),
        "by_external_visual_domain": {
            name: {"formal": direct_formal.get(name, 0), "pending": direct_pending.get(name, 0)}
            for name in sorted(set(direct_formal) | set(direct_pending))
        },
        "by_visual_domain": visual,
        "covered_visual_domains": covered,
        "missing_visual_domains": missing,
        "blocked_needs_public_sources": missing,
        "notice": "Approximate bridge from CKU source domains to 20 visual domains. Pending candidates are not formal assets; missing domains need new public, license-compatible sources before any formal promotion.",
    }
    if output:
        output = Path(output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    try:
        result = plan(output=args.output)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
