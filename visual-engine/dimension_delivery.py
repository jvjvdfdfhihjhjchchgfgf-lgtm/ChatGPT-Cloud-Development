"""Dimension-guided concept proposals with explicit matching evidence."""
from dimension_engine import candidates
from asset_engine import compile_concept

def deliver(subject, dimension, profile="poster", count=5):
    matches=candidates(subject,dimension,count)
    role={"form":"structure","rhythm":"structure","surface":"material",
          "space":"space","light":"lighting","scale":"space"}[dimension]
    outputs=[]
    for m in matches:
        c=compile_concept({"subject":subject,role:m["secondary"]},profile)
        outputs.append({"match":m,"concept":c})
    return {"subject":subject,"dimension":dimension,"requested":count,"produced":len(outputs),
            "variants":outputs,"notice":"词汇维度匹配；未验证语义兼容、原创性或审美质量。"}
if __name__=="__main__":
    import argparse,json
    from dimension_engine import DIMENSIONS
    from compiler import PROFILES
    p=argparse.ArgumentParser()
    p.add_argument("--subject",required=True)
    p.add_argument("--dimension",choices=DIMENSIONS,required=True)
    p.add_argument("--profile",choices=PROFILES,default="poster")
    p.add_argument("--count",type=int,default=5)
    a=p.parse_args()
    try: print(json.dumps(deliver(a.subject,a.dimension,a.profile,a.count),ensure_ascii=False,indent=2))
    except ValueError as e: p.error(str(e))
