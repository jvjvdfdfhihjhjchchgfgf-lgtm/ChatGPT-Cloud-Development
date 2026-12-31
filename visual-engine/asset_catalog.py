"""Unified read-only catalog over the project's existing asset layers.

This does not replace the original Asset Engine or the strict Asset schema. It
normalizes the data that already exists into one queryable catalog so legacy
seeds, source-documented research cards and promoted visual mappings can be
counted and searched without conflating their evidence levels.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path
from typing import Any

from complete_assets import TARGET_TOTAL, load_complete_assets
from core import load_assets

ROOT = Path(__file__).resolve().parent
ASSETS_DIR = ROOT / "assets"
COMPLETE_ASSETS = ROOT / "data" / "complete-assets" / "visual_assets_v1.jsonl"
LAYERS = ("complete_asset", "legacy_seed", "research_atom", "visual_mapping")
RESEARCH_FILES = (
    ROOT / "research" / "deep-research.json",
    ROOT / "research" / "expansion.json",
    ROOT / "research" / "enrichment.json",
)
FORMAL_VISUAL_ASSETS = ROOT / "data" / "cku-public" / "visual_assets.jsonl"
EXTERNAL_ASSETS = ROOT / "data" / "public-external" / "assets.jsonl"
EXTERNAL_WAVE2_ASSETS = ROOT / "data" / "public-external" / "assets_wave2.jsonl"
DEFAULT_DB = ROOT / "build" / "asset-catalog.sqlite"

# Approximate bridge from CKU source-domain codes to the project's 20 visual
# domains. This is a retrieval aid, not a claim that one source domain equals
# exactly one visual domain.
CKU_DOMAIN_BRIDGE = {
    "BIO": "微观生物",
    "MED": "微观生物",
    "CHM": "材料科学",
    "MAT": "材料科学",
    "OPT": "电影摄影",
    "JWL": "珠宝金工",
    "MFG": "工业设计",
    "PSY": "哲学意识",
    "SOC": "世界神话",
    "PHI": "哲学意识",
    "GIS": "地质矿物",
    "LIB": "艺术史",
}


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSONL {path}:{line_number}: {exc}") from exc
    return rows


def _as_list(value: Any) -> list:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _external_domain_map() -> dict[str, str]:
    result = {}
    for path in (EXTERNAL_ASSETS, EXTERNAL_WAVE2_ASSETS):
        for row in _read_jsonl(path):
            if row.get("asset_id") and row.get("primary_domain"):
                result[row["asset_id"]] = row["primary_domain"]
    return result


def _infer_visual_domain(source_asset_id: str, external_domains: dict[str, str]) -> tuple[str, str]:
    if source_asset_id in external_domains:
        return external_domains[source_asset_id], "external_source_domain"
    parts = (source_asset_id or "").split("-")
    if len(parts) >= 2 and parts[0] == "CKU":
        code = parts[1]
        return CKU_DOMAIN_BRIDGE.get(code, "未映射领域"), "cku_domain_bridge"
    return "未映射领域", "unknown"


def _legacy_complete_records() -> list[dict]:
    path = ROOT / "data" / "legacy-migration" / "legacy_assets_v1.jsonl"
    if not path.exists():
        return []
    from legacy_migration import load_migrated
    try:
        return load_migrated(path)
    except (ValueError, OSError):
        return []


def _adapt_complete_asset(asset: dict) -> dict:
    research = asset.get("research") or {}
    review = asset.get("review") or {}
    aesthetic = asset.get("aesthetic_properties") or {}
    return {
        "catalog_id": f"asset:{asset['asset_id']}",
        "asset_layer": "complete_asset",
        "asset_id": asset["asset_id"],
        "name": asset["canonical_name"],
        "domain": asset["domain"],
        "category": "完整视觉资产 v1",
        "status": asset["quality_status"],
        "evidence_level": asset["evidence_level"],
        "source_refs": _as_list(asset.get("source_refs")),
        "source_type": "complete_asset",
        "subdomain": asset.get("subdomain") or "",
        "visual_features": _as_list(asset.get("visual_features")),
        "dimension_tags": _as_list(asset.get("dimension_tags")),
        "roles": [],
        "applications": _as_list(asset.get("usage_scenarios")),
        "prompt": aesthetic.get("prompt", ""),
        "negative_prompt": aesthetic.get("negative_prompt", ""),
        "reviewer": review.get("reviewer", ""),
        "decision_id": review.get("decision_id", ""),
        "research": research,
        "review": review,
        "payload": asset,
    }


def load_complete_asset_layer(path: Path = COMPLETE_ASSETS) -> list[dict]:
    """Adapt strict complete Asset v1 records into the unified read model."""
    rows = [_adapt_complete_asset(asset) for asset in load_complete_assets(path)]
    rows.extend(_adapt_complete_asset(asset) for asset in _legacy_complete_records())
    return rows


def load_legacy_seeds() -> list[dict]:
    rows = []
    for asset in load_assets(ASSETS_DIR):
        source_type = asset.get("source_type", "unknown")
        evidence = "original_design" if source_type == "original_design_concept" else "unverified_seed"
        rows.append({
            "catalog_id": f"legacy:{asset['asset_id']}",
            "asset_layer": "legacy_seed",
            "asset_id": asset["asset_id"],
            "name": asset.get("name", asset["asset_id"]),
            "domain": asset.get("domain", "未分类"),
            "category": asset.get("category", ""),
            "status": asset.get("research_status") or asset.get("review_status") or source_type,
            "evidence_level": evidence,
            "source_refs": _as_list(asset.get("source_refs")),
            "source_type": source_type,
            "visual_features": _as_list(asset.get("visual_features")),
            "dimension_tags": _as_list(asset.get("dimension_tags")),
            "roles": _as_list(asset.get("roles")),
            "applications": _as_list(asset.get("creative_applications") or asset.get("usage")),
            "prompt": "",
            "research": {},
            "payload": asset,
        })
    return rows


def load_research_atoms() -> list[dict]:
    rows = []
    for path in RESEARCH_FILES:
        for card in _read_json(path, []):
            card_id = card.get("id") or card.get("asset")
            if not card_id:
                continue
            source_refs = _as_list(card.get("source_refs"))
            source = card.get("source")
            if source and source not in source_refs:
                source_refs = [*source_refs, source]
            rows.append({
                "catalog_id": f"research:{card_id}",
                "asset_layer": "research_atom",
                "asset_id": card_id,
                "name": card.get("name", card_id),
                "domain": card.get("domain", "未分类"),
                "category": "来源研究卡 / 视觉原子",
                "status": card.get("evidence_status", "source_documented"),
                "evidence_level": "source_documented",
                "source_refs": source_refs,
                "source_type": "research_card",
                "visual_features": _as_list(card.get("atoms")),
                "dimension_tags": [],
                "roles": [],
                "applications": [card["translation"]] if card.get("translation") else [],
                "prompt": "",
                "research": {
                    "fact": card.get("fact", ""),
                    "mechanism": card.get("mechanism", ""),
                    "atoms": _as_list(card.get("atoms")),
                    "translation": card.get("translation", ""),
                    "limit": card.get("limit", ""),
                    "source": source or "",
                    "linked_asset_id": card.get("asset", ""),
                },
                "payload": card,
            })
    return rows


def load_visual_mappings() -> list[dict]:
    external_domains = _external_domain_map()
    rows = []
    for item in _read_jsonl(FORMAL_VISUAL_ASSETS):
        source_asset_id = item.get("source_asset_id", "")
        domain, domain_method = _infer_visual_domain(source_asset_id, external_domains)
        provenance = item.get("provenance") or {}
        rows.append({
            "catalog_id": f"mapping:{item['visual_asset_id']}",
            "asset_layer": "visual_mapping",
            "asset_id": item["visual_asset_id"],
            "mapping_id": item.get("mapping_id", ""),
            "name": item.get("title", item["visual_asset_id"]),
            "domain": domain,
            "category": "CKU/外部来源视觉映射",
            "status": item.get("review_status", ""),
            "evidence_level": provenance.get("visual_feature_origin", "design_derivation"),
            "source_refs": _as_list(item.get("source_ids")),
            "source_type": "public_knowledge_mapping",
            "source_asset_id": source_asset_id,
            "domain_mapping_method": domain_method,
            "visual_features": _as_list(item.get("visual_features")),
            "dimension_tags": _as_list(item.get("dimension_tags")),
            "roles": [],
            "applications": [],
            "prompt": item.get("prompt", ""),
            "negative_prompt": item.get("negative_prompt", ""),
            "reviewer": item.get("reviewer", ""),
            "decision_id": item.get("decision_id", ""),
            "research": {
                "source_fact": item.get("definition", ""),
                "limitations": provenance.get("limitations", ""),
                "visual_feature_origin": provenance.get("visual_feature_origin", ""),
            },
            "payload": item,
        })
    return rows


def load_catalog(layers: set[str] | None = None) -> list[dict]:
    loaders = {
        "complete_asset": load_complete_asset_layer,
        "legacy_seed": load_legacy_seeds,
        "research_atom": load_research_atoms,
        "visual_mapping": load_visual_mappings,
    }
    selected = set(layers) if layers else set(loaders)
    unknown = selected - set(loaders)
    if unknown:
        raise ValueError("unknown asset layer: " + ", ".join(sorted(unknown)))
    rows = []
    for layer in LAYERS:
        if layer in selected:
            rows.extend(loaders[layer]())
    ids = [row["catalog_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate catalog_id across asset layers")
    return sorted(rows, key=lambda row: row["catalog_id"])


def engine_records(layer: str = "complete_asset", records: list[dict] | None = None) -> list[dict]:
    """Return records shaped for asset_engine/director/concept_search."""
    if layer not in LAYERS:
        raise ValueError("unknown asset layer: " + layer)
    rows = (
        load_catalog({layer}) if records is None
        else [row for row in records if row["asset_layer"] == layer]
    )
    result = []
    for row in rows:
        research = row.get("research") or {}
        review = row.get("review") or {}
        notes = []
        for source_ref in row["source_refs"]:
            notes.append({
                "source_id": source_ref,
                "source_url": research.get("source_url", ""),
                "source_attribution": research.get("source_attribution", ""),
            })
        result.append({
            **row["payload"],
            "asset_id": row["asset_id"],
            "name": row["name"],
            "domain": row["domain"],
            "category_name": row["category"],
            "source_type": row["source_type"],
            "visual_features": row["visual_features"],
            "creative_applications": row["applications"],
            "research_status": row["status"],
            "review_status": review.get("mapping_review_status", row["status"]),
            "source_notes": notes,
            "catalog_id": row["catalog_id"],
            "asset_layer": row["asset_layer"],
            "evidence_level": row["evidence_level"],
        })
    return sorted(result, key=lambda item: item["asset_id"])


def stats(records: list[dict] | None = None) -> dict:
    records = load_catalog() if records is None else records
    by_layer = Counter(row["asset_layer"] for row in records)
    by_domain = Counter(row["domain"] for row in records)
    by_status = Counter(row["status"] for row in records)
    by_evidence = Counter(row["evidence_level"] for row in records)
    by_source = Counter(source for row in records for source in row["source_refs"])
    complete_records = [row for row in records if row["asset_layer"] == "complete_asset"]
    complete_by_domain = Counter(row["domain"] for row in complete_records)
    return {
        "catalog_records": len(records),
        "by_layer": dict(sorted(by_layer.items())),
        "complete_visual_assets": len(complete_records),
        "complete_by_domain": dict(sorted(complete_by_domain.items())),
        "target_10000": TARGET_TOTAL,
        "remaining_to_10000": TARGET_TOTAL - len(complete_records),
        "release_status": "PARTIAL",
        "by_domain": dict(sorted(by_domain.items())),
        "by_status": dict(sorted(by_status.items())),
        "by_evidence_level": dict(sorted(by_evidence.items())),
        "by_source_ref": dict(sorted(by_source.items())),
        "records_with_source_refs": sum(bool(row["source_refs"]) for row in records),
        "records_with_visual_features": sum(bool(row["visual_features"]) for row in records),
        "records_with_dimension_tags": sum(bool(row["dimension_tags"]) for row in records),
        "records_with_roles": sum(bool(row["roles"]) for row in records),
        "records_with_prompt": sum(bool(row["prompt"]) for row in records),
        "unique_source_assets": len({row.get("source_asset_id") or row["asset_id"] for row in records}),
        "notice": "Unified read model. Only the complete_asset layer counts toward the 10,000 complete visual-asset target; legacy seeds, research atoms, visual mappings and knowledge assets are separate layers.",
    }


def search(query: str = "", layer: str | None = None, domain: str | None = None,
           limit: int = 50, records: list[dict] | None = None) -> dict:
    if type(limit) is not int or not 1 <= limit <= 500:
        raise ValueError("limit must be 1..500")
    rows = load_catalog() if records is None else records
    q = (query or "").casefold()
    results = []
    for row in rows:
        if layer and row["asset_layer"] != layer:
            continue
        if domain and row["domain"] != domain:
            continue
        if q:
            haystack = " ".join([
                row["catalog_id"], row["asset_id"], row["name"], row["domain"], row["category"],
                row["status"], row["evidence_level"], *row["source_refs"], *row["visual_features"],
                *row["dimension_tags"], *row["roles"], *row["applications"], row["prompt"],
            ]).casefold()
            if q not in haystack:
                continue
        results.append(row)
    return {"query": query, "layer": layer, "domain": domain, "count": len(results),
            "items": results[:limit]}


def show(catalog_id: str, records: list[dict] | None = None) -> dict:
    rows = load_catalog() if records is None else records
    for row in rows:
        if row["catalog_id"] == catalog_id:
            return row
    raise ValueError("unknown catalog_id")


def _search_text(row: dict) -> str:
    return " ".join(str(value) for value in [
        row["catalog_id"], row["asset_id"], row["name"], row["domain"], row["category"],
        row["status"], row["evidence_level"], *row["source_refs"], *row["visual_features"],
        *row["dimension_tags"], *row["roles"], *row["applications"], row["prompt"],
    ]).casefold()


def build_sqlite(path: Path = DEFAULT_DB, records: list[dict] | None = None) -> Path:
    records = load_catalog() if records is None else records
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db:
        db.execute("DROP TABLE IF EXISTS catalog_assets")
        db.execute("DROP TABLE IF EXISTS catalog_fts")
        db.execute("""
            CREATE TABLE catalog_assets (
                catalog_id TEXT PRIMARY KEY, asset_layer TEXT NOT NULL,
                asset_id TEXT NOT NULL, name TEXT NOT NULL, domain TEXT NOT NULL,
                status TEXT NOT NULL, evidence_level TEXT NOT NULL,
                payload TEXT NOT NULL, search_text TEXT NOT NULL
            )
        """)
        db.executemany(
            "INSERT INTO catalog_assets VALUES (?,?,?,?,?,?,?,?,?)",
            [(row["catalog_id"], row["asset_layer"], row["asset_id"], row["name"], row["domain"],
              row["status"], row["evidence_level"], json.dumps(row, ensure_ascii=False), _search_text(row))
             for row in records],
        )
        try:
            db.execute("CREATE VIRTUAL TABLE catalog_fts USING fts5(catalog_id UNINDEXED, search_text, tokenize='trigram')")
            db.executemany("INSERT INTO catalog_fts VALUES (?,?)",
                           [(row["catalog_id"], _search_text(row)) for row in records])
        except sqlite3.OperationalError:
            pass
        db.commit()
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("stats")
    search_p = sub.add_parser("search")
    search_p.add_argument("query", nargs="?", default="")
    search_p.add_argument("--layer", choices=LAYERS)
    search_p.add_argument("--domain")
    search_p.add_argument("--limit", type=int, default=50)
    show_p = sub.add_parser("show")
    show_p.add_argument("catalog_id")
    build_p = sub.add_parser("build-db")
    build_p.add_argument("--output", type=Path, default=DEFAULT_DB)
    args = parser.parse_args(argv)
    try:
        if args.command == "stats":
            result = stats()
        elif args.command == "search":
            result = search(args.query, args.layer, args.domain, args.limit)
        elif args.command == "show":
            result = show(args.catalog_id)
        else:
            result = {"built": str(build_sqlite(args.output))}
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
