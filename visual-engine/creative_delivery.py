"""Compile an explicit creative brief into traceable local deliverables."""
import argparse
import json
from pathlib import Path
from concept_search import generate
from research_enrichment import load
from compiler import PROFILES

def _complete_research_links(provenance):
    links = []
    for item in provenance:
        research = item.get("research") or {}
        if not research:
            continue
        links.append({
            "id": "research:" + item["asset_id"],
            "asset": item["asset_id"],
            "fact": research.get("fact", ""),
            "fact_status": research.get("fact_status", ""),
            "mechanism_status": research.get("mechanism_status", ""),
            "limits": research.get("limits", ""),
            "source_refs": item.get("source_refs", []),
            "review_scope": (item.get("review") or {}).get("review_scope", ""),
            "enrichment_review_status": (item.get("review") or {}).get("enrichment_review_status", ""),
        })
    return links


def deliver(brief, records=None, layer=None):
    if not isinstance(brief,dict) or set(brief)-{"subject","profile","keywords","count","goal"}:
        raise ValueError("invalid brief fields")
    goal=brief.get("goal","")
    if not isinstance(goal,str) or not goal.strip():
        raise ValueError("goal required")
    subject=brief.get("subject")
    if not isinstance(subject,str) or not subject:
        raise ValueError("subject required")
    result=generate(subject,brief.get("profile","poster"),brief.get("keywords",[]),brief.get("count",3),
                    records=records, layer=layer)
    complete_mode = layer == "complete_asset" or any(
        p.get("asset_layer") == "complete_asset" for v in result["variants"] for p in v["concept"]["provenance"]
    )
    cards = [] if complete_mode else load()
    outputs=[]
    for v in result["variants"]:
        c=v["concept"]
        ids={p["asset_id"] for p in c["provenance"]}
        if complete_mode:
            links=[link for link in _complete_research_links(c["provenance"]) if link["fact"]]
        else:
            links=[card for card in cards if card["asset"] in ids]
        covered={link["asset"] for link in links}
        prompt=("【视觉工程母模板】\n创作目标："+goal.strip()+"\n"+c["prompt"]+
                "\n【输出约束】以主体为唯一视觉中心；保持轮廓、尺度、材质与光照一致。"
                "避免无意义文字、标识、水印和元素堆叠。创意转译不作为科学事实。")
        outputs.append({"number":len(outputs)+1,"prompt":prompt,"roles":c["roles"],
                        "provenance":c["provenance"],"research_links":links,
                        "unlinked_assets":sorted(ids-covered),
                        "checks":{"cross_domain":c["checks"]["cross_domain"],
                                  "source_links_complete":ids<=covered}})
    out = {"brief":brief,"templates":outputs,"notice":"确定性候选与结构检查；未完成独立事实核验、原创性或审美评估。"}
    if layer:
        out["asset_layer"] = layer
    return out

def export(brief, directory, records=None, layer=None):
    result=deliver(brief, records=records, layer=layer)
    root=Path(directory)
    root.mkdir(parents=True,exist_ok=True)
    # Exclusive creation prevents silently overwriting a previous delivery.
    json_path=root/"concepts.json"
    md_path=root/"concepts.md"
    if json_path.exists() or md_path.exists():
        raise ValueError("output files already exist; choose a new directory")
    json_path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    md_path.write_text("\n\n".join(t["prompt"] for t in result["templates"])+"\n",encoding="utf-8")
    return result

if __name__=="__main__":
    from asset_catalog import LAYERS
    p=argparse.ArgumentParser()
    p.add_argument("brief",type=Path)
    p.add_argument("--output",required=True)
    p.add_argument("--layer",choices=LAYERS)
    a=p.parse_args()
    try:
        export(json.loads(a.brief.read_text(encoding="utf-8")),a.output,layer=a.layer)
    except (ValueError,OSError) as e:
        p.error(str(e))
