"""Role-aware composition of research atoms with provenance."""
import argparse,json
from atom_engine import extract
from role_composer import ROLES
from compiler import PROFILES
def compose(roles,profile="poster"):
    if profile not in PROFILES or not isinstance(roles,dict) or set(roles)-set(ROLES) or "subject" not in roles or len(roles)<2:
        raise ValueError("invalid profile or roles")
    ids=list(roles.values())
    if len(set(ids))!=len(ids): raise ValueError("use distinct research cards")
    atoms=extract(ids)
    if len({a["domain"] for a in atoms})<2: raise ValueError("two domains required")
    sections={}
    provenance=[]
    for role,(label,instruction) in ROLES.items():
        if role not in roles: continue
        group=[a for a in atoms if a["card_id"]==roles[role]]
        sections[role]=label+"："+group[0]["translation"]+" 视觉原子："+"、".join(a["text"] for a in group)+"。"+instruction+"。"
        provenance.extend(dict(a,role=role) for a in group)
    aspect,camera,light=PROFILES[profile]
    prompt="原创视觉概念｜"+aspect+"\n"+"\n".join(sections.values())+"\n构图："+camera+"。\n光影："+light+"。\n约束：保持主体优先；创意转译不代表科学事实或工程性能。"
    return {"roles":roles,"profile":profile,"aspect":aspect,"sections":sections,"prompt":prompt,"provenance":provenance}
def evaluate(result):
    roles=result["roles"]; p=result["provenance"]
    checks={"subject":"subject" in roles,"multiple_roles":len(roles)>=2,
            "sections":set(result["sections"])==set(roles),
            "traceability":all(a["card_id"]==roles.get(a["role"]) and a["source"] and a["limit"] for a in p) and {a["role"] for a in p}==set(roles),
            "cross_domain":len({a["domain"] for a in p})>=2,"prompt":bool(result["prompt"])}
    return {"checks":checks,"structural_pass":all(checks.values()),"notice":"仅结构检查；不代表事实核验或审美评分。"}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--role",action="append",required=True)
    p.add_argument("--profile",choices=PROFILES,default="poster")
    a=p.parse_args(); roles={}
    try:
        for item in a.role:
            k,sep,v=item.partition("=")
            if not sep or not v or k in roles: raise ValueError("invalid role")
            roles[k]=v
        result=compose(roles,a.profile); result["evaluation"]=evaluate(result)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except ValueError as e: p.error(str(e))
if __name__=="__main__": main()
