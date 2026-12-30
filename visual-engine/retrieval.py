"""Eligibility-aware lexical retrieval over documented research cards."""
from atom_engine import cards
from evidence_review import audit

def retrieve(subject, goals=(), reviews=(), require_accepted=False):
    if not isinstance(goals,(list,tuple)) or any(not isinstance(g,str) or not g.strip() for g in goals):
        raise ValueError("goals must be nonempty strings")
    if type(require_accepted) is not bool: raise ValueError("require_accepted must be boolean")
    catalog={c["id"]:c for c in cards()}
    evidence={e["card_id"]:e for e in audit(reviews)}
    if subject not in catalog: raise ValueError("unknown subject")
    if evidence[subject]["status"]=="rejected" or (require_accepted and evidence[subject]["status"]!="accepted"):
        raise ValueError("subject not eligible")
    # Deduplicate normalized goals to prevent repeated terms inflating scores.
    normalized=list(dict.fromkeys(g.strip().casefold() for g in goals))
    rows=[]
    for cid,c in catalog.items():
        if c["domain"]==catalog[subject]["domain"]: continue
        status=evidence[cid]["status"]
        if status=="rejected" or (require_accepted and status!="accepted"): continue
        fields={k:str(c[k]).casefold() for k in ("name","domain","fact","mechanism","translation")}
        fields["atoms"]=" ".join(c["atoms"]).casefold()
        matches={g:[k for k,v in fields.items() if g in v] for g in normalized}
        hits=[g for g,locations in matches.items() if locations]
        rows.append({"card_id":cid,"matched_goals":hits,"score":len(hits),
                     "match_fields":{g:matches[g] for g in hits},"review_status":status})
    return sorted(rows,key=lambda row:(-row["score"],row["card_id"]))
