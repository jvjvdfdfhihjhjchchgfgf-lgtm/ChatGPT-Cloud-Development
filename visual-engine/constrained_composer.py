"""Role composition with explicit constraint review and non-destructive repair plans."""
import argparse
import json
from conflicts import review
from role_composer import compose_roles
from director import catalog

# A plan is a suggestion, never an automatic rewrite of the original prompt.
PLANS = {
    "material": "将透明与不透明分配到不同材质层或部件，明确透射范围。",
    "structure": "保留刚性承重骨架，流动效果仅作用于表层。",
    "lighting": "指定硬阴影主光；若保留无影效果，将其限定为独立补光。",
    "space": "明确密闭室内与外部真空的边界，例如观察窗。",
    "function": "将繁复装饰限制在局部，保留功能区域；超现实机制标为概念设计。",
}

def compose_reviewed(records, assignments, role_tags):
    if not isinstance(role_tags, dict):
        raise ValueError("role_tags must be an object")
    if set(role_tags) - set(assignments):
        raise ValueError("tags reference unassigned roles")
    merged = {}
    origins = {}
    for role, dims in role_tags.items():
        review(dims)  # validate tag shape
        for dim, tags in dims.items():
            merged.setdefault(dim, []).extend(tags)
            for tag in tags:
                origins.setdefault((dim, tag), set()).add(role)
    result = compose_roles(records, assignments)
    report = review(merged)
    for finding in report["findings"]:
        dim = finding["dimension"]
        finding["origins"] = {tag: sorted(origins[(dim, tag)]) for tag in finding["tags"]}
        finding["repair_plan"] = PLANS[dim]
    return {"composition": result, "constraint_review": report,
            "notice": "修正方案仅供选择；未修改原始提示词。标签由调用方提供，非自动语义识别。"}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--role", action="append", required=True)
    p.add_argument("--tags", required=True, help="JSON role -> dimension -> tags")
    a = p.parse_args()
    try:
        roles = {}
        for item in a.role:
            role, sep, asset = item.partition("=")
            if not sep or not asset or role in roles:
                raise ValueError("invalid or duplicate role assignment")
            roles[role] = asset
        print(json.dumps(compose_reviewed(catalog(), roles, json.loads(a.tags)), ensure_ascii=False, indent=2))
    except ValueError as e:
        p.error(str(e))

if __name__ == "__main__":
    main()
