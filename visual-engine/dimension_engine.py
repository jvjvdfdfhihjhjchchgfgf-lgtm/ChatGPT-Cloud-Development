"""Deterministic lexical evidence mapping across a 36-dimension registry.

This engine surfaces matched feature text and explicit unknowns, and applies
explicitly declared compatibility/conflict rules. It does not semantically parse
natural language, infer missing facts, or score aesthetics.
"""
import argparse
import json
from pathlib import Path

from asset_engine import search
from dimension_registry import LEGACY_ALIASES, load_dimensions

ROOT = Path(__file__).resolve().parent
DIMENSION_MODELS = load_dimensions()
DIMENSION_INDEX = {item.dimension_id: item for item in DIMENSION_MODELS}
CANONICAL_DIMENSIONS = tuple(DIMENSION_INDEX)
DIMENSIONS = CANONICAL_DIMENSIONS + tuple(LEGACY_ALIASES)


def _rules():
    path = ROOT / "research" / "dimension-rules.json"
    if not path.exists():
        return {"compatibility": [], "conflicts": []}
    return json.loads(path.read_text(encoding="utf-8"))


def _weights():
    path = ROOT / "research" / "dimension-weights-calibration.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8")).get("weights", {})


WEIGHTS = _weights()
WEIGHTS_CALIBRATED = bool(_weights()) and _weights().get("method") != "uncalibrated"


def weight(dimension_id):
    dimension_id = resolve_dimension(dimension_id)
    return WEIGHTS.get(dimension_id, DIMENSION_INDEX[dimension_id].weight)


def _pair_hit(side, rule, forward):
    """Return the matched value_pairs pair for one side, if any."""
    pairs = rule.get("value_pairs", [])
    if len(pairs) != 2:
        return None
    for index, values in enumerate(pairs):
        if side & set(values):
            return index if forward else 1 - index
    return None


def check_conflicts(tags_a, tags_b):
    """Apply explicitly declared conflict/compatibility rules to two tag sets."""
    if not isinstance(tags_a, (list, tuple, set)) or not isinstance(tags_b, (list, tuple, set)):
        raise ValueError("tags must be a list")
    a = {str(tag) for tag in tags_a}
    b = {str(tag) for tag in tags_b}
    rules = _rules()
    conflicts, compatible = [], []
    for rule in rules.get("conflicts", []) + rules.get("compatibility", []):
        dimensions = rule.get("dimensions", [])
        pairs = rule.get("value_pairs", [])
        if len(dimensions) != 2 or len(pairs) != 2:
            continue
        hits = []
        for side, forward in ((a, True), (b, False)):
            hit = _pair_hit(side, rule, forward)
            if hit is not None:
                hits.append((dimensions[hit], sorted(side & set(pairs[hit]))))
        if len(hits) == 2:
            entry = {"dimensions": dimensions, "values": [hits[0][1], hits[1][1]], "reason": rule.get("reason", "")}
            (conflicts if rule in rules.get("conflicts", []) else compatible).append(entry)
    return {
        "conflicts": conflicts,
        "compatible": compatible,
        "undeclared_combinations": "neither_compatible_nor_conflict",
        "method": "deterministic_explicit_rules",
        "notice": "Only explicitly declared rules apply; undeclared combinations are not inferred as compatible or conflicting.",
    }


def resolve_dimension(dimension):
    if dimension in DIMENSION_INDEX:
        return dimension
    if dimension in LEGACY_ALIASES:
        return LEGACY_ALIASES[dimension]
    raise ValueError("unknown dimension")


def _feature_texts(asset):
    features = asset.get("visual_features") if isinstance(asset, dict) else None
    if not isinstance(features, list) or any(not isinstance(item, str) or not item.strip() for item in features):
        raise ValueError("asset visual_features must be a list of non-empty strings")
    return features


def dimensions(asset):
    """Return 36 dimension -> feature evidence lists using substring cues only."""
    features = _feature_texts(asset)
    results = {}
    for dimension in DIMENSION_MODELS:
        cues = tuple(cue.casefold() for cue in dimension.lexical_cues)
        results[dimension.dimension_id] = [
            feature for feature in features
            if any(cue in feature.casefold() for cue in cues)
        ]
    return results


def decompose_brief(brief):
    """Map literal cue hits into dimensions and report all unmatched dimensions."""
    if not isinstance(brief, str) or not brief.strip():
        raise ValueError("brief must be a non-empty string")
    text = brief.casefold()
    results = {}
    matched, unknown, evaluated = [], [], []
    for dimension in DIMENSION_MODELS:
        hits = [cue for cue in dimension.lexical_cues if cue.casefold() in text]
        results[dimension.dimension_id] = {
            "status": "matched" if hits else "unknown",
            "evaluated": bool(hits),
            "evidence_terms": hits,
            "inferred_value": None,
            "weight": weight(dimension.dimension_id),
        }
        if hits:
            matched.append(dimension.dimension_id)
            evaluated.append(dimension.dimension_id)
        else:
            unknown.append(dimension.dimension_id)
    return {
        "brief": brief,
        "dimensions": results,
        "matched_dimension_ids": matched,
        "unknown_dimension_ids": unknown,
        "evaluated_dimension_ids": evaluated,
        "weights_calibrated": WEIGHTS_CALIBRATED,
        "rule_method": _rules().get("method", "none"),
        "method": "case-insensitive substring cues from the local registry",
        "notice": "Matched text is evidence only; no semantic inference or value assignment was made. Unknown dimensions stay unevaluated and need user input or another explicitly enabled method.",
    }


def compare(first, second, dimension, records=None):
    requested = dimension
    canonical = resolve_dimension(dimension)
    records = search() if records is None else records
    index = {asset["asset_id"]: asset for asset in records}
    if first not in index or second not in index or first == second:
        raise ValueError("two distinct known assets required")
    a, b = index[first], index[second]
    if a["domain"] == b["domain"]:
        raise ValueError("different domains required")
    first_evidence = dimensions(a)[canonical]
    second_evidence = dimensions(b)[canonical]
    return {
        "dimension": canonical,
        "requested_dimension": requested,
        "subject": first,
        "secondary": second,
        "subject_evidence": first_evidence,
        "secondary_evidence": second_evidence,
        "supported": bool(first_evidence and second_evidence),
        "method": "literal substring match against visual_features",
        "notice": "Lexical evidence only; this does not establish semantic similarity, physical compatibility, or aesthetic quality.",
    }


def candidates(subject, dimension, count=5):
    if type(count) is not int or not 1 <= count <= 20:
        raise ValueError("invalid count")
    canonical = resolve_dimension(dimension)
    records = search()
    index = {asset["asset_id"]: asset for asset in records}
    if subject not in index:
        raise ValueError("unknown subject")
    results = []
    for asset in records:
        if asset["domain"] == index[subject]["domain"]:
            continue
        result = compare(subject, asset["asset_id"], canonical, records)
        if result["supported"]:
            results.append(result)
    return sorted(results, key=lambda item: item["secondary"])[:count]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brief", help="produce a lexical 36-dimension decomposition with unknowns")
    parser.add_argument("--subject")
    parser.add_argument("--dimension", choices=DIMENSIONS)
    parser.add_argument("--count", type=int, default=5)
    args = parser.parse_args()
    try:
        if args.brief is not None:
            result = decompose_brief(args.brief)
        elif args.subject and args.dimension:
            result = candidates(args.subject, args.dimension, args.count)
        else:
            parser.error("provide --brief or both --subject and --dimension")
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
