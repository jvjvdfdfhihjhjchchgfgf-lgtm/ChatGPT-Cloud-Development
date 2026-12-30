"""Deterministic, explainable creative planning; no aesthetic or factual validation."""
from atom_engine import cards
from atom_composer import compose, evaluate
from role_composer import ROLES
from compiler import PROFILES
import argparse
import json

def plan(subject, profile="poster", keywords=(), count=3):
    if profile not in PROFILES or not 1 <= count <= 10:
        raise ValueError("invalid profile or count")
    index = {c["id"]: c for c in cards()}
    if subject not in index:
        raise ValueError("unknown subject")
    if not isinstance(keywords, (list, tuple)) or any(not isinstance(k, str) or not k.strip() for k in keywords):
        raise ValueError("keywords must be nonempty strings")
    keys = tuple(k.strip().casefold() for k in keywords)
    candidates = []
    for c in index.values():
        if c["domain"] == index[subject]["domain"]:
            continue
        hay = " ".join([c["name"], c["domain"], c["translation"], *c["atoms"]]).casefold()
        hits = [k for k in keys if k in hay]
        candidates.append((len(hits), c["id"], hits))
    candidates.sort(key=lambda x: (-x[0], x[1]))
    results = []
    for score, other, hits in candidates[:count]:
        # Rotate secondary roles to produce distinct, inspectable strategies.
        role = ("material", "structure", "lighting", "space")[len(results) % 4]
        result = compose({"subject": subject, role: other}, profile)
        results.append({"strategy": role, "secondary_card": other, "keyword_hits": hits,
                        "score": score, "composition": result, "evaluation": evaluate(result)})
    return {"subject": subject, "profile": profile, "keywords": list(keys), "variants": results,
            "notice": "关键词匹配与固定角色轮换；不代表语义理解、原创性或审美评分。"}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--subject", required=True)
    p.add_argument("--profile", choices=PROFILES, default="poster")
    p.add_argument("--keyword", action="append", default=[])
    p.add_argument("--count", type=int, default=3)
    a = p.parse_args()
    try:
        print(json.dumps(plan(a.subject, a.profile, a.keyword, a.count), ensure_ascii=False, indent=2))
    except ValueError as e:
        p.error(str(e))
if __name__ == "__main__":
    main()
