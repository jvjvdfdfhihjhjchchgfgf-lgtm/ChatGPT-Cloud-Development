"""Explicit-tag visual constraint checker. Advisory, not aesthetic validation."""
import argparse
import json

# Tags are supplied by the caller; no implicit natural-language inference.
RULES = (
    ("material", "transparent", "opaque", "warning", "区分透明层与不透明层，或指定不同部件。"),
    ("structure", "rigid", "fluid", "warning", "明确刚性骨架与流动表层的边界。"),
    ("lighting", "hard_shadow", "shadowless", "error", "选择硬阴影或无影主光，或分别指定光源。"),
    ("space", "interior", "open_vacuum", "warning", "说明室内与真空环境的空间边界。"),
    ("function", "minimal", "ornament_dense", "warning", "限定装饰区域，保留功能与留白。"),
    ("function", "functional", "impossible_mechanism", "warning", "说明超现实机制，避免误作真实产品功能。"),
)

def review(tags):
    if not isinstance(tags, dict):
        raise ValueError("tags must be an object of dimension: list of strings")
    normalized = {}
    for dimension, values in tags.items():
        if not isinstance(dimension, str) or not isinstance(values, list) or not all(isinstance(v, str) for v in values):
            raise ValueError("tags must be an object of dimension: list of strings")
        normalized[dimension] = set(values)
    findings = []
    for dim, a, b, severity, suggestion in RULES:
        if {a, b} <= normalized.get(dim, set()):
            findings.append({"dimension": dim, "tags": [a,b], "severity": severity, "suggestion": suggestion})
    return {"findings": findings, "has_errors": any(f["severity"] == "error" for f in findings),
            "notice": "仅检测显式标签的预设冲突；未命中不代表视觉合理或审美合格。"}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tags", required=True, help="JSON object of dimension to tag list")
    args = parser.parse_args()
    try:
        result = review(json.loads(args.tags))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
