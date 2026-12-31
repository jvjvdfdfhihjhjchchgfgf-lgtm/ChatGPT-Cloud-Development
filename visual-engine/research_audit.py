"""Auditable inventory of assets, research references, taxonomy and quality gaps.

Counts are descriptive. A citation URL or caller-supplied status is not proof that
an assertion was independently verified or approved by a qualified reviewer.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from asset_quality import audit_assets
from complete_assets import audit as complete_asset_audit
from dimension_registry import load_dimensions
from source_registry import audit_references, load_research_reference_records, load_sources

ROOT = Path(__file__).resolve().parent
ASSET_FILES = ("seed.json", "domain-seeds.json", "creative_seeds_115.json")
QUALITY_FIELDS = (
    "definition", "visual_description", "dimension_tags", "related_assets",
    "source_refs", "quality_status", "aliases", "usage_scenarios",
)
APPROVED_STATUSES = {"approved", "verified", "accepted"}


def _read(root, relative, default=None):
    path = root / relative
    if not path.exists():
        if default is not None:
            return default
        raise ValueError(f"missing audit input: {relative}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid audit input {relative}: {exc}") from exc


def _normalized_name(value):
    return re.sub(r"[^\w\u4e00-\u9fff]", "", value.casefold())


def audit(root=ROOT):
    """Return reproducible counts without promoting candidates to verified data."""
    root = Path(root)
    assets = []
    for filename in ASSET_FILES:
        for record in _read(root, f"assets/{filename}", default=[]):
            if not isinstance(record, dict):
                raise ValueError(f"invalid asset record in assets/{filename}")
            assets.append(record)

    if not assets:
        raise ValueError("no asset records found")

    ids = defaultdict(list)
    names = defaultdict(list)
    statuses = Counter()
    field_counts = Counter()
    domains = Counter()
    direct_source_count = 0
    approved = 0
    for asset in assets:
        asset_id = asset.get("asset_id", "")
        name = asset.get("name", "")
        ids[asset_id].append(name)
        if isinstance(name, str) and name.strip():
            names[_normalized_name(name)].append({"asset_id": asset_id, "name": name})
        domain = asset.get("domain")
        if isinstance(domain, str) and domain:
            domains[domain] += 1
        status_values = [asset.get(k) for k in ("quality_status", "review_status", "research_status")]
        explicit_statuses = [x for x in status_values if isinstance(x, str) and x.strip()]
        statuses.update(explicit_statuses or ["status_unspecified"])
        approved += int(any(x.casefold() in APPROVED_STATUSES for x in explicit_statuses))
        for field in QUALITY_FIELDS:
            field_counts[field] += int(bool(asset.get(field)))
        direct_source_count += int(bool(asset.get("source_refs") or asset.get("source_url") or asset.get("url")))

    duplicate_ids = {key: values for key, values in ids.items() if not key or len(values) > 1}
    duplicate_names = [group for group in names.values() if len(group) > 1]
    source_notes = _read(root, "research/source-notes.json", default=[])
    enrichment = _read(root, "research/enrichment.json", default=[])
    research_cards = _read(root, "research/deep-research.json", default=[])
    taxonomy = _read(root, "research/taxonomy.json", default=[])
    mapping = _read(root, "research/asset-categories.json", default={})

    taxonomy_domains = {d.get("domain") for d in taxonomy if isinstance(d, dict)}
    category_ids = {
        c.get("category_id")
        for d in taxonomy if isinstance(d, dict)
        for c in d.get("categories", []) if isinstance(c, dict)
    }
    asset_ids = {a.get("asset_id") for a in assets}
    source_asset_ids = {
        note.get("asset_id") for note in source_notes
        if isinstance(note, dict) and note.get("asset_id") in asset_ids
    }
    urls = set()
    for item in [*source_notes, *enrichment, *research_cards]:
        if isinstance(item, dict):
            url = item.get("url") or item.get("source")
            if isinstance(url, str) and url.startswith(("http://", "https://")):
                urls.add(url)
    mapped = {asset_id for asset_id in asset_ids if asset_id in mapping and mapping[asset_id] in category_ids}
    sources = load_sources(root)
    source_links = audit_references(assets, sources)
    research_source_links = audit_references(load_research_reference_records(root), sources)
    quality = audit_assets(assets, sources)
    dimensions = load_dimensions(root) if (root / "research" / "dimensions.json").exists() else ()

    # Keep the original three top-level counters as a backwards-compatible API.
    legacy = {
        "research_cards": len(research_cards),
        "distinct_source_urls": len({c.get("source") for c in research_cards if isinstance(c, dict) and c.get("source")}),
        "research_domains": sorted({c.get("domain") for c in research_cards if isinstance(c, dict) and c.get("domain")}),
        "seed_assets": len(assets),
        "seed_assets_with_notes": len(source_asset_ids),
        "notice": "研究卡与种子资产分别计数；来源存在不等于独立核验或人工审核。",
    }
    return {
        **legacy,
        "audit_schema_version": 1,
        "assets": {
            "records": len(assets),
            "unique_ids": len({key for key in ids if key}),
            "duplicate_or_missing_id_groups": duplicate_ids,
            "unique_normalized_names": len(names),
            "duplicate_name_groups": duplicate_names,
            "approved_or_verified_records": approved,
            "status_counts": dict(sorted(statuses.items())),
            "domain_count": len(domains),
            "by_domain": dict(sorted(domains.items())),
            "quality_field_counts": {field: field_counts[field] for field in QUALITY_FIELDS},
            "direct_source_reference_records": direct_source_count,
        },
        "taxonomy": {
            "domain_nodes": len(taxonomy_domains),
            "category_nodes": len(category_ids),
            "mapped_assets": len(mapped),
            "unmapped_asset_ids": sorted(asset_ids - mapped),
        },
        "dimension_registry": {
            "dimension_count": len(dimensions),
            "dimension_ids": [item.dimension_id for item in dimensions],
            "lexical_cue_dimensions": sum(bool(item.lexical_cues) for item in dimensions),
            "weights_calibrated": False,
        },
        "research_references": {
            "source_note_rows": len(source_notes),
            "source_note_asset_ids": sorted(source_asset_ids),
            "enrichment_cards": len(enrichment),
            "deep_research_cards": len(research_cards),
            "distinct_urls_across_research_files": len(urls),
            "url_verification_performed": False,
            "human_review_verification_performed": False,
        },
        "source_registry": {
            "registered_sources": len(sources),
            "asset_source_reference_count": source_links["source_reference_count"],
            "assets_without_source_refs": source_links["assets_without_source_refs"],
            "unresolved_asset_source_ids": source_links["unresolved_source_ids"],
            "research_records": research_source_links["asset_records"],
            "research_source_reference_count": research_source_links["source_reference_count"],
            "research_records_without_source_refs": research_source_links["assets_without_source_refs"],
            "unresolved_research_source_ids": research_source_links["unresolved_source_ids"],
            "caller_declared_asset_source_status_counts": source_links["linked_source_status_counts"],
            "caller_declared_research_source_status_counts": research_source_links["linked_source_status_counts"],
        },
        "formal_asset_quality_gate": {
            "schema_valid_records": quality["schema_valid_records"],
            "ready_for_curator_review_records": quality["ready_for_curator_review_records"],
            "promotion_count": quality["promotion_count"],
            "finding_counts": quality["finding_counts"],
            "notice": "Legacy-seed migration gate only; complete Asset v1 records are counted separately under complete_visual_assets.",
        },
        "complete_visual_assets": complete_asset_audit(root),
        "limitations": [
            "Counts describe repository records; they do not prove factual correctness or independent review.",
            "Name normalization detects only normalized-name collisions; it does not merge or delete records.",
            "Lexical visual features and taxonomy mappings do not establish semantic quality or domain completeness.",
            "No external URL availability check was performed by this offline-safe audit.",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
