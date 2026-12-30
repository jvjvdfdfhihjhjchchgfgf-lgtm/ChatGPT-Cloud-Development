"""Versioned visual-dimension registry with stable IDs and starter vocabularies."""
import argparse
import json
from pathlib import Path

from domain_schema import Dimension, ModelError

ROOT = Path(__file__).resolve().parent
DIMENSION_FILE = "research/dimensions.json"
EXPECTED_DIMENSION_IDS = (
    "identity", "form", "proportion", "silhouette", "geometry", "internal_structure",
    "surface", "material", "craft", "color", "spectrum", "light", "shadow", "optics",
    "space", "scale", "composition", "viewpoint", "lens", "depth_of_field", "motion",
    "time_state", "environment", "atmosphere", "mood", "narrative", "cultural_semantics",
    "style", "craft_detail", "physical_constraints", "visual_hierarchy", "commercial_use",
    "audience", "output_medium", "novelty", "negative_constraints",
)
LEGACY_ALIASES = {"rhythm": "motion"}


def load_dimensions(root=ROOT):
    path = Path(root) / DIMENSION_FILE
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid {DIMENSION_FILE}: {exc}") from exc
    if not isinstance(raw, list):
        raise ValueError(f"{DIMENSION_FILE}: expected JSON array")
    dimensions = []
    seen = set()
    for index, value in enumerate(raw):
        try:
            item = Dimension.from_dict(value)
        except ModelError as exc:
            raise ValueError(f"{DIMENSION_FILE}[{index}]: {exc}") from exc
        if item.dimension_id in seen:
            raise ValueError(f"{DIMENSION_FILE}[{index}]: duplicate dimension_id {item.dimension_id}")
        seen.add(item.dimension_id)
        if len(set(item.lexical_cues)) != len(item.lexical_cues):
            raise ValueError(f"{DIMENSION_FILE}[{index}]: duplicate lexical cue")
        dimensions.append(item)
    expected = set(EXPECTED_DIMENSION_IDS)
    missing, extra = sorted(expected - seen), sorted(seen - expected)
    if missing or extra or len(dimensions) != len(EXPECTED_DIMENSION_IDS):
        raise ValueError(f"dimension registry mismatch; missing={missing}, extra={extra}")
    return tuple(dimensions)


def dimension_map(root=ROOT):
    return {item.dimension_id: item for item in load_dimensions(root)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        items = load_dimensions(args.root)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps({
        "schema_version": 1,
        "dimension_count": len(items),
        "dimension_ids": [item.dimension_id for item in items],
        "legacy_aliases": LEGACY_ALIASES,
        "weights_calibrated": False,
        "notice": "Option values and lexical cues are starter vocabulary, not exhaustive or semantic interpretation.",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
