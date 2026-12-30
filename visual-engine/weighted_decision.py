"""Transparent multi-objective ranking of already generated templates."""
import argparse
import json
from decision_engine import decide

DEFAULT = {"goal": 4, "diversity": 3, "evidence": 2}

def weights_for(weights=None):
    if weights is None:
        return dict(DEFAULT)
    if not isinstance(weights, dict) or set(weights) - set(DEFAULT):
        raise ValueError("unknown weight")
    w = dict(DEFAULT, **weights)
    if any(type(v) is not int or not 0 <= v <= 100 for v in w.values()) or not any(w.values()):
        raise ValueError("weights must be integers 0..100 with positive total")
    return w

def rank(brief, reviews=(), weights=None):
    w = weights_for(weights)
    result = decide(brief, reviews)
    templates = result["templates"]
    # Each score is bounded 0..1; evidence is caller-supplied, not verified.
    max_goal = max((t["decision"]["goal_matches"] for t in templates), default=0)
    remaining = list(templates)
    selected = []
    roles, domains = set(), set()
    while remaining:
        def components(t):
            d = t["decision"]
            return {"goal": d["goal_matches"] / max_goal if max_goal else 0.0,
                    "diversity": (int(d["role"] not in roles) + int(d["secondary_domain"] not in domains)) / 2,
                    "evidence": sum(x["status"] == "accepted" for x in t["reviews"]) / len(t["reviews"]) if t["reviews"] else 0.0}
        def score(t):
            c = components(t)
            return sum(w[k] * c[k] for k in w) / sum(w.values())
        best = max(remaining, key=score)
        c = components(best)
        best["ranking"] = {"score": round(score(best), 6), "components": c,
                           "position": len(selected) + 1}
        selected.append(best)
        remaining.remove(best)
        roles.add(best["decision"]["role"])
        domains.add(best["decision"]["secondary_domain"])
    for i, t in enumerate(selected, 1):
        t["number"] = i
    result.update(templates=selected, ranking_weights=w,
                  ranking_notice="Greedy weighted ranking; scores are relative heuristics, not aesthetic or factual validation.")
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("brief")
    p.add_argument("--reviews")
    p.add_argument("--weights", help="JSON object, e.g. '{\"goal\":4,\"diversity\":3,\"evidence\":2}'")
    a = p.parse_args()
    try:
        with open(a.brief, encoding="utf-8") as f:
            brief = json.load(f)
        reviews = []
        if a.reviews:
            with open(a.reviews, encoding="utf-8") as f:
                reviews = json.load(f)
        print(json.dumps(rank(brief, reviews, json.loads(a.weights) if a.weights else None), ensure_ascii=False, indent=2))
    except (ValueError, OSError) as e:
        p.error(str(e))
if __name__ == "__main__":
    main()
