"""Deterministic lexical research retrieval, not semantic search."""
from atom_engine import cards

def retrieve(subject, goals=()):
    if not isinstance(goals, (list, tuple)) or any(not isinstance(g,str) or not g.strip() for g in goals):
        raise ValueError("goals must be nonempty strings")
    catalog={c["id"]:c for c in cards()}
    if subject not in catalog: raise ValueError("unknown subject")
    rows=[]
    for cid,c in catalog.items():
        if c["domain"]==catalog[subject]["domain"]: continue
        fields=" ".join([c["name"],c["domain"],c["fact"],c["mechanism"],c["translation"],*c["atoms"]]).casefold()
        hits=[g for g in goals if g.casefold() in fields]
        rows.append({"card_id":cid,"matched_goals":hits,"score":len(hits)})
    return sorted(rows,key=lambda r:(-r["score"],r["card_id"]))
