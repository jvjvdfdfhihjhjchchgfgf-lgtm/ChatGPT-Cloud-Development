"""Explainable diversity selection over existing planned variants."""
def select(variants, count):
    if type(count) is not int or count < 1:
        raise ValueError("positive count required")
    remaining = list(variants)
    chosen = []
    seen_cards, seen_roles, seen_domains = set(), set(), set()
    while remaining and len(chosen) < count:
        def rank(v):
            domain = next(p["domain"] for p in v["composition"]["provenance"] if p["role"] == v["strategy"])
            return (v["score"], int(domain not in seen_domains),
                    int(v["strategy"] not in seen_roles),
                    int(v["secondary_card"] not in seen_cards))
        best = max(remaining, key=rank)
        remaining.remove(best)
        if best["secondary_card"] in seen_cards:
            continue
        domain = next(p["domain"] for p in best["composition"]["provenance"] if p["role"] == best["strategy"])
        chosen.append(best)
        seen_cards.add(best["secondary_card"])
        seen_roles.add(best["strategy"])
        seen_domains.add(domain)
    return chosen
