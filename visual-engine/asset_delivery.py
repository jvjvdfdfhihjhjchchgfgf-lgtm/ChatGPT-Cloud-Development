"""Retrieve, rank and export traceable master templates."""
import argparse,json
from retrieval import retrieve
from path_search import search

def build(subject, profile="poster", goals=(), count=5, reviews=(), tags=None, require_accepted=False, pool_limit=100,
          role_goals=None, max_per_role=None, max_per_domain=None, role_policy=None):
    retrieval=retrieve(subject,goals,reviews,require_accepted)
    result=search(subject,profile,goals,count,reviews,None,tags,require_accepted,pool_limit,
                  [r["card_id"] for r in retrieval], role_goals, max_per_role, max_per_domain, role_policy)
    templates=[]
    for p in result["paths"]:
        prompt=("【视觉工程母模板｜"+str(p["number"])+"】\n"+p["prompt"]+
                "\n【角色策略】辅助资产承担"+p["role"]+"角色。\n"
                "【输出约束】保持主体辨识度，避免无意义堆叠、乱码、水印与重复元素。")
        templates.append(dict(p,prompt=prompt))
    coverage={"roles":sorted({t["role"] for t in templates}),
              "domains":sorted({t["domain"] for t in templates}),
              "unique_secondary_cards":len({t["secondary_card"] for t in templates}),
              "unfilled":count-len(templates),
              "goal_matches":{g:sum(g.strip().casefold() in row["matched_goals"] for row in retrieval) for g in goals}}
    return {"subject":subject,"profile":profile,"requested":count,"produced":len(templates),"coverage":coverage,
            "retrieval":retrieval,"search_diagnostics":{k:v for k,v in result.items() if k!="paths"},
            "templates":templates,"notice":"词面检索与规则排序；不代表事实核验、语义理解或审美评价。"}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--subject",required=True)
    p.add_argument("--profile",default="poster")
    p.add_argument("--goal",action="append",default=[])
    p.add_argument("--count",type=int,default=5)
    p.add_argument("--pool-limit",type=int,default=100)
    p.add_argument("--tags")
    p.add_argument("--reviews")
    p.add_argument("--require-accepted",action="store_true")
    p.add_argument("--role-policy")
    p.add_argument("--role-goals")
    p.add_argument("--max-per-role", type=int)
    p.add_argument("--max-per-domain", type=int)
    p.add_argument("--format",choices=["json","text"],default="json")
    a=p.parse_args()
    def read(path,default):
        if not path: return default
        with open(path,encoding="utf-8") as f: return json.load(f)
    try:
        r=build(a.subject,a.profile,a.goal,a.count,read(a.reviews,[]),read(a.tags,{}),a.require_accepted,a.pool_limit,read(a.role_goals,{}),a.max_per_role,a.max_per_domain,read(a.role_policy,{}))
        print("\n\n".join(t["prompt"] for t in r["templates"]) if a.format=="text" else json.dumps(r,ensure_ascii=False,indent=2))
    except (ValueError,OSError) as e: p.error(str(e))
if __name__=="__main__": main()
