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
    results = []
    for score, other, hits in ranked[:count]:
        role = ("structure","material","space","lighting")[len(results)%4]
        concept = compile_concept({"subject":subject,role:other},profile,records)
        results.append({"secondary_role":role,"secondary_id":other,"keyword_hits":hits,
                        "lexical_score":score,"concept":concept})
    return {"subject":subject,"requested":count,"produced":len(results),"variants":results,
            "notice":"关键词排序与角色轮换，不代表语义理解、原创性或审美质量。"}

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
