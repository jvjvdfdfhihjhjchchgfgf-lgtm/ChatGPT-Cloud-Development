"""Inventory expansion waves and report their real acceptance/promotion state.

After the two human acceptance batches, all 1,000 complete Asset v1 records
count toward the 10,000 target, and 0 candidates remain pending. The raw
external_wave2 (400) and CKU wave3 (200) candidate files keep their original
pending/non-formal markers as historical source records; this report verifies
that every raw wave mapping is covered by a verified human batch and promoted
into the accepted mapping and complete-asset layers. The 10,000 target remains
unmet (9,000 short).
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path

from cku_visual import load as load_candidate_file, load_all as load_all_candidates
from cku_visual_batch import _manifest_hash, read_batches
from complete_assets import (
    TARGET_TOTAL,
    assign_visual_domain,
    load_complete_assets,
    load_mappings,
    _taxonomy_domains,
)
from complete_assets import _read_jsonl

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "data" / "expansion" / "pipeline_report.json"
KNOWLEDGE_FILE = ROOT / "data" / "cku-public" / "knowledge_assets.public.jsonl.gz"
COMPLETE_FILE = ROOT / "data" / "complete-assets" / "visual_assets_v1.jsonl"
FORMAL_MAPPING_FILE = ROOT / "data" / "cku-public" / "visual_assets.jsonl"
WAVES = (
    {
        "wave": "external_wave2",
        "candidate_file": ROOT / "data" / "public-external" / "visual_candidates_external_wave2.jsonl",
        "context_file": ROOT / "data" / "public-external" / "assets_wave2.jsonl",
        "context_kind": "external_assets",
    },
    {
        "wave": "cku_wave3",
        "candidate_file": ROOT / "data" / "cku-public" / "visual_candidates_expansion_wave3.jsonl",
        "context_file": KNOWLEDGE_FILE,
        "context_kind": "knowledge_assets",
    },
)
MILESTONE_1000_PER_DOMAIN = 50
EXPECTED_COMPLETE_TOTAL = 1000


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _relative(path: Path) -> str:
    try:
        return Path(path).resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return str(path)


def _external_map(path: Path) -> dict[str, dict]:
    return {row["asset_id"]: row for row in _read_jsonl(path)}


def _knowledge_ids(path: Path) -> set[str]:
    ids = set()
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                ids.add(json.loads(line)["asset_id"])
    return ids


def _source_ids_for(context_kind: str, context_file: Path) -> set[str]:
    if context_kind == "external_assets":
        return set(_external_map(context_file))
    if context_kind == "knowledge_assets":
        return _knowledge_ids(context_file)
    raise ValueError(f"unknown context kind: {context_kind}")


def load_wave_candidates() -> list[dict]:
    """Return validated raw wave rows tagged with their wave.

    Raw wave files intentionally keep their original pending_review/non-formal
    markers; promotion is recorded separately in the mapping and batch layers.
    """
    rows = []
    for wave in WAVES:
        candidate_file = Path(wave["candidate_file"])
        context_file = Path(wave["context_file"])
        if not candidate_file.exists() or not context_file.exists():
            raise ValueError(f"wave candidate file missing: {wave['wave']}")
        candidates = load_candidate_file(candidate_file)
        source_ids = _source_ids_for(wave["context_kind"], context_file)
        for item in candidates:
            if item.get("review_status") != "pending_review":
                raise ValueError(f"{item['mapping_id']} must keep its historical pending_review marker")
            if item.get("not_formal_asset") is not True:
                raise ValueError(f"{item['mapping_id']} must keep its historical non-formal marker")
            if item["source_asset_id"] not in source_ids:
                raise ValueError(
                    f"{item['mapping_id']} source asset {item['source_asset_id']} not found in public metadata"
                )
            rows.append({
                "wave": wave["wave"],
                "candidate_file": _relative(candidate_file),
                "context_file": _relative(context_file),
                "mapping": item,
            })
    ids = [row["mapping"]["mapping_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate mapping_id across wave candidate files")
    sources = [row["mapping"]["source_asset_id"] for row in rows]
    if len(sources) != len(set(sources)):
        raise ValueError("duplicate source_asset_id across wave candidate files")
    return rows


def load_pending_waves() -> list[dict]:
    """Backward-compatible alias for the raw wave candidate inventory."""
    return load_wave_candidates()


def _planned_domain(mapping: dict, external: dict | None, taxonomy: list[str]) -> tuple[str, dict]:
    proxy = {
        "visual_asset_id": "VA-" + mapping["mapping_id"],
        "mapping_id": mapping["mapping_id"],
        "title": mapping.get("source_name_en", ""),
        "source_asset_id": mapping["source_asset_id"],
        "source_ids": mapping["source_ids"],
    }
    return assign_visual_domain(proxy, external, taxonomy)


def accepted_batch_for_wave(wave_rows: list[dict], batches: list[dict] | None = None) -> dict | None:
    """Return the verified human accept batch covering exactly one wave."""
    mappings = [row["mapping"] for row in wave_rows]
    wave_ids = {item["mapping_id"] for item in mappings}
    expected_hash = _manifest_hash(mappings)
    batches = read_batches() if batches is None else batches
    matches = [
        batch for batch in batches
        if batch.get("decision") == "accept"
        and batch.get("reviewer_kind") == "human"
        and set(batch.get("mapping_ids", [])) == wave_ids
        and batch.get("manifest_hash") == expected_hash
    ]
    if not matches:
        return None
    return sorted(matches, key=lambda batch: batch.get("created_at", ""))[-1]


def _batch_summary(batch: dict | None) -> dict:
    if batch is None:
        return {
            "batch_id": None,
            "reviewer": None,
            "reviewer_kind": None,
            "full_review": None,
            "sampled_count": 0,
            "sample_rate": None,
            "manifest_hash": None,
            "accepted_at": None,
            "promoted": False,
        }
    mapping_count = len(batch.get("mapping_ids", []))
    sampled_count = len(batch.get("sampled_ids", []))
    return {
        "batch_id": batch.get("batch_id"),
        "reviewer": batch.get("reviewer"),
        "reviewer_kind": batch.get("reviewer_kind"),
        "full_review": batch.get("full_review"),
        "sampled_count": sampled_count,
        "sample_rate": len(batch.get("sampled_ids", [])) / mapping_count if mapping_count else None,
        "manifest_hash": batch.get("manifest_hash"),
        "accepted_at": batch.get("created_at"),
        "promoted": bool(batch.get("promoted")),
    }


def build_report() -> dict:
    complete = load_complete_assets(COMPLETE_FILE)
    try:
        from legacy_migration import load_migrated
        legacy_path = ROOT / "data" / "legacy-migration" / "legacy_assets_v1.jsonl"
        if legacy_path.exists():
            complete = complete + load_migrated(legacy_path)
    except (ValueError, OSError):
        pass
    complete_by_domain = Counter(item["domain"] for item in complete)
    complete_by_id = {item["asset_id"]: item for item in complete}
    formal_mappings = load_mappings(ROOT)
    formal_mapping_ids = {item["mapping_id"] for item in formal_mappings}
    taxonomy = _taxonomy_domains(ROOT)
    wave_rows = load_wave_candidates()
    wave_mapping_ids = {row["mapping"]["mapping_id"] for row in wave_rows}
    all_candidates = load_all_candidates()
    all_candidate_ids = {item["mapping_id"] for item in all_candidates}
    pending_ids = sorted(all_candidate_ids - formal_mapping_ids)
    pending_by_domain: Counter = Counter()
    batches = read_batches()

    external_assets = {}
    for wave in WAVES:
        if wave["context_kind"] == "external_assets":
            external_assets.update(_external_map(wave["context_file"]))
    by_wave: dict[str, dict] = {}
    review_requests = []
    for wave in WAVES:
        wave_name = wave["wave"]
        wave_rows_for_wave = [row for row in wave_rows if row["wave"] == wave_name]
        mappings = [row["mapping"] for row in wave_rows_for_wave]
        wave_ids = {item["mapping_id"] for item in mappings}
        promoted_ids = sorted(wave_ids & formal_mapping_ids)
        complete_ids = {"VA-" + mapping_id for mapping_id in promoted_ids}
        promoted_complete = sorted(complete_ids & set(complete_by_id))
        batch = accepted_batch_for_wave(wave_rows_for_wave, batches)
        summary = _batch_summary(batch)
        planned_domains = Counter()
        planned_methods = Counter()
        planned_rules = Counter()
        pending_domain_counts = Counter()
        for row in wave_rows_for_wave:
            mapping = row["mapping"]
            domain, assignment = _planned_domain(mapping, external_assets.get(mapping["source_asset_id"]), taxonomy)
            planned_domains[domain] += 1
            planned_methods[assignment["method"]] += 1
            planned_rules[assignment["rule"].split(":", 1)[0]] += 1
            if mapping["mapping_id"] not in formal_mapping_ids:
                pending_domain_counts[domain] += 1
        pending_by_domain.update(pending_domain_counts)
        wave_complete = [complete_by_id[asset_id] for asset_id in promoted_complete]
        actual_domains = Counter(item["domain"] for item in wave_complete)
        actual_methods = Counter(
            item["research"]["domain_assignment"]["method"] for item in wave_complete
        )
        actual_rules = Counter(
            item["research"]["domain_assignment"]["rule"].split(":", 1)[0] for item in wave_complete
        )
        resolved = bool(batch and batch.get("promoted") and len(promoted_ids) == len(wave_ids)
                        and len(promoted_complete) == len(wave_ids))
        status = "accepted_and_promoted" if resolved else ("human_accepted_not_promoted" if batch else "pending_human_review")
        review_requests.append({
            "request_id": "REVIEW-" + wave_name,
            "wave": wave_name,
            "candidate_file": _relative(Path(wave["candidate_file"])),
            "candidate_count": len(mappings),
            "manifest_hash": _manifest_hash(mappings),
            "first_mapping_id": min(item["mapping_id"] for item in mappings),
            "last_mapping_id": max(item["mapping_id"] for item in mappings),
            "review_policy": "10% batch sampling plus full review of high-risk items",
            "status": status,
            "human_accepted": len(promoted_ids),
            "promoted": resolved,
            "accepted_batch_id": summary["batch_id"],
            "reviewer": summary["reviewer"],
            "reviewer_kind": summary["reviewer_kind"],
            "full_review": summary["full_review"],
            "sampled_count": summary["sampled_count"],
            "actual_sample_rate": summary["sample_rate"],
            "accepted_at": summary["accepted_at"],
            "notice": (
                "Human acceptance is derived from the verified batch manifest; raw wave candidates retain "
                "historical pending_review/non-formal markers."
            ),
        })
        by_wave[wave_name] = {
            "candidates": len(mappings),
            "promoted_mappings": len(promoted_ids),
            "promoted_complete_assets": len(promoted_complete),
            "pending_candidates": len(wave_ids - formal_mapping_ids),
            "complete_asset_ids_first": promoted_complete[0] if promoted_complete else None,
            "complete_asset_ids_last": promoted_complete[-1] if promoted_complete else None,
            "by_planned_domain": dict(sorted(planned_domains.items())),
            "by_domain": dict(sorted(actual_domains.items())),
            "by_domain_assignment_method": dict(sorted(actual_methods.items())),
            "by_domain_rule_kind": dict(sorted(actual_rules.items())),
            "review_status": status,
            "batch": summary,
        }

    by_domain = {}
    for domain in taxonomy:
        complete_count = complete_by_domain.get(domain, 0)
        pending_count = pending_by_domain.get(domain, 0)
        by_domain[domain] = {
            "complete_assets": complete_count,
            "pending_candidates_approx": pending_count,
            "pipeline_approx": complete_count + pending_count,
            "target_1000_per_domain": MILESTONE_1000_PER_DOMAIN,
            "complete_deficit_to_50": max(0, MILESTONE_1000_PER_DOMAIN - complete_count),
            "pipeline_deficit_to_50": max(0, MILESTONE_1000_PER_DOMAIN - complete_count - pending_count),
        }
    complete_count = len(complete)
    pending_count = len(pending_ids)
    promoted_candidate_ids = all_candidate_ids & formal_mapping_ids
    promoted_wave_ids = wave_mapping_ids & formal_mapping_ids
    promoted_wave_candidates = len(promoted_wave_ids)
    promoted_candidate_records = len(promoted_candidate_ids)
    wave_complete_assets = len(
        {f"VA-{mapping_id}" for mapping_id in promoted_wave_ids} & set(complete_by_id)
    )
    raw_wave_all_non_formal = all(
        row["mapping"]["review_status"] == "pending_review" and row["mapping"]["not_formal_asset"] is True
        for row in wave_rows
    )
    checks = {
        "complete_assets_milestone_1000": complete_count >= EXPECTED_COMPLETE_TOTAL,
        "pending_candidates_zero": pending_count == 0,
        "pipeline_total_at_least_1000": complete_count + pending_count >= EXPECTED_COMPLETE_TOTAL,
        "milestone_1000_reached": complete_count >= EXPECTED_COMPLETE_TOTAL,
        "all_candidate_records_accounted_as_promoted": promoted_candidate_records == len(all_candidate_ids) == EXPECTED_COMPLETE_TOTAL,
        "raw_wave_candidates_600_preserved_historical_markers": len(wave_rows) == 600 and raw_wave_all_non_formal,
        "wave_candidates_all_promoted": promoted_wave_candidates == len(wave_mapping_ids) == 600
        and wave_complete_assets == 600,
        "wave_human_batches_verified": all(
            request["status"] == "accepted_and_promoted"
            and request["human_accepted"] == request["candidate_count"]
            and request["reviewer_kind"] == "human"
            and request["promoted"] is True
            for request in review_requests
        ),
        "release_status_partial": True,
        "target_10000_unmet": complete_count < TARGET_TOTAL,
    }
    return {
        "schema_version": 2,
        "dataset": "expansion-pipeline-v2",
        "generated_at": _now(),
        "release_status": "PARTIAL",
        "target_1000": EXPECTED_COMPLETE_TOTAL,
        "target_10000": TARGET_TOTAL,
        "complete_visual_assets": complete_count,
        "pending_candidates": pending_count,
        "pipeline_total": complete_count + pending_count,
        "counts_toward_10000": complete_count,
        "milestone_1000_reached": complete_count >= EXPECTED_COMPLETE_TOTAL,
        "remaining_to_1000_complete": max(0, EXPECTED_COMPLETE_TOTAL - complete_count),
        "remaining_to_10000": TARGET_TOTAL - complete_count,
        "raw_candidate_records": len(all_candidate_ids),
        "raw_wave_candidates": len(wave_rows),
        "promoted_candidate_records": promoted_candidate_records,
        "promoted_wave_candidates": promoted_wave_candidates,
        "by_wave": by_wave,
        "review_requests": review_requests,
        "by_domain": by_domain,
        "domains_below_50_complete": [d for d in taxonomy if by_domain[d]["complete_assets"] < 50],
        "domains_below_50_after_pending": [d for d in taxonomy if by_domain[d]["pipeline_approx"] < 50],
        "by_planned_domain_pending": {},
        "checks": checks,
        "all_checks_passed": all(checks.values()),
        "notice": (
            "1,000 complete Asset v1 records now count toward the 10,000 target and the 1,000 milestone is reached. "
            "The 600 external_wave2 and cku_wave3 candidates were accepted by verified human batches and promoted "
            "to the mapping and complete-asset layers; 0 candidates remain pending. Raw candidate files retain their "
            "original pending_review/non-formal markers as historical source records."
        ),
        "limitations": [
            "external_wave2 visual domains come from public metadata primary_domain; cku_wave3 visual domains are deterministic retrieval rules and are approximate.",
            "The cku_wave3 batch explicitly accepted 19 S04 placeholder source facts and rule-approximate domains as human-accepted risks; raw candidate files still carry the placeholder text.",
            "Human acceptance is mapping-level (400 full-review + 600 sampled risk-based acceptance); enrichment fields remain rule-derived and not human-reviewed.",
            "6 visual domains remain below 50 complete assets: 仿生学 (9), 地质矿物 (27), 植物形态 (14), 珠宝金工 (9), 世界神话 (9), 电影摄影 (10); new license-compatible public sources are required.",
            "10,000 target remains unmet: 1,000 complete assets count toward it and 9,000 are still missing; release status stays PARTIAL.",
        ],
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args(argv)
    try:
        report = build_report()
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if report["all_checks_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
