"""Documented research links for creative seeds; not independent verification."""
import json
from pathlib import Path
from deep_research import validate
from director import catalog
from asset_engine import compile_concept

def load():
    path=Path(__file__).resolve().parent/"research"/"enrichment.json"
    cards=validate(json.loads(path.read_text(encoding="utf-8")))
    ids={a["asset_id"] for a in catalog()}
    if any(c.get("asset") not in ids for c in cards):
        raise ValueError("unknown linked asset")
    return cards

def enrich(roles,profile="poster"):
    result=compile_concept(roles,profile)
    cards=load()
    result["research_links"]=[{"role":role,"asset_id":aid,"cards":[c for c in cards if c["asset"]==aid]}
                              for role,aid in roles.items()]
    result["notice"]="研究卡仅覆盖已链接资产；来源文献不等于独立核验，创意转译需审查。"
    return result

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--role",action="append",required=True)
    a=p.parse_args(); roles={}
    try:
        for item in a.role:
            k,sep,v=item.partition("=")
            if not sep or not v or k in roles: raise ValueError("invalid role")
            roles[k]=v
        print(json.dumps(enrich(roles),ensure_ascii=False,indent=2))
    except ValueError as e: p.error(str(e))
