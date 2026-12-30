"""Review metadata is separate from research claims; no automatic verification."""
from atom_engine import cards

def audit(reviews=()):
    index = {c["id"]: c for c in cards()}
    if not isinstance(reviews, (list, tuple)):
        raise ValueError("reviews must be a list")
    by_id = {}
    for r in reviews:
        if not isinstance(r, dict) or r.get("card_id") not in index or r["card_id"] in by_id:
            raise ValueError("unknown or duplicate card")
        if r.get("status") not in ("pending", "accepted", "rejected"):
            raise ValueError("invalid review status")
        if not isinstance(r.get("note"), str) or not r["note"].strip():
            raise ValueError("review note required")
        by_id[r["card_id"]] = r
    return [{"card_id": i, "source": c["source"], "status": by_id.get(i, {}).get("status", "pending"),
             "note": by_id.get(i, {}).get("note", "No review recorded")}
            for i, c in sorted(index.items())]
