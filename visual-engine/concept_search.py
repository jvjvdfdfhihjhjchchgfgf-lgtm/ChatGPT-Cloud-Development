"""Deterministic cross-domain candidate search over the unified asset catalog."""
from asset_engine import search, compile_concept

def generate(subject, profile="poster", keywords=(), count=3, records=None, layer=None):
    if type(count) is not int or not 1 <= count <= 20:
        raise ValueError("count must be 1..20")
    if not isinstance(keywords, (list, tuple)) or any(not isinstance(k,str) or not k.strip() for k in keywords):
        raise ValueError("invalid keywords")
    if records is None:
        records = search(layer=layer) if layer else search()
    index = {a["asset_id"]: a for a in records}
    if subject not in index:
        raise ValueError("unknown subject")
    terms = [k.strip().casefold() for k in keywords]
    ranked = []
    for a in records:
        if a["domain"] == index[subject]["domain"]:
            continue
        text = " ".join([a["name"],a["domain"],a["category_name"],*a["visual_features"]]).casefold()
        hits = [k for k in terms if k in text]
        ranked.append((len(hits),a["asset_id"],hits))
    ranked.sort(key=lambda x:(-x[0],x[1]))
    axes = ("composition", "material", "space", "narrative")
    axis_labels = {
        "composition": "构图层次", "material": "材质语言", "space": "空间关系", "narrative": "叙事关系",
    }
    results = []
    for position, (score, other, hits) in enumerate(ranked[:count]):
        role = ("structure","material","space","lighting")[position%4]
        axis = axes[position%len(axes)]
        concept = compile_concept({"subject":subject,role:other},profile,records)
        subject_asset, secondary_asset = index[subject], index[other]
        mechanism = {
            "explanation": (
                f"以{subject_asset['name']}的{subject_asset['visual_features'][0] if subject_asset['visual_features'] else '主体结构'}"
                f"为主体结构，以{secondary_asset['name']}的{secondary_asset['visual_features'][0] if secondary_asset['visual_features'] else '特征'}"
                f"为{axis_labels[axis]}；跨域转译保留双方可识别特征。"
            ),
            "supported_by": {
                "subject_features": subject_asset["visual_features"][:3],
                "secondary_features": secondary_asset["visual_features"][:3],
            },
            "derivation_boundary": "设计推演；跨域组合不宣称事实等价或科学验证。",
            "changed_axes": [axis],
            "risk": "规则近似机制；未经审美、原创性或版权清洁评估。",
        }
        results.append({"secondary_role":role,"secondary_id":other,"keyword_hits":hits,
                        "lexical_score":score,"variation_axis":axis,"mechanism":mechanism,
                        "concept":concept})
    return {"subject":subject,"requested":count,"produced":len(results),"variants":results,
            "notice":"关键词排序、角色轮换与机制说明，不代表语义理解、原创性或审美质量。"}

if __name__ == "__main__":
    import argparse,json
    from compiler import PROFILES
    p=argparse.ArgumentParser()
    p.add_argument("--subject",required=True)
    p.add_argument("--profile",choices=PROFILES,default="poster")
    p.add_argument("--keyword",action="append",default=[])
    p.add_argument("--count",type=int,default=3)
    a=p.parse_args()
    try:
        print(json.dumps(generate(a.subject,a.profile,a.keyword,a.count),ensure_ascii=False,indent=2))
    except ValueError as e:
        p.error(str(e))
