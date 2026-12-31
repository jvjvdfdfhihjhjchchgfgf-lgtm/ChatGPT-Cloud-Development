"""Reviewable alias/redirect migration for legacy duplicate-name groups (AST-001).

Duplicate normalized names in the legacy seed layer are never merged or deleted
automatically. This module writes a reviewable alias/redirect sheet where each
group keeps its original IDs; decisions stay null until a human records one.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from migration_preflight import preflight

ROOT = Path(__file__).resolve().parent
DEFAULT_OUTPUT = ROOT / "data" / "aliases" / "legacy_aliases.json"


def build_sheet(root: Path = ROOT) -> dict:
    report = preflight(root)
    groups = []
    for group in report["duplicate_names"]:
        groups.append({
            "normalized_name": group["normalized_name"],
            "records": group["records"],
            "alias_candidates": sorted({record["name"] for record in group["records"]}),
            "decision": None,
            "decision_reason": None,
            "decided_by": None,
            "policy": "keep all IDs; only a recorded human decision may add redirects",
        })
    return {
        "schema_version": 1,
        "mode": "reviewable_alias_migration",
        "duplicate_name_groups": len(groups),
        "groups": groups,
        "policy": [
            "Duplicate names are review candidates only; no record is merged, deleted or renamed automatically.",
            "Each group keeps its original asset_ids until a human records decision/decided_by.",
            "Redirects, when approved, must be recorded here and applied by a separate reviewed migration.",
        ],
    }


def write_sheet(root: Path = ROOT, path: Path = DEFAULT_OUTPUT) -> dict:
    root = Path(root)
    sheet = build_sheet(root)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(sheet, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    sheet["output"] = str(target)
    return sheet


def audit(root: Path = ROOT) -> dict:
    sheet = build_sheet(root)
    undecided = sum(1 for group in sheet["groups"] if group["decision"] is None)
    return {
        "duplicate_name_groups": sheet["duplicate_name_groups"],
        "undecided_groups": undecided,
        "auto_merged": 0,
        "auto_deleted": 0,
        "notice": "No automatic merge/delete is performed; every group awaits an explicit human decision.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("build", help="write the reviewable alias sheet")
    sub.add_parser("audit", help="report undecided duplicate-name groups")
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            result = write_sheet()
        else:
            result = audit()
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
