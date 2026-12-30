"""Explicit visual dimensions and constrained cross-domain comparison."""
from asset_engine import search, compile_concept

DIMENSIONS=("form","rhythm","surface","space","light","scale")
def dimensions(asset):
    # Lexical evidence only; unknown dimensions stay empty.
    text="；".join(asset["visual_features"])
    cues={"form":("环","带","柱","网","壳","枝","折","曲","线"),
          "rhythm":("周期","重复","层","排列","错位","分级","节奏"),
          "surface":("纹","釉","金属","岩","织","薄膜","鳞","玻璃"),
          "space":("空间","回廊","门","舱","纵深","包围"),
          "light":("光","亮","反射","阴影","色散","透"),
          "scale":("尺度","微","巨大","细密","远")}
    return {k:[f for f in asset["visual_features"] if any(c in f for c in v)]
            for k,v in cues.items()}

def compare(first,second,dimension,records=None):
    if dimension not in DIMENSIONS: raise ValueError("unknown dimension")
    records=search() if records is None else records
    index={a["asset_id"]:a for a in records}
    if first not in index or second not in index or first==second:
        raise ValueError("two distinct known assets required")
    a,b=index[first],index[second]
    if a["domain"]==b["domain"]: raise ValueError("different domains required")
    x,y=dimensions(a)[dimension],dimensions(b)[dimension]
    return {"dimension":dimension,"subject":first,"secondary":second,
            "subject_evidence":x,"secondary_evidence":y,"supported":bool(x and y),
            "notice":"词汇线索匹配，不代表语义或物理兼容；空值表示缺少线索。"}

def candidates(subject,dimension,count=5):
    if type(count) is not int or not 1<=count<=20: raise ValueError("invalid count")
    if dimension not in DIMENSIONS: raise ValueError("unknown dimension")
    records=search(); index={a["asset_id"]:a for a in records}
    if subject not in index: raise ValueError("unknown subject")
    results=[]
    for a in records:
        if a["domain"]==index[subject]["domain"]: continue
        result=compare(subject,a["asset_id"],dimension,records)
        if result["supported"]: results.append(result)
    return sorted(results,key=lambda x:x["secondary"])[:count]

if __name__=="__main__":
    import argparse,json
    p=argparse.ArgumentParser()
    p.add_argument("--subject",required=True)
    p.add_argument("--dimension",choices=DIMENSIONS,required=True)
    p.add_argument("--count",type=int,default=5)
    a=p.parse_args()
    try: print(json.dumps(candidates(a.subject,a.dimension,a.count),ensure_ascii=False,indent=2))
    except ValueError as e: p.error(str(e))
