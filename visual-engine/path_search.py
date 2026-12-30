"""Search the full research-card pool across explicit creative roles."""
import argparse
import json
from atom_engine import cards
from atom_composer import compose, evaluate
from evidence_review import audit
from compatibility import analyze
from weighted_decision import weights_for
from decision_engine import infer_roles
from role_policy import normalize, assess

ROLES = ("material", "structure", "lighting", "space")

def search(subject, profile="poster", goals=(), count=5, reviews=(), weights=None,
           tags=None, require_accepted=False, pool_limit=100, candidate_order=None,
           role_goals=None, max_per_role=None, max_per_domain=None, role_policy=None):
    if type(count) is not int or not 1 <= count <= 10:
        raise ValueError("count must be 1..10")
    if type(pool_limit) is not int or not 1 <= pool_limit <= 10000:
        raise ValueError("pool_limit must be 1..10000")
    if type(require_accepted) is not bool:
        raise ValueError("require_accepted must be boolean")
    if not isinstance(goals, (list, tuple)):
        raise ValueError("goals must be a list")
    goal_weights = infer_roles(list(goals))
    role_goals = {} if role_goals is None else role_goals
    if not isinstance(role_goals, dict) or set(role_goals) - set(ROLES):
        raise ValueError("role_goals must map known roles to goal lists")
    for terms in role_goals.values():
        if not isinstance(terms, (list, tuple)) or any(not isinstance(t,str) or not t.strip() for t in terms):
            raise ValueError("role goals must be nonempty strings")
    role_goals = {r: sorted({t.strip().casefold() for t in terms}) for r,terms in role_goals.items()}
    for limit in (max_per_role, max_per_domain):
        if limit is not None and (type(limit) is not int or not 1 <= limit <= 10):
            raise ValueError("diversity limits must be integers 1..10")
    policy = normalize(role_policy)
    policy_excluded = 0
    w = weights_for(weights)
    catalog = {c["id"]: c for c in cards()}
    evidence = {e["card_id"]: e for e in audit(reviews)}
    if subject not in catalog:
        raise ValueError("unknown subject")
    if evidence[subject]["status"] == "rejected" or (require_accepted and evidence[subject]["status"] != "accepted"):
        raise ValueError("subject not eligible")
    tags = {} if tags is None else tags
    if not isinstance(tags, dict) or set(tags) - set(catalog):
        raise ValueError("tags must map known card IDs to dimension tags")
    for dimensions in tags.values():
        analyze({"card": dimensions})
    if candidate_order is not None and (not isinstance(candidate_order, (list, tuple)) or
            any(not isinstance(i, str) or i not in catalog for i in candidate_order) or
            len(set(candidate_order)) != len(candidate_order)):
        raise ValueError("candidate_order must contain unique known IDs")
    order = {cid: n for n, cid in enumerate(candidate_order or ())}
    candidates = []
    eligible = 0
    for cid, card in sorted(catalog.items(), key=lambda item: (order.get(item[0], len(order)), item[0])):
        if card["domain"] == catalog[subject]["domain"]:
            continue
        status = evidence[cid]["status"]
        if status == "rejected" or (require_accepted and status != "accepted"):
            continue
        eligible += 1
        if eligible > pool_limit:
            continue
        for role in ROLES:
            fit = assess(card, role, policy)
            if not fit["eligible"]:
                policy_excluded += 1
                continue
            comp = compose({"subject": subject, role: cid}, profile)
            structural = evaluate(comp)
            role_tags = {"subject": tags[subject]} if subject in tags else {}
            if cid in tags:
                role_tags[role] = tags[cid]
            compatibility = analyze(role_tags)
            fields = " ".join(str(card[k]) for k in ("name","domain","fact","mechanism","translation")).casefold()
            fields += " " + " ".join(card["atoms"]).casefold()
            matched = [term for term in role_goals.get(role, ()) if term in fields]
            candidates.append({"role_policy": fit, "role_matches": matched, "secondary_card": cid, "role": role, "domain": card["domain"],
                "composition": comp, "evaluation": structural, "compatibility": compatibility,
                "tag_coverage": len(role_tags), "reviews": [evidence[subject], evidence[cid]]})
    # Hard conflicts and structural failures are excluded, not silently repaired.
    usable = [c for c in candidates if c["evaluation"]["structural_pass"] and not c["compatibility"]["has_errors"]]
    chosen, used_cards, used_roles, used_domains = [], set(), set(), set()
    role_counts, domain_counts = {}, {}
    max_goal = max(goal_weights.values(), default=0)
    while usable and len(chosen) < count:
        usable = [c for c in usable
                  if (max_per_role is None or role_counts.get(c["role"],0) < max_per_role)
                  and (max_per_domain is None or domain_counts.get(c["domain"],0) < max_per_domain)]
        if not usable: break
        def components(c):
            terms = role_goals.get(c["role"], [])
            base = goal_weights[c["role"]] / max_goal if max_goal else 0
            goal = len(c["role_matches"])/len(terms) if terms else base
            return {"goal": goal,
                    "diversity": (int(c["role"] not in used_roles) + int(c["domain"] not in used_domains)) / 2,
                    "evidence": sum(e["status"] == "accepted" for e in c["reviews"]) / 2}
        def score(c):
            parts = components(c)
            return sum(w[k]*parts[k] for k in w)/sum(w.values())
        best = max(usable, key=score)
        parts = components(best)
        comp = best["composition"]
        warnings = []
        if best["tag_coverage"] < 2: warnings.append("兼容性标签覆盖不完整")
        if any(e["status"] != "accepted" for e in best["reviews"]): warnings.append("研究证据尚未全部标记为 accepted")
        if best["compatibility"]["findings"]: warnings.append("存在兼容性警告，需人工检查")
        chosen.append({"number": len(chosen)+1, "secondary_card": best["secondary_card"],
            "role": best["role"], "domain": best["domain"], "prompt": comp["prompt"],
            "provenance": comp["provenance"], "ranking": {"score": round(score(best),6), "components": parts},
            "compatibility": best["compatibility"], "role_policy": best["role_policy"], "role_matches": best["role_matches"], "warnings": warnings, "reviews": best["reviews"]})
        role_counts[best["role"]] = role_counts.get(best["role"],0)+1
        domain_counts[best["domain"]] = domain_counts.get(best["domain"],0)+1
        used_cards.add(best["secondary_card"])
        used_roles.add(best["role"])
        used_domains.add(best["domain"])
        usable = [c for c in usable if c["secondary_card"] not in used_cards]
    return {"subject": subject, "profile": profile, "requested": count, "produced": len(chosen),
            "eligible_cards": eligible, "searched_cards": min(eligible,pool_limit),
            "candidate_paths": len(candidates), "hard_excluded": sum(not c["evaluation"]["structural_pass"] or c["compatibility"]["has_errors"] for c in candidates),
            "role_policy": policy, "policy_excluded_paths": policy_excluded, "pool_truncated": eligible > pool_limit, "role_goals": role_goals, "diversity_limits": {"per_role":max_per_role,"per_domain":max_per_domain}, "weights": w, "candidate_order": candidate_order, "paths": chosen,
            "notice": "确定性启发式搜索；标签和证据由调用者提供，不代表语义理解或审美验证。"}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--subject",required=True)
    p.add_argument("--profile",default="poster")
    p.add_argument("--goal",action="append",default=[])
    p.add_argument("--count",type=int,default=5)
    p.add_argument("--pool-limit",type=int,default=100)
    p.add_argument("--weights")
    p.add_argument("--tags")
    p.add_argument("--reviews")
    p.add_argument("--require-accepted",action="store_true")
    a=p.parse_args()
    def read(path, default):
        if not path: return default
        with open(path,encoding="utf-8") as f: return json.load(f)
    try:
        print(json.dumps(search(a.subject,a.profile,a.goal,a.count,read(a.reviews,[]),
            json.loads(a.weights) if a.weights else None,read(a.tags,{}),a.require_accepted,a.pool_limit),ensure_ascii=False,indent=2))
    except (ValueError,OSError) as e: p.error(str(e))
if __name__ == "__main__": main()
