"""Freeze human-accepted visual mappings and upgrade them into complete Assets.

The 1,000 rows in data/cku-public/visual_assets.jsonl are the accepted mapping
layer: 400 full-review baseline mappings plus the 400 external_wave2 and 200
cku_wave3 mappings accepted by sampled risk-based human batches. This module
keeps that layer untouched, freezes its inputs with SHA-256 hashes, and
materializes a separate versioned layer of strict domain_schema.Asset records.
Enrichment fields are labelled as rule-derived; mapping-level human acceptance
is never relabelled as complete-asset review.
"""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
import re
from typing import Any

from cku_visual_batch import _manifest_hash
from dimension_registry import load_dimensions
from domain_schema import Asset
from source_registry import load_sources

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data" / "complete-assets"
DEFAULT_OUTPUT = DATA_DIR / "visual_assets_v1.jsonl"
DEFAULT_MANIFEST = DATA_DIR / "manifest.json"
DEFAULT_BASELINE = DATA_DIR / "mapping_baseline.json"

MAPPING_FILE = ROOT / "data" / "cku-public" / "visual_assets.jsonl"
BATCH_FILE = ROOT / "data" / "cku-public" / "visual_batch_decisions.jsonl"
CANDIDATE_FILES = (
    ROOT / "data" / "cku-public" / "visual_candidates.jsonl",
    ROOT / "data" / "cku-public" / "visual_candidates_auto.jsonl",
    ROOT / "data" / "cku-public" / "visual_candidates_expansion.jsonl",
    ROOT / "data" / "public-external" / "visual_candidates_external.jsonl",
    ROOT / "data" / "public-external" / "visual_candidates_external_wave2.jsonl",
    ROOT / "data" / "cku-public" / "visual_candidates_expansion_wave3.jsonl",
)
EXTERNAL_ASSETS = ROOT / "data" / "public-external" / "assets.jsonl"
EXTERNAL_WAVE2_ASSETS = ROOT / "data" / "public-external" / "assets_wave2.jsonl"
KNOWLEDGE_FILE = ROOT / "data" / "cku-public" / "knowledge_assets.public.jsonl.gz"
SOURCES_FILE = ROOT / "research" / "sources.json"
TAXONOMY_FILE = ROOT / "research" / "taxonomy.json"
DIMENSIONS_FILE = ROOT / "research" / "dimensions.json"

TARGET_TOTAL = 10_000
MILESTONE_1000 = 1_000
EXPECTED_MAPPING_COUNT = 1_000
ENRICHMENT_CONFIDENCE = 0.6
ENRICHMENT_NOTICE = (
    "完整资产升级字段（来源定义补全、视觉域规则分配、用法/组合规则、研究字段）"
    "为确定性规则派生，未单独经过人工审核；人工接受范围仅为映射批次清单覆盖的字段。"
)

DOMAIN_CODES = {
    "BIO": "生物与生命科学", "MED": "医学与人体科学", "CHM": "化学与分子科学",
    "MAT": "材料科学与工程", "OPT": "光学与色彩科学", "JWL": "珠宝与首饰艺术",
    "MFG": "制造科学与工业技术", "PSY": "心理学与行为科学", "SOC": "社会与文化科学",
    "PHI": "哲学与逻辑", "GIS": "地理与空间信息科学", "LIB": "图书馆与信息科学",
}

# Ordered title-keyword rules. These are retrieval aids for the project's 20
# visual domains, not a claim that one source discipline equals one visual domain.
EXACT_TITLE_DOMAINS = {
    "bacteria": "仿生学",
    "cyanobacteria": "仿生学",
    "agkistrodon": "仿生学",
    "pantoea": "仿生学",
    "methylobacterium": "仿生学",
    "alouatta caraya": "仿生学",
    "endospore-forming bacteria": "仿生学",
    "biomineralization": "仿生学",
    "mating preference, animal": "仿生学",
}
KEYWORD_RULES = (
    ("珠宝金工", ("jewelry", "gemstone", "beryl", "emerald", "fluorite", "hematite")),
    ("高级时装", ("cotton fiber", "wool fiber", "silk", "fibroin", "textile", "fashion", "garment")),
    ("植物形态", ("hibiscus", "plant", "horticulture", "hydroponics", "crop production",
                  "bagasse", "edible", "botanical", "flower", "phragmoplast")),
    ("海洋科学", ("seychelles", "ocean", "marine", "seafloor", "coral")),
    ("世界神话", ("mythology", "legendary creature", "religion", "religious", "alchemy",
                  "ceremonial", "qi")),
    ("电影摄影", ("imaging", "laser speckle", "photoplethysmography", "fluorescence recovery",
                  "visual acuity", "night vision", "mesopic vision", "color vision", "entoptic",
                  "eye movement", "bone conduction", "camera", "cinematograph", "film")),
    ("生成艺术", ("neural networks", "video game", "generative", "algorithm", "fractal")),
    ("材料科学", ("aluminium oxide", "barium titanate", "gallium arsenide", "nanoparticle",
                  "nanoshell", "nanowire", "magnetite", "metal-organic framework",
                  "mineral fibers", "polymer", "ceramic", "glass", "alloy")),
    ("地质矿物", ("feldspar", "calcium sulfate", "hydroxyapatite", "brass", "copper",
                  "chromium", "germanium", "iron", "aluminium", "aluminum", "mineral",
                  "quartz", "geolog")),
)
SOURCE_DEFAULT_DOMAINS = {
    "BIO": "微观生物", "MED": "微观生物", "CHM": "材料科学", "MAT": "地质矿物",
    "OPT": "材料科学", "JWL": "珠宝金工", "MFG": "工业设计", "PSY": "哲学意识",
    "SOC": "艺术史", "PHI": "哲学意识", "GIS": "地质矿物", "LIB": "艺术史",
}
DIMENSION_DOMAIN_NOTICE = (
    "Rule-based retrieval domain assignment for the project's 20 visual domains; "
    "it is not exhaustive classification or independent verification."
)
REVIEWED_FIELDS = ["visual_features", "dimension_tags", "prompt", "negative_prompt"]
ENRICHMENT_FIELDS = [
    "research", "domain", "usage_scenarios", "combination_rules", "definition_expansion",
    "physical_properties", "aesthetic_properties",
]


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _relative(path: Path, root: Path) -> str:
    try:
        return Path(path).resolve().relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return str(path)


def _read_jsonl(path: Path) -> list[dict]:
    path = Path(path)
    rows = []
    if not path.exists():
        return rows
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSONL {path}:{number}: {exc}") from exc
    return rows


def _file_info(path: Path, root: Path) -> dict:
    return {
        "path": _relative(path, root),
        "sha256": _sha256(path),
        "bytes": Path(path).stat().st_size,
    }


def _paths(root: Path) -> dict[str, Path]:
    root = Path(root)
    return {
        "mapping": root / "data" / "cku-public" / "visual_assets.jsonl",
        "batches": root / "data" / "cku-public" / "visual_batch_decisions.jsonl",
        "candidates": [
            root / "data" / "cku-public" / "visual_candidates.jsonl",
            root / "data" / "cku-public" / "visual_candidates_auto.jsonl",
            root / "data" / "cku-public" / "visual_candidates_expansion.jsonl",
            root / "data" / "public-external" / "visual_candidates_external.jsonl",
            root / "data" / "public-external" / "visual_candidates_external_wave2.jsonl",
            root / "data" / "cku-public" / "visual_candidates_expansion_wave3.jsonl",
        ],
        "external_assets": root / "data" / "public-external" / "assets.jsonl",
        "external_assets_wave2": root / "data" / "public-external" / "assets_wave2.jsonl",
        "knowledge": root / "data" / "cku-public" / "knowledge_assets.public.jsonl.gz",
        "sources": root / "research" / "sources.json",
        "taxonomy": root / "research" / "taxonomy.json",
        "dimensions": root / "research" / "dimensions.json",
        "baseline": root / "data" / "complete-assets" / "mapping_baseline.json",
        "output": root / "data" / "complete-assets" / "visual_assets_v1.jsonl",
        "manifest": root / "data" / "complete-assets" / "manifest.json",
    }


def load_mappings(root: Path = ROOT) -> list[dict]:
    rows = _read_jsonl(_paths(root)["mapping"])
    ids = [row.get("mapping_id") for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate mapping_id in visual_assets.jsonl")
    if any(not row.get("visual_asset_id") for row in rows):
        raise ValueError("visual mapping missing visual_asset_id")
    return rows


def load_candidates(root: Path = ROOT) -> dict[str, dict]:
    result: dict[str, dict] = {}
    for path in _paths(root)["candidates"]:
        for row in _read_jsonl(path):
            mapping_id = row.get("mapping_id")
            if not mapping_id:
                raise ValueError(f"candidate without mapping_id in {path}")
            if mapping_id in result:
                raise ValueError(f"duplicate candidate mapping_id: {mapping_id}")
            result[mapping_id] = row
    return result


def load_external_assets(root: Path = ROOT) -> dict[str, dict]:
    result: dict[str, dict] = {}
    for key in ("external_assets", "external_assets_wave2"):
        for row in _read_jsonl(_paths(root)[key]):
            asset_id = row.get("asset_id")
            if not asset_id:
                raise ValueError(f"external asset without asset_id in {_paths(root)[key]}")
            if asset_id in result:
                raise ValueError(f"duplicate external asset_id: {asset_id}")
            result[asset_id] = row
    return result


@lru_cache(maxsize=2)
def _knowledge_index_cached(path: str, mtime: float) -> dict[str, dict]:
    rows: dict[str, dict] = {}
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                item = json.loads(line)
                rows[item["asset_id"]] = item
    return rows


def load_knowledge(root: Path = ROOT) -> dict[str, dict]:
    path = _paths(root)["knowledge"]
    if not path.exists():
        return {}
    return _knowledge_index_cached(str(path), path.stat().st_mtime)


def load_batch_records(root: Path = ROOT) -> dict[str, dict]:
    return {row["batch_id"]: row for row in _read_jsonl(_paths(root)["batches"])}


def _source_map(root: Path) -> dict[str, Any]:
    return {item.source_id: item for item in load_sources(root)}


def _taxonomy_domains(root: Path) -> list[str]:
    raw = json.loads(_paths(root)["taxonomy"].read_text(encoding="utf-8"))
    return [item["domain"] for item in raw]


def _matching_keyword(keyword: str, text: str) -> bool:
    pattern = r"(?<![a-z0-9])" + re.escape(keyword) + r"(?:s|es)?(?![a-z0-9])"
    return re.search(pattern, text) is not None


def assign_visual_domain(mapping: dict, external: dict | None, taxonomy: list[str]) -> tuple[str, dict]:
    """Return (visual_domain, domain_assignment) using deterministic rules."""
    if external is not None and external.get("primary_domain") in taxonomy:
        return external["primary_domain"], {
            "method": "external_source_domain",
            "rule": "external_assets.primary_domain",
            "source_domain_code": ",".join(mapping.get("source_ids", [])),
            "notice": DIMENSION_DOMAIN_NOTICE,
        }
    source_id = mapping.get("source_asset_id", "")
    code = source_id.split("-")[1] if source_id.startswith("CKU-") and "-" in source_id else "UNKNOWN"
    title = (mapping.get("title") or "").casefold().strip()
    if title in EXACT_TITLE_DOMAINS and EXACT_TITLE_DOMAINS[title] in taxonomy:
        return EXACT_TITLE_DOMAINS[title], {
            "method": "cku_visual_domain_rule",
            "rule": f"exact_title:{title}",
            "source_domain_code": code,
            "notice": DIMENSION_DOMAIN_NOTICE,
        }
    for domain, keywords in KEYWORD_RULES:
        if domain not in taxonomy:
            continue
        for keyword in keywords:
            if _matching_keyword(keyword, title):
                return domain, {
                    "method": "cku_visual_domain_rule",
                    "rule": f"keyword:{keyword}",
                    "source_domain_code": code,
                    "notice": DIMENSION_DOMAIN_NOTICE,
                }
    domain = SOURCE_DEFAULT_DOMAINS.get(code)
    if domain not in taxonomy:
        raise ValueError(f"cannot assign visual domain for {mapping.get('visual_asset_id')} ({source_id})")
    return domain, {
        "method": "cku_visual_domain_rule",
        "rule": f"source_default:{code}",
        "source_domain_code": code,
        "notice": DIMENSION_DOMAIN_NOTICE,
    }


def _baseline_payload(root: Path) -> dict:
    paths = _paths(root)
    mappings = load_mappings(root)
    candidates = load_candidates(root)
    batches = load_batch_records(root)
    sources = _source_map(root)
    external = load_external_assets(root)
    files = {}
    for key, path in (
        ("mapping", paths["mapping"]), ("batches", paths["batches"]),
        ("external_assets", paths["external_assets"]),
        ("external_assets_wave2", paths["external_assets_wave2"]),
        ("knowledge", paths["knowledge"]),
        ("sources", paths["sources"]), ("taxonomy", paths["taxonomy"]),
        ("dimensions", paths["dimensions"]),
    ):
        if not path.exists():
            raise ValueError(f"baseline input missing: {path}")
        files[key] = _file_info(path, root)
    for index, path in enumerate(paths["candidates"]):
        if not path.exists():
            raise ValueError(f"baseline candidate input missing: {path}")
        files[f"candidates_{index}"] = _file_info(path, root)
    digest_source = json.dumps(
        {key: value["sha256"] for key, value in sorted(files.items())},
        sort_keys=True, separators=(",", ":"),
    )
    baseline_id = "MAPBASE-" + hashlib.sha256(digest_source.encode("utf-8")).hexdigest()[:16]
    batch_summary = []
    for batch in sorted(batches.values(), key=lambda row: row["batch_id"]):
        batch_summary.append({
            "batch_id": batch["batch_id"],
            "mapping_count": len(batch.get("mapping_ids", [])),
            "reviewer": batch.get("reviewer"),
            "reviewer_kind": batch.get("reviewer_kind"),
            "sample_rate": batch.get("sample_rate"),
            "full_review": batch.get("full_review"),
            "manifest_hash": batch.get("manifest_hash"),
        })
    return {
        "schema_version": 1,
        "baseline_version": 2,
        "baseline_id": baseline_id,
        "description": (
            "Frozen input layer for upgrading 1,000 human-accepted visual mappings "
            "(400 full-review baseline + 400 external_wave2 + 200 cku_wave3) into "
            "complete Asset v1 records."
        ),
        "expected_mapping_count": len(mappings),
        "counts": {
            "mappings": len(mappings),
            "candidates": len(candidates),
            "external_assets": len(external),
            "sources": len(sources),
            "batches": len(batches),
        },
        "files": files,
        "batches": batch_summary,
        "notice": "Hashes freeze the mapping layer; changing any input requires an explicit baseline refresh.",
    }


def create_baseline_manifest(root: Path = ROOT, force: bool = False) -> dict:
    root = Path(root)
    target = _paths(root)["baseline"]
    payload = _baseline_payload(root)
    if target.exists() and not force:
        existing = json.loads(target.read_text(encoding="utf-8"))
        if existing.get("baseline_id") != payload["baseline_id"] or existing.get("files") != payload["files"]:
            raise ValueError("mapping baseline drift detected; rerun baseline --force after reviewing changes")
        return existing
    if target.exists():
        try:
            superseded = json.loads(target.read_text(encoding="utf-8")).get("baseline_id")
        except (OSError, json.JSONDecodeError):
            superseded = None
        if superseded:
            payload["supersedes_baseline_id"] = superseded
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return payload


def verify_baseline(root: Path = ROOT) -> dict:
    root = Path(root)
    target = _paths(root)["baseline"]
    if not target.exists():
        raise ValueError("mapping baseline manifest missing; run `python complete_assets.py baseline` first")
    manifest = json.loads(target.read_text(encoding="utf-8"))
    current = _baseline_payload(root)
    if manifest.get("baseline_id") != current["baseline_id"] or manifest.get("files") != current["files"]:
        changed = sorted(
            key for key, value in current["files"].items()
            if manifest.get("files", {}).get(key, {}).get("sha256") != value["sha256"]
        )
        raise ValueError("mapping baseline drift detected in: " + ", ".join(changed or ["baseline_id"]))
    if manifest.get("expected_mapping_count") != EXPECTED_MAPPING_COUNT:
        raise ValueError(f"baseline expected {EXPECTED_MAPPING_COUNT} mappings, got {manifest.get('expected_mapping_count')}")
    return manifest


def _definition_for(mapping: dict, knowledge: dict | None, external: dict | None) -> tuple[str, str]:
    mapping_definition = (mapping.get("definition") or "").strip()
    if knowledge is not None:
        public_definition = (knowledge.get("definition_zh") or knowledge.get("definition_en") or "").strip()
        if public_definition:
            return public_definition, "source_documented_public_definition"
    if external is not None:
        public_definition = (external.get("definition_en") or external.get("definition_zh") or "").strip()
        if public_definition:
            return public_definition, "source_documented_public_definition"
    if mapping_definition:
        return mapping_definition, "identifier_only_no_definition_in_selected_public_metadata"
    raise ValueError(f"no definition available for {mapping.get('visual_asset_id')}")


def _review_record(mapping: dict, batch: dict | None) -> dict:
    if batch is None:
        raise ValueError(f"no human batch record for {mapping.get('mapping_id')}")
    if batch.get("reviewer_kind") != "human" or batch.get("decision") != "accept":
        raise ValueError(f"batch {batch.get('batch_id')} is not a human accept decision")
    if mapping.get("mapping_id") not in batch.get("mapping_ids", []):
        raise ValueError(f"mapping {mapping.get('mapping_id')} not listed in batch {batch.get('batch_id')}")
    return {
        "review_scope": "visual_mapping",
        "mapping_review_status": "human_accepted",
        "reviewer": batch.get("reviewer", ""),
        "reviewer_kind": batch.get("reviewer_kind", ""),
        "decision_id": mapping.get("decision_id", batch.get("batch_id", "")),
        "batch_id": batch.get("batch_id", ""),
        "full_review": bool(batch.get("full_review")),
        "sample_rate": float(batch.get("sample_rate", 0.0)),
        "manifest_hash": batch.get("manifest_hash", ""),
        "reviewed_fields": list(REVIEWED_FIELDS),
        "enrichment_review_status": "not_human_reviewed",
        "enrichment_fields": list(ENRICHMENT_FIELDS),
        "accepted_at": batch.get("created_at") or mapping.get("created_at") or _now(),
        "notice": (
            "Human acceptance applies to the mapping payload covered by the batch manifest. "
            "Upgraded research/domain/usage fields are rule-derived and not individually human-reviewed."
        ),
    }


def upgrade_mapping(mapping: dict, candidate: dict, knowledge: dict | None, external: dict | None,
                    batch: dict | None, sources: dict[str, Any], taxonomy: list[str],
                    dimension_ids: set[str]) -> dict:
    if candidate is None:
        raise ValueError(f"no candidate metadata for mapping {mapping.get('mapping_id')}")
    source_refs = list(mapping.get("source_ids", []))
    unknown_sources = sorted(set(source_refs) - set(sources))
    if unknown_sources:
        raise ValueError(f"{mapping.get('visual_asset_id')} has unresolved source_refs: {unknown_sources}")
    dimension_tags = list(mapping.get("dimension_tags", []))
    unknown_dims = sorted(set(dimension_tags) - dimension_ids)
    if unknown_dims:
        raise ValueError(f"{mapping.get('visual_asset_id')} has unknown dimension tags: {unknown_dims}")
    if not dimension_tags:
        raise ValueError(f"{mapping.get('visual_asset_id')} has no dimension tags")
    visual_features = list(mapping.get("visual_features", []))
    if not visual_features:
        raise ValueError(f"{mapping.get('visual_asset_id')} has no visual features")
    if candidate.get("visual_feature_origin") != "design_derivation":
        raise ValueError(f"{mapping.get('mapping_id')} must keep visual_feature_origin=design_derivation")
    domain, domain_assignment = assign_visual_domain(mapping, external, taxonomy)
    definition, fact_status = _definition_for(mapping, knowledge, external)
    title = mapping.get("title", "").strip()
    if not title:
        raise ValueError(f"{mapping.get('visual_asset_id')} has no title")
    visual_language = (candidate.get("visual_language") or "").strip()
    prompt = (mapping.get("prompt") or "").strip()
    negative_prompt = (mapping.get("negative_prompt") or "").strip()
    visual_description = visual_language or "；".join(visual_features)
    if not visual_description:
        raise ValueError(f"{mapping.get('visual_asset_id')} has no visual description")
    structural_rule = (candidate.get("structural_rule") or "").strip()
    usage_scenarios = [item for item in candidate.get("visual_use_domains", []) if isinstance(item, str) and item.strip()]
    if not usage_scenarios:
        usage_scenarios = [domain]
    combination_rules = []
    if structural_rule:
        combination_rules.append(structural_rule)
    combination_rules.append("跨域转译时保留主体可识别结构与已人工接受的视觉特征，不宣称事实等价。")
    incompatibilities = [f"避免：{negative_prompt}"] if negative_prompt else []
    aliases = []
    for key in ("source_name_zh", "name_zh"):
        value = (candidate.get(key) or (external or {}).get(key) or "").strip()
        if value and value != title and value not in aliases:
            aliases.append(value)
    if knowledge is not None:
        zh_name = (knowledge.get("canonical_name_zh") or "").strip()
        if zh_name and zh_name != title and zh_name not in aliases:
            aliases.append(zh_name)
    external_meta = external or {}
    source_objects = [sources[source_id] for source_id in source_refs]
    attribution = (external_meta.get("attribution") or "").strip()
    if not attribution:
        attribution = "；".join(
            item.author_or_organization or item.title for item in source_objects
        )
    source_url = (external_meta.get("source_url") or source_objects[0].source_url_or_identifier).strip()
    license_url = (external_meta.get("license_url") or "").strip()
    source_licenses = list(mapping.get("source_licenses", []))
    if not source_licenses:
        source_licenses = [f"{source_id}:see_source_registry" for source_id in source_refs]
    source_asset_id = mapping.get("source_asset_id", "")
    if source_asset_id.startswith("CKU-") and "-" in source_asset_id:
        code = source_asset_id.split("-")[1]
        subdomain = f"{code} {DOMAIN_CODES.get(code, code)}"
    else:
        subdomain = f"{','.join(source_refs)} 外部公开来源"
    research = {
        "fact": definition,
        "fact_status": fact_status,
        "mechanism": "",
        "mechanism_status": "not_documented_in_selected_public_metadata",
        "visual_atoms": list(visual_features),
        "creative_translation": visual_language or prompt,
        "structural_rule": structural_rule,
        "limits": (
            "视觉特征与提示词为设计推演；公开来源仅支持定义或标识，不支持画面真实性或审美评价。"
            " " + ENRICHMENT_NOTICE
        ).strip(),
        "visual_feature_origin": "design_derivation",
        "source_asset_id": source_asset_id,
        "source_url": source_url,
        "source_attribution": attribution,
        "source_licenses": source_licenses,
        "domain_assignment": domain_assignment,
    }
    physical_properties = {
        "color_palette": list(candidate.get("color_palette", [])),
        "lighting": (candidate.get("lighting") or "").strip(),
        "composition": (candidate.get("composition") or "").strip(),
        "structural_rule": structural_rule,
        "source_asset_id": source_asset_id,
        "source_url": source_url,
        "attribution": attribution,
    }
    if license_url:
        physical_properties["license_url"] = license_url
    aesthetic_properties = {
        "visual_language": visual_language,
        "prompt": prompt,
        "negative_prompt": negative_prompt,
        "visual_feature_origin": "design_derivation",
    }
    payload = {
        "asset_id": mapping["visual_asset_id"],
        "canonical_name": title,
        "language": "zh",
        "domain": domain,
        "subdomain": subdomain,
        "asset_type": "visual_asset",
        "definition": definition,
        "visual_description": visual_description,
        "visual_features": visual_features,
        "dimension_tags": dimension_tags,
        "usage_scenarios": usage_scenarios,
        "combination_rules": combination_rules,
        "incompatibilities": incompatibilities,
        "related_assets": [],
        "source_refs": source_refs,
        "evidence_level": "derived",
        "confidence": ENRICHMENT_CONFIDENCE,
        "quality_status": "researched",
        "created_at": mapping["created_at"],
        "updated_at": mapping["created_at"],
        "aliases": aliases,
        "physical_properties": physical_properties,
        "aesthetic_properties": aesthetic_properties,
        "research": research,
        "review": _review_record(mapping, batch),
        "schema_version": 1,
    }
    try:
        model = Asset.from_dict(payload)
    except Exception as exc:
        raise ValueError(f"complete asset {mapping.get('visual_asset_id')} violates Asset schema: {exc}") from exc
    if model.to_dict() != payload:
        raise ValueError(f"complete asset {mapping.get('visual_asset_id')} did not round-trip through Asset")
    return payload


def build_payloads(root: Path = ROOT) -> list[dict]:
    root = Path(root)
    verify_baseline(root)
    paths = _paths(root)
    mappings = load_mappings(root)
    candidates = load_candidates(root)
    external_assets = load_external_assets(root)
    knowledge_index = load_knowledge(root)
    batches = load_batch_records(root)
    sources = _source_map(root)
    taxonomy = _taxonomy_domains(root)
    dimension_ids = {item.dimension_id for item in load_dimensions(root)}
    # Verify batch manifest hashes against the exact candidate payloads.
    for batch_id, batch in batches.items():
        if batch.get("reviewer_kind") != "human" or batch.get("decision") != "accept":
            raise ValueError(f"batch {batch_id} is not a human accept batch")
        ids = batch.get("mapping_ids", [])
        missing = [mapping_id for mapping_id in ids if mapping_id not in candidates]
        if missing:
            raise ValueError(f"batch {batch_id} references unknown candidates: {missing[:3]}")
        if _manifest_hash([candidates[mapping_id] for mapping_id in ids]) != batch.get("manifest_hash"):
            raise ValueError(f"batch {batch_id} manifest hash does not match candidate payloads")
    payloads = []
    for mapping in mappings:
        mapping_id = mapping["mapping_id"]
        candidate = candidates.get(mapping_id)
        source_asset_id = mapping.get("source_asset_id", "")
        knowledge = knowledge_index.get(source_asset_id) if source_asset_id.startswith("CKU-") else None
        external = external_assets.get(source_asset_id) if not source_asset_id.startswith("CKU-") else None
        batch = batches.get(mapping.get("decision_id"))
        payloads.append(upgrade_mapping(
            mapping, candidate, knowledge, external, batch, sources, taxonomy, dimension_ids,
        ))
    payloads.sort(key=lambda item: item["asset_id"])
    ids = [item["asset_id"] for item in payloads]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate complete asset_id")
    mapping_ids = {item["visual_asset_id"] for item in mappings}
    if set(ids) != mapping_ids:
        raise ValueError("complete assets do not cover every accepted mapping exactly once")
    if len(payloads) != EXPECTED_MAPPING_COUNT:
        raise ValueError(f"expected {EXPECTED_MAPPING_COUNT} upgraded assets, got {len(payloads)}")
    return payloads


def build(root: Path = ROOT) -> dict:
    root = Path(root)
    paths = _paths(root)
    payloads = build_payloads(root)
    paths["output"].parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(item, ensure_ascii=False, sort_keys=True) for item in payloads]
    paths["output"].write_text("\n".join(lines) + "\n", encoding="utf-8")
    baseline = verify_baseline(root)
    manifest = _manifest_for(root, payloads, baseline)
    paths["manifest"].write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def _manifest_for(root: Path, payloads: list[dict], baseline: dict) -> dict:
    paths = _paths(root)
    by_domain = Counter(item["domain"] for item in payloads)
    by_domain_method = Counter(item["research"]["domain_assignment"]["method"] for item in payloads)
    by_domain_rule_kind = Counter(
        item["research"]["domain_assignment"]["rule"].split(":", 1)[0]
        for item in payloads
    )
    by_source = Counter(source for item in payloads for source in item["source_refs"])
    taxonomy = _taxonomy_domains(root)
    return {
        "schema_version": 1,
        "dataset": "complete-visual-assets-v1",
        "generated_at": _now(),
        "release_status": "PARTIAL",
        "mapping_baseline_id": baseline["baseline_id"],
        "source_mapping_count": baseline["expected_mapping_count"],
        "complete_visual_asset_count": len(payloads),
        "target_1000": MILESTONE_1000,
        "milestone_1000_reached": len(payloads) >= MILESTONE_1000,
        "remaining_to_1000": max(0, MILESTONE_1000 - len(payloads)),
        "target_10000": TARGET_TOTAL,
        "remaining_to_10000": TARGET_TOTAL - len(payloads),
        "all_mappings_upgraded": True,
        "schema_valid_count": len(payloads),
        "output": {**_file_info(paths["output"], root), "records": len(payloads)},
        "by_domain": dict(sorted(by_domain.items())),
        "domains_covered": sorted(by_domain),
        "domains_missing": [domain for domain in taxonomy if domain not in by_domain],
        "by_source_ref": dict(sorted(by_source.items())),
        "by_domain_method": dict(sorted(by_domain_method.items())),
        "by_domain_rule_kind": dict(sorted(by_domain_rule_kind.items())),
        "by_evidence_level": dict(sorted(Counter(item["evidence_level"] for item in payloads).items())),
        "by_quality_status": dict(sorted(Counter(item["quality_status"] for item in payloads).items())),
        "by_review_scope": dict(sorted(Counter(item["review"]["review_scope"] for item in payloads).items())),
        "review": {
            "mapping_human_accepted": sum(
                1 for item in payloads
                if item["review"]["mapping_review_status"] == "human_accepted"
                and item["review"]["reviewer_kind"] == "human"
            ),
            "enrichment_human_reviewed": sum(
                1 for item in payloads
                if item["review"]["enrichment_review_status"] == "human_reviewed"
            ),
            "enrichment_review_status": "not_human_reviewed",
            "notice": "Mapping-level human acceptance is preserved in review; upgraded enrichment is rule-derived.",
        },
        "research": {
            "visual_feature_origin": "design_derivation",
            "fact_status_counts": dict(sorted(Counter(item["research"]["fact_status"] for item in payloads).items())),
            "mechanism_status_counts": dict(sorted(Counter(item["research"]["mechanism_status"] for item in payloads).items())),
            "with_mechanism": sum(bool(item["research"]["mechanism"]) for item in payloads),
            "with_visual_atoms": sum(bool(item["research"]["visual_atoms"]) for item in payloads),
            "with_creative_translation": sum(bool(item["research"]["creative_translation"]) for item in payloads),
            "with_limits": sum(bool(item["research"]["limits"]) for item in payloads),
            "notice": "Research facts come from selected public metadata; mechanisms are not documented in those rows, so they remain empty with explicit status.",
        },
        "limitations": [
            f"These {len(payloads)} complete assets are upgraded from human-accepted mapping batches "
            "(400 full-review baseline + 400 external_wave2 + 200 cku_wave3 sampled risk-based acceptance); "
            "their enrichment fields are rule-derived and not independently human-reviewed.",
            "Visual features are design derivations, not independent scientific verification.",
            "Visual-domain assignment for CKU rows is a deterministic retrieval rule, not an expert taxonomy decision; "
            "cku_wave3 rule-approximate domains and 19 placeholder S04 source facts were explicitly accepted as risks by the human reviewer.",
            "10,000 target is unmet; 1,000 complete assets remain PARTIAL and 9,000 short.",
        ],
    }


def load_complete_assets(path: Path = DEFAULT_OUTPUT) -> list[dict]:
    path = Path(path)
    if not path.exists():
        raise ValueError(f"complete asset layer missing: {path}; run `python complete_assets.py build`")
    rows = _read_jsonl(path)
    ids = set()
    for index, item in enumerate(rows, 1):
        try:
            model = Asset.from_dict(item)
        except Exception as exc:
            raise ValueError(f"complete asset line {index} violates Asset schema: {exc}") from exc
        if model.to_dict() != item:
            raise ValueError(f"complete asset line {index} did not round-trip through Asset")
        if item["asset_id"] in ids:
            raise ValueError(f"duplicate complete asset_id: {item['asset_id']}")
        ids.add(item["asset_id"])
    return rows


def _legacy_rows(root: Path) -> list[dict]:
    from legacy_migration import load_migrated
    path = Path(root) / "data" / "legacy-migration" / "legacy_assets_v1.jsonl"
    if not path.exists():
        return []
    try:
        return load_migrated(path)
    except (ValueError, OSError, json.JSONDecodeError):
        return []


def audit(root: Path = ROOT, path: Path | None = None) -> dict:
    root = Path(root)
    path = Path(path or _paths(root)["output"])
    if not path.exists():
        return {
            "complete_visual_assets": 0,
            "target_10000": TARGET_TOTAL,
            "remaining_to_10000": TARGET_TOTAL,
            "release_status": "PARTIAL",
            "notice": "complete asset layer not built",
        }
    rows = load_complete_assets(path)
    legacy_rows = _legacy_rows(root)
    total = len(rows) + len(legacy_rows)
    taxonomy = _taxonomy_domains(root) if _paths(root)["taxonomy"].exists() else []
    by_domain = Counter(item["domain"] for item in rows)
    sources = _source_map(root) if _paths(root)["sources"].exists() else {}
    unresolved = sorted({source for item in rows for source in item["source_refs"] if source not in sources})
    dimension_ids = {item.dimension_id for item in load_dimensions(root)} if _paths(root)["dimensions"].exists() else set()
    unknown_dimensions = sorted({tag for item in rows for tag in item["dimension_tags"] if tag not in dimension_ids})
    known_domains = set(taxonomy)
    records = rows + legacy_rows
    by_domain = Counter(item["domain"] for item in records)
    by_origin = {
        "mapping_upgraded": len(rows),
        "legacy_migrated": len(legacy_rows),
    }
    return {
        "complete_visual_assets": len(records),
        "schema_valid_count": len(records),
        "target_1000": MILESTONE_1000,
        "milestone_1000_reached": len(records) >= MILESTONE_1000,
        "remaining_to_1000": max(0, MILESTONE_1000 - len(records)),
        "target_10000": TARGET_TOTAL,
        "remaining_to_10000": TARGET_TOTAL - len(records),
        "release_status": "PARTIAL",
        "by_origin": by_origin,
        "domains_covered": sorted(by_domain),
        "domains_missing": [domain for domain in taxonomy if domain not in by_domain],
        "by_domain": dict(sorted(by_domain.items())),
        "by_subdomain": dict(sorted(Counter(item.get("subdomain") or "未分类" for item in records).items())),
        "by_source_ref": dict(sorted(Counter(source for item in records for source in item["source_refs"]).items())),
        "by_domain_method": dict(sorted(Counter(
            item.get("research", {}).get("domain_assignment", {}).get("method", "missing") for item in records
        ).items())),
        "by_evidence_level": dict(sorted(Counter(item["evidence_level"] for item in records).items())),
        "by_quality_status": dict(sorted(Counter(item["quality_status"] for item in records).items())),
        "by_domain_rule_kind": dict(sorted(Counter(
            item.get("research", {}).get("domain_assignment", {}).get("rule", "missing").split(":", 1)[0]
            for item in records
        ).items())),
        "research_fields": {
            "with_fact": sum(bool(item.get("research", {}).get("fact")) for item in records),
            "with_mechanism": sum(bool(item.get("research", {}).get("mechanism")) for item in records),
            "with_visual_atoms": sum(bool(item.get("research", {}).get("visual_atoms")) for item in records),
            "with_creative_translation": sum(bool(item.get("research", {}).get("creative_translation")) for item in records),
            "with_limits": sum(bool(item.get("research", {}).get("limits")) for item in records),
            "fact_status_counts": dict(sorted(Counter(
                item.get("research", {}).get("fact_status", "missing") for item in records
            ).items())),
        },
        "review": {
            "mapping_human_accepted": sum(
                1 for item in rows
                if item.get("review", {}).get("mapping_review_status") == "human_accepted"
                and item.get("review", {}).get("reviewer_kind") == "human"
            ),
            "legacy_migrated": len(legacy_rows),
            "legacy_migration_review_scope": "legacy_seed_migration",
            "enrichment_human_reviewed": sum(
                1 for item in records
                if item.get("review", {}).get("enrichment_review_status") == "human_reviewed"
            ),
            "notice": "Human acceptance covers the mapping batch manifest; legacy migration is rule-derived; enrichment is not human-reviewed.",
        },
        "unresolved_source_refs": sorted({source for item in records for source in item["source_refs"] if source not in sources}),
        "unknown_dimension_tags": sorted({tag for item in records for tag in item["dimension_tags"] if tag not in dimension_ids}),
        "unknown_domains": sorted(set(by_domain) - known_domains) if known_domains else [],
        "notice": "Complete Asset v1 layer counts only; legacy seeds, research atoms, knowledge assets and unreviewed candidates are separate layers.",
    }


def show_complete(asset_id: str, path: Path = DEFAULT_OUTPUT) -> dict:
    for item in load_complete_assets(path):
        if item["asset_id"] == asset_id:
            return item
    raise ValueError("unknown complete asset_id")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    baseline_p = sub.add_parser("baseline", help="freeze mapping-layer inputs")
    baseline_p.add_argument("--force", action="store_true")
    sub.add_parser("build", help="materialize complete Asset v1 layer from frozen mappings")
    audit_p = sub.add_parser("audit")
    audit_p.add_argument("--path", type=Path, default=DEFAULT_OUTPUT)
    sub.add_parser("verify-baseline")
    show_p = sub.add_parser("show")
    show_p.add_argument("asset_id")
    args = parser.parse_args(argv)
    try:
        if args.command == "baseline":
            result = create_baseline_manifest(force=args.force)
        elif args.command == "build":
            result = build()
        elif args.command == "audit":
            result = audit(path=args.path)
        elif args.command == "verify-baseline":
            result = verify_baseline()
        else:
            result = show_complete(args.asset_id)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
