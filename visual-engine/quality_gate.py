"""Delivery acceptance policy, separate from aesthetic evaluation."""
from evidence_gate import deliver
from delivery_manifest import manifest

def check(result, require_full=True, min_roles=1):
    if type(require_full) is not bool or type(min_roles) is not int or not 0<=min_roles<=4:
        raise ValueError("invalid quality policy")
    d=result["delivery"]
    m=manifest(result)
    roles={t["role"] for t in d["templates"]}
    checks={"structural":m["structural_pass"],
            "quantity":not require_full or d["produced"]==d["requested"],
            "role_coverage":len(roles)>=min_roles,
            "provenance":not result["evidence"]["missing_review_cards"],
            "eligible":all(t["secondary_card"] in result["gate"]["eligible"] for t in d["templates"])}
    return {"passed":all(checks.values()),"checks":checks,"roles":sorted(roles),
            "failed":[k for k,v in checks.items() if not v],"manifest":m,
            "notice":"仅检查结构与声明，不认证审美、来源或事实。"}

def run(request,records=(),mode="accepted",require_full=True,min_roles=1):
    return check(deliver(request,records,mode),require_full,min_roles)

def main():
    import argparse,json
    p=argparse.ArgumentParser()
    p.add_argument("--request",required=True)
    p.add_argument("--provenance",required=True)
    p.add_argument("--mode",choices=["accepted","documented"],default="accepted")
    p.add_argument("--allow-shortfall",action="store_true")
    p.add_argument("--min-roles",type=int,default=1)
    a=p.parse_args()
    def read(path):
        with open(path,encoding="utf-8") as f: return json.load(f)
    try:
        result=run(read(a.request),read(a.provenance),a.mode,not a.allow_shortfall,a.min_roles)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        if not result["passed"]: raise SystemExit(1)
    except (ValueError,TypeError,OSError,KeyError) as e: p.error(str(e))
if __name__=="__main__": main()
