"""Inventory pending expansion waves and prepare human-review requests.

The 400 complete Asset v1 records stay the only count toward the 10,000 target.
External wave 2 (400) and CKU wave 3 (200) are pending candidates: they are
validated structurally and linked to public source metadata, but they are not
complete assets and no human acceptance is asserted for them.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path

from cku_visual import load as load_candidate_file
from cku_visual_batch import _manifest_hash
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


def load_pending_waves() -> list[dict]:
    """Return validated pending candidates tagged with their wave."""
    rows = []
    for wave in WAVES:
        candidate_file = Path(wave["candidate_file"])
        context_file = Path(wave["context_file"])
        if not candidate_file.exists() or not context_file.exists():
            raise ValueError(f"pending wave file missing: {wave['wave']}")
        candidates = load_candidate_file(candidate_file)
        source_ids = _source_ids_for(wave["context_kind"], context_file)
        for item in candidates:
            if item.get("review_status") != "pending_review":
                raise ValueError(f"{item['mapping_id']} must remain pending_review")
            if item.get("not_formal_asset") is not True:
                raise ValueError(f"{item['mapping_id']} must remain non-formal")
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
        raise ValueError("duplicate mapping_id across pending waves")
    sources = [row["mapping"]["source_asset_id"] for row in rows]
    if len(sources) != len(set(sources)):
        raise ValueError("duplicate source_asset_id across pending waves")
    return rows


def _planned_domain(mapping: dict, external: dict | None, taxonomy: list[str]) -> tuple[str, dict]:
    proxy = {
        "visual_asset_id": "VA-" + mapping["mapping_id"],
        "mapping_id": mapping["mapping_id"],
        "title": mapping.get("source_name_en", ""),
        "source_asset_id": mapping["source_asset_id"],
        "source_ids": mapping["source_ids"],
    }
    return assign_visual_domain(proxy, external, taxonomy)


def build_report() -> dict:
    complete = load_complete_assets(COMPLETE_FILE)
    complete_by_domain = Counter(item["domain"] for item in complete)
    formal_mappings = load_mappings(ROOT)
    formal_mapping_ids = {item["mapping_id"] for item in formal_mappings}
    taxonomy = _taxonomy_domains(ROOT)
    pending_rows = load_pending_waves()
    pending_mapping_ids = {row["mapping"]["mapping_id"] for row in pending_rows}
    already_complete = sorted(pending_mapping_ids & formal_mapping_ids)
    if already_complete:
        raise ValueError("pending wave overlaps accepted mappings: " + ", ".join(already_complete[:5]))

    external_assets = {}
    for wave in WAVES:
        if wave["context_kind"] == "external_assets":
            external_assets.update(_external_map(wave["context_file"]))
    by_wave: dict[str, dict] = {}
    pending_by_domain: Counter = Counter()
    pending_rule_kinds: Counter = Counter()
    review_requests = []
    for wave in WAVES:
        wave_rows = [row for row in pending_rows if row["wave"] == wave["wave"]]
        methods = Counter()
        rules = Counter()
        for row in wave_rows:
            mapping = row["mapping"]
            external = external_assets.get(mapping["source_asset_id"])
            domain, assignment = _planned_domain(mapping, external, taxonomy)
            pending_by_domain[domain] += 1
            methods[assignment["method"]] += 1
            rules[assignment["rule"].split(":", 1)[0]] += 1
            pending_rule_kinds[assignment["rule"].split(":", 1)[0]] += 1
        mappings = [row["mapping"] for row in wave_rows]
        review_requests.append({
            "request_id": "REVIEW-" + wave["wave"],
            "wave": wave["wave"],
            "candidate_file": _relative(Path(wave["candidate_file"])),
            "candidate_count": len(mappings),
            "manifest_hash": _manifest_hash(mappings),
            "first_mapping_id": min(item["mapping_id"] for item in mappings),
            "last_mapping_id": max(item["mapping_id"] for item in mappings),
            "review_policy": "10% batch sampling plus full review of high-risk items",
            "status": "pending_human_review",
            "human_accepted": 0,
            "promoted": False,
            "notice": (
                "Review request only. No human acceptance is recorded; promotion to complete Asset v1 "
                "requires explicit human decisions and a verified batch manifest."
            ),
        })
        by_wave[wave["wave"]] = {
            "candidates": len(mappings),
            "by_planned_domain": dict(sorted(Counter(
                _planned_domain(row["mapping"], external_assets.get(row["mapping"]["source_asset_id"]), taxonomy)[0]
                for row in wave_rows
            ).items())),
            "by_domain_assignment_method": dict(sorted(methods.items())),
            "by_domain_rule_kind": dict(sorted(rules.items())),
            "review_status": "pending_human_review",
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
    pending_count = len(pending_rows)
    checks = {
        "complete_assets_400": complete_count == 400,
        "pending_candidates_600": pending_count == 600,
        "pipeline_1000_not_counted_as_complete": complete_count + pending_count == 1000,
        "pending_overlap_accepted_mappings_zero": not already_complete,
        "pending_all_pending_review": all(row["mapping"]["review_status"] == "pending_review" for row in pending_rows),
        "pending_all_non_formal": all(row["mapping"]["not_formal_asset"] is True for row in pending_rows),
        "no_human_acceptance_claimed_for_pending": all(
            request["human_accepted"] == 0 and request["promoted"] is False for request in review_requests
        ),
        "release_status_partial": True,
    }
    return {
        "schema_version": 1,
        "dataset": "expansion-pipeline-v1",
        "generated_at": _now(),
        "release_status": "PARTIAL",
        "target_1000": 1000,
        "target_10000": TARGET_TOTAL,
        "complete_visual_assets": complete_count,
        "pending_candidates": pending_count,
        "pipeline_total": complete_count + pending_count,
        "counts_toward_10000": complete_count,
        "remaining_to_1000_complete": max(0, 1000 - complete_count),
        "remaining_to_10000": TARGET_TOTAL - complete_count,
        "by_wave": by_wave,
        "review_requests": review_requests,
        "by_domain": by_domain,
        "domains_below_50_complete": [d for d in taxonomy if by_domain[d]["complete_assets"] < 50],
        "domains_below_50_after_pending": [d for d in taxonomy if by_domain[d]["pipeline_approx"] < 50],
        "by_planned_domain_pending": dict(sorted(pending_by_domain.items())),
        "by_pending_domain_rule_kind": dict(sorted(pending_rule_kinds.items())),
        "checks": checks,
        "all_checks_passed": all(checks.values()),
        "notice": (
            "Only the 400 complete Asset v1 records count toward the 10,000 target. The 600 pending "
            "candidates form a 1,000-item candidate pipeline but are not complete assets; human review "
            "decisions are required before any promotion."
        ),
        "limitations": [
            "Pending wave 2 and wave 3 candidates are deterministic auto candidates with design-derived visual features.",
            "Planned visual domains for pending CKU wave 3 use the same deterministic retrieval rules as complete assets and are approximate.",
            "No human acceptance exists for the 600 pending candidates; review requests are pending.",
            "1,000 complete assets is still unreached (600 short); 10,000 target remains unmet (9,600 short).",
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
