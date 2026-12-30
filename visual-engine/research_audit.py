"""Coverage audit: documented sources are not independent verification."""
from deep_research import load
from director import catalog
def audit():
    cards=load(); assets=catalog()
    return {"research_cards":len(cards),"distinct_source_urls":len({c["source"] for c in cards}),
            "research_domains":sorted({c["domain"] for c in cards}),
            "seed_assets":len(assets),"seed_assets_with_notes":sum(bool(a["source_notes"]) for a in assets),
            "notice":"研究卡与种子资产分别计数；来源存在不等于独立核验或人工审核。"}
if __name__=="__main__":
    import json
    print(json.dumps(audit(),ensure_ascii=False,indent=2))
