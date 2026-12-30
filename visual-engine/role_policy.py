"""Explicit lexical role eligibility, not semantic verification."""
ROLES=("material","structure","lighting","space")
def normalize(policy):
    if policy is None: return {}
    if not isinstance(policy,dict) or set(policy)-set(ROLES): raise ValueError("unknown policy role")
    out={}
    for role,rule in policy.items():
        if not isinstance(rule,dict) or set(rule)-{"require","exclude"}: raise ValueError("invalid role policy")
        out[role]={}
        for key in ("require","exclude"):
            terms=rule.get(key,[])
            if not isinstance(terms,(list,tuple)) or any(not isinstance(t,str) or not t.strip() for t in terms): raise ValueError("invalid policy terms")
            out[role][key]=sorted({t.strip().casefold() for t in terms})
        if set(out[role]["require"]) & set(out[role]["exclude"]): raise ValueError("contradictory policy")
    return out
def assess(card,role,policy):
    rule=policy.get(role,{})
    fields=" ".join([str(card[k]) for k in ("name","domain","fact","mechanism","translation")]+card["atoms"]).casefold()
    missing=[t for t in rule.get("require",[]) if t not in fields]
    excluded=[t for t in rule.get("exclude",[]) if t in fields]
    return {"eligible":not missing and not excluded,"missing":missing,"excluded":excluded}
