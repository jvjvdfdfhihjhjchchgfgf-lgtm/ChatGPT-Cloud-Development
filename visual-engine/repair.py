"""Non-destructive, explicitly approved repair proposals."""
from copy import deepcopy
from constrained_composer import compose_reviewed
def propose(records,assignments,tags):
    result=compose_reviewed(records,assignments,tags)
    return {"original":result,"proposals":[{"id":f"P{i+1}","dimension":v["dimension"],"origins":v["origins"],"instruction":v["repair_plan"],"severity":v["severity"]} for i,v in enumerate(result["constraint_review"]["findings"])]}
def apply_plan(draft,approved_ids):
    if not isinstance(approved_ids,list) or any(not isinstance(x,str) for x in approved_ids): raise ValueError("expected list of IDs")
    if len(set(approved_ids))!=len(approved_ids): raise ValueError("duplicate approval")
    available={p["id"] for p in draft["proposals"]}
    if set(approved_ids)-available: raise ValueError("unknown proposal")
    out=deepcopy(draft)
    selected=[p for p in out["proposals"] if p["id"] in approved_ids]
    out["approved"]=[p["id"] for p in selected]
    out["revised_prompt"]=out["original"]["composition"]["prompt"]+"".join("\n修正约束："+p["instruction"] for p in selected)
    out["notice"]="仅追加已批准建议；需重新审查，不能证明冲突已消除。"
    return out
