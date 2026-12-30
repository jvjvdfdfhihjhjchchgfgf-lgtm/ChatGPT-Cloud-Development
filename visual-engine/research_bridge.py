"""Attach independent research references to composition roles."""
from deep_research import load
from repair import propose,apply_plan
def build(records,assignments,tags,research_roles,approved_ids=None):
    if not isinstance(research_roles,dict) or set(research_roles)-set(assignments): raise ValueError("invalid research roles")
    cards={c["id"]:c for c in load()}
    evidence=[]
    for role,ids in research_roles.items():
        if not isinstance(ids,list) or not ids or any(not isinstance(i,str) or i not in cards for i in ids): raise ValueError("invalid research card")
        if len(set(ids))!=len(ids): raise ValueError("duplicate research card")
        evidence.extend({"role":role,"card":cards[i]} for i in ids)
    draft=propose(records,assignments,tags)
    if approved_ids is not None: draft=apply_plan(draft,approved_ids)
    return {"draft":draft,"research":evidence,"notice":"独立研究参考不代表所选资产已验证；创意转译与事实分开。"}
