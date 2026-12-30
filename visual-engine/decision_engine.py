"""Explainable creative decisions over the existing asset catalog."""
from intent_pipeline import run
from atom_engine import cards
import argparse
import json

ROLE_TERMS = {
    "material": ("材质", "纹理", "质感", "material", "texture"),
    "structure": ("结构", "轮廓", "形态", "structure", "silhouette"),
    "lighting": ("光影", "照明", "光线", "lighting", "light"),
    "space": ("空间", "场景", "尺度", "space", "environment"),
}

def infer_roles(goals):
    if not isinstance(goals, list) or any(not isinstance(g, str) or not g.strip() for g in goals):
        raise ValueError("goals must be a list of nonempty strings")
    text = " ".join(goals).casefold()
    return {role: sum(term in text for term in terms) for role, terms in ROLE_TERMS.items()}

def check_constraints(must, avoid):
    # Exact normalized collisions only; semantic contradictions require review.
    norm = lambda s: " ".join(s.casefold().split())
    return sorted({norm(s) for s in must} & {norm(s) for s in avoid})

def decide(brief, reviews=()):
    if not isinstance(brief, dict):
        raise ValueError("brief must be an object")
    brief = dict(brief)
    goals = brief.pop("goals", [])
    weights = infer_roles(goals)
    conflicts = check_constraints(brief.get("must", []), brief.get("avoid", [])) if all(
        isinstance(brief.get(k, []), list) and all(isinstance(v, str) for v in brief.get(k, []))
        for k in ("must", "avoid")) else []
    if conflicts:
        raise ValueError("conflicting required and excluded elements: " + ", ".join(conflicts))
    result = run(brief, reviews)
    catalog = {c["id"]: c for c in cards()}
    for t in result["templates"]:
        role = t["strategy"]
        t["decision"] = {"role": role, "goal_matches": weights.get(role, 0),
                         "secondary_domain": catalog[t["secondary_card"]]["domain"]}
        if goals:
            t["prompt"] += "\n【创意目标】" + "、".join(goals)
    # Stable ordering preserves the existing diversity selection on ties.
    result["templates"].sort(key=lambda t: -t["decision"]["goal_matches"])
    for i, t in enumerate(result["templates"], 1):
        t["number"] = i
    result["goals"] = goals
    result["role_weights"] = weights
    result["decision_notice"] = "词汇匹配与确定性排序；不保证语义一致性或审美质量。"
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("brief")
    p.add_argument("--reviews")
    a = p.parse_args()
    try:
        with open(a.brief, encoding="utf-8") as f:
            brief = json.load(f)
        reviews = []
        if a.reviews:
            with open(a.reviews, encoding="utf-8") as f:
                reviews = json.load(f)
        print(json.dumps(decide(brief, reviews), ensure_ascii=False, indent=2))
    except (ValueError, OSError) as e:
        p.error(str(e))

if __name__ == "__main__":
    main()
