"""Extract traceable visual atoms; no inferred scientific verification."""
import json
from pathlib import Path
from deep_research import load, validate
ROOT=Path(__file__).resolve().parent
def cards():
    extra=validate(json.loads((ROOT/"research/expansion.json").read_text(encoding="utf-8")))
    return validate(load()+extra)
def extract(ids):
    index={c["id"]:c for c in cards()}
    if not ids or len(set(ids))!=len(ids) or any(i not in index for i in ids):
        raise ValueError("unknown, duplicate or empty card ids")
    return [{"id":c["id"]+":"+str(n),"card_id":c["id"],"text":a,
             "domain":c["domain"],"source":c["source"],"limit":c["limit"],
             "translation":c["translation"],"status":"source-documented"}
            for i in ids for c in [index[i]] for n,a in enumerate(c["atoms"],1)]
