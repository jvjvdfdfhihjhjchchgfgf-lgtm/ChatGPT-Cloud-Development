"""Evidence coverage and explicit creative review; no aesthetic inference."""
import argparse
import json
from director import catalog
from role_composer import compose_roles

def evidence_level(notes):
    # A note is not a verified claim. Require explicit reviewer sign-off separately.
    return "documented" if any(n.get("url") and n.get("fact") and n.get("limit") for n in notes) else "unsubstantiated"

def assess(result):
    rows = []
    for p in result["provenance"]:
        notes = p.get("source_notes", [])
        rows.append({"role": p["role"], "asset_id": p["asset_id"],
                     "evidence": evidence_level(notes),
                     "review_status": p.get("review_status", "未评审")})
    documented = sum(x["evidence"] == "documented" for x in rows)
    flags = []
    if documented < len(rows):
        flags.append("存在缺少完整来源注释的角色")
    flags.append("需要人工检查视觉冲突、原创性和审美质量")
    return {"roles": rows, "documented_roles": documented, "total_roles": len(rows),
            "flags": flags, "notice": "来源覆盖不等于事实核验；本工具不提供审美分数。"}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--role", action="append", required=True, metavar="ROLE=ASSET_ID")
    args = p.parse_args()
    try:
        roles = {}
        for item in args.role:
            k, sep, v = item.partition("=")
            if not sep or not v or k in roles:
                raise ValueError("invalid or duplicate role")
            roles[k] = v
        result = compose_roles(catalog(), roles)
        print(json.dumps(assess(result), ensure_ascii=False, indent=2))
    except ValueError as e:
        p.error(str(e))

if __name__ == "__main__":
    main()
