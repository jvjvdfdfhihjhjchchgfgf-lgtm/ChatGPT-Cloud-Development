"""Role-aware visual composition; deterministic, not an aesthetic judge."""
import argparse
import json
from director import catalog

ROLES = {
    "subject": ("主体", "建立可辨识的视觉主体"),
    "structure": ("结构", "控制轮廓、连接与构造"),
    "material": ("材质", "仅转译表面质感，不替换主体"),
    "space": ("空间", "组织环境、尺度与层次"),
    "lighting": ("光影", "组织照明与明暗关系"),
}

def compose_roles(records, assignments):
    index = {a["asset_id"]: a for a in records}
    if "subject" not in assignments or len(assignments) < 2:
        raise ValueError("subject and at least one additional role required")
    if set(assignments) - set(ROLES):
        raise ValueError("unknown role")
    ids = list(assignments.values())
    if len(set(ids)) != len(ids):
        raise ValueError("each role must use a different asset")
    if any(i not in index for i in ids):
        raise ValueError("unknown asset id")
    if len({index[i]["domain"] for i in ids}) < 2:
        raise ValueError("at least two domains required")
    sections, provenance = {}, []
    for role, (label, instruction) in ROLES.items():
        if role not in assignments:
            continue
        a = index[assignments[role]]
        features = a["visual_features"]
        if not features:
            raise ValueError("missing visual features")
        sections[role] = f"{label}：以{a['name']}的{'、'.join(features)}为参考，{instruction}。"
        provenance.append({"role": role, "asset_id": a["asset_id"],
                           "domain": a["domain"], "source_notes": a["source_notes"],
                           "review_status": a.get("review_status", "未评审")})
    prompt = "\n".join(sections.values()) + "\n约束：主体优先；各角色保持功能边界，避免无意义堆叠。"
    result = {"type": "role_composition", "assignments": assignments,
              "sections": sections, "prompt": prompt, "provenance": provenance}
    result["evaluation"] = evaluate(result)
    return result

def evaluate(result):
    """Check traceability and structure, not artistic or scientific merit."""
    assignments = result.get("assignments", {})
    sections = result.get("sections", {})
    provenance = result.get("provenance", [])
    checks = {
        "subject_present": "subject" in assignments,
        "multiple_roles": len(assignments) >= 2,
        "known_roles": set(assignments) <= set(ROLES),
        "distinct_assets": len(set(assignments.values())) == len(assignments),
        "sections_match": set(sections) == set(assignments) and all(sections.values()),
        "provenance_matches": len(provenance) == len(assignments) and
            {p["role"]: p["asset_id"] for p in provenance} == assignments,
        "multiple_domains": len({p["domain"] for p in provenance}) >= 2,
        "prompt_present": bool(result.get("prompt")),
    }
    return {"checks": checks, "structural_pass": all(checks.values()),
            "notes_without_sources": [p["asset_id"] for p in provenance if not p["source_notes"]],
            "notice": "结构检查不代表审美、科学正确性或人工审核通过。"}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--role", action="append", required=True, metavar="ROLE=ASSET_ID")
    args = parser.parse_args()
    assignments = {}
    try:
        for item in args.role:
            role, sep, asset = item.partition("=")
            if not sep or not asset or role in assignments:
                raise ValueError("invalid or duplicate role assignment")
            assignments[role] = asset
        print(json.dumps(compose_roles(catalog(), assignments), ensure_ascii=False, indent=2))
    except ValueError as e:
        parser.error(str(e))

if __name__ == "__main__":
    main()
