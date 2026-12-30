"""Batch production with explicit evidence gates and structural scoring."""
import argparse
import json
from creative_planner import plan
from diversity import select
from evidence_review import audit

def produce(subject, profile="poster", keywords=(), count=3, reviews=(), require_accepted=False):
    if type(count) is not int or not 1 <= count <= 10:
        raise ValueError("count must be 1..10")
    evidence = {r["card_id"]: r for r in audit(reviews)}
    if subject not in evidence:
        raise ValueError("unknown subject")
    if evidence[subject]["status"] == "rejected":
        raise ValueError("subject rejected")
    if require_accepted and evidence[subject]["status"] != "accepted":
        raise ValueError("subject not accepted")
    candidates = plan(subject, profile, keywords, 10)["variants"]
    candidates = [v for v in candidates if evidence[v["secondary_card"]]["status"] != "rejected"
                  and (not require_accepted or evidence[v["secondary_card"]]["status"] == "accepted")]
    selected = select(candidates, count)
    outputs = []
    for n, v in enumerate(selected, 1):
        c = v["composition"]
        outputs.append({"number": n, "strategy": v["strategy"], "secondary_card": v["secondary_card"],
                        "prompt": c["prompt"], "provenance": c["provenance"],
                        "structural_pass": v["evaluation"]["structural_pass"],
                        "reviews": [evidence[subject], evidence[v["secondary_card"]]]})
    return {"subject": subject, "profile": profile, "requested": count, "produced": len(outputs),
            "templates": outputs, "notice": "Review status is supplied by caller; structural checks do not establish aesthetic merit or factual accuracy."}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--subject", required=True)
    p.add_argument("--profile", default="poster")
    p.add_argument("--keyword", action="append", default=[])
    p.add_argument("--count", type=int, default=3)
    p.add_argument("--reviews", help="JSON file of review records")
    p.add_argument("--require-accepted", action="store_true")
    a = p.parse_args()
    try:
        reviews = []
        if a.reviews:
            with open(a.reviews, encoding="utf-8") as f:
                reviews = json.load(f)
        result = produce(a.subject, a.profile, a.keyword, a.count, reviews, a.require_accepted)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, OSError) as e:
        p.error(str(e))
if __name__ == "__main__":
    main()
