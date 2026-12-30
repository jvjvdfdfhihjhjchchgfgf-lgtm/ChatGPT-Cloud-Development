"""Source-documented research cards, independent of seed assets."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
FIELDS=("id","name","domain","fact","mechanism","translation","limit","source")
def validate(cards):
    if not isinstance(cards,list): raise ValueError("expected list")
    seen=set()
    for c in cards:
        if not isinstance(c,dict) or any(not isinstance(c.get(k),str) or not c[k].strip() for k in FIELDS): raise ValueError("missing field")
        if c["id"] in seen or not c["source"].startswith("https://"): raise ValueError("duplicate id or invalid source")
        if not isinstance(c.get("atoms"),list) or not c["atoms"] or any(not isinstance(a,str) or not a.strip() for a in c["atoms"]): raise ValueError("invalid atoms")
        seen.add(c["id"])
    return cards
def load():
    return validate(json.loads((ROOT/"research/deep-research.json").read_text(encoding="utf-8")))
def search(query="",domain=None):
    return [c for c in load() if (not domain or c["domain"]==domain) and query.casefold() in " ".join(str(v) for v in c.values()).casefold()]
if __name__=="__main__":
    print(json.dumps(load(),ensure_ascii=False,indent=2))
