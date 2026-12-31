"""Unified searchable catalog and role-aware creative compilation."""
import argparse
import json
from director import catalog
from compiler import PROFILES

ROLES = ("subject", "structure", "material", "space", "lighting")

def search(query="", domain=None, source_type=None, records=None, layer=None):
    if records is None:
        if layer:
            from asset_catalog import engine_records
            records = engine_records(layer)
        else:
            records = catalog()
    terms = query.casefold().split()
    return [a for a in records if
            (not domain or a["domain"] == domain) and
            (not source_type or a["source_type"] == source_type) and
            all(t in " ".join([a["asset_id"], a["name"], a["domain"],
                               a["category_name"], *a["visual_features"]]).casefold()
                for t in terms)]

def compile_concept(roles, profile="poster", records=None):
    if profile not in PROFILES or not isinstance(roles, dict):
        raise ValueError("invalid profile or roles")
    if set(roles) - set(ROLES) or "subject" not in roles or len(roles) < 2:
        raise ValueError("subject and at least one additional valid role required")
    if len(set(roles.values())) != len(roles):
        raise ValueError("duplicate asset")
    index = {a["asset_id"]: a for a in (catalog() if records is None else records)}
    if any(i not in index for i in roles.values()):
        raise ValueError("unknown asset")
    selected = [index[i] for i in roles.values()]
    if len({a["domain"] for a in selected}) < 2:
        raise ValueError("two domains required")
    aspect, camera, light = PROFILES[profile]
    sections, provenance = {}, []
    for role in ROLES:
        if role not in roles:
            continue
        a = index[roles[role]]
        sections[role] = f"{role}｜{a['name']}：{'；'.join(a['visual_features'])}"
        entry = {"role": role, "asset_id": a["asset_id"], "domain": a["domain"],
                 "source_type": a["source_type"], "source_notes": a["source_notes"],
                 "status": a.get("research_status", "not_independently_verified")}
        for key in ("asset_layer", "evidence_level", "source_refs", "research", "review"):
            if key in a:
                entry[key] = a[key]
        provenance.append(entry)
    prompt = ("商业视觉概念｜" + aspect + "\n" + "\n".join(sections.values()) +
              "\n镜头：" + camera + "。\n光影：" + light +
              "。\n导演约束：主体优先，统一空间尺度、光源方向和材质响应；"
              "跨域借鉴只转译可见特征，不宣称科学真实性；避免无关联元素堆叠。")
    return {"profile": profile, "roles": roles, "sections": sections, "prompt": prompt,
            "provenance": provenance, "checks": {"cross_domain": True, "role_coverage": True,
            "traceable_ids": True}, "notice": "结构化创意草案；来源记录不等于事实核验或审美评价。"}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--query", default="")
    p.add_argument("--domain")
    p.add_argument("--role", action="append", default=[])
    p.add_argument("--profile", choices=PROFILES, default="poster")
    a = p.parse_args()
    try:
        if a.role:
            roles = {}
            for item in a.role:
                k, sep, v = item.partition("=")
                if not sep or not v or k in roles:
                    raise ValueError("invalid role")
                roles[k] = v
            result = compile_concept(roles, a.profile)
        else:
            result = search(a.query, a.domain)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except ValueError as exc:
        p.error(str(exc))

if __name__ == "__main__":
    main()
