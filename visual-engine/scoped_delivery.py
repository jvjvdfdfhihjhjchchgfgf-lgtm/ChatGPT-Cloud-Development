"""Explicit scope matching and diagnostics for declared review records.
Scope matching is exact, not semantic or independent verification.
"""
from evidence_provenance import audit_provenance
from evidence_gate import deliver
from quality_gate import check
from delivery_manifest import manifest

def scoped_records(records, scope):
    if not isinstance(scope,str) or not scope.strip():
        raise ValueError("scope must be a nonempty string")
    report=audit_provenance(records)
    eligible=[]; excluded=[]
    for row in report["records"]:
        (eligible if row["scope"]==scope else excluded).append(row)
    return eligible, [r["card_id"] for r in excluded]

def run(request, records, scope, mode="accepted", require_full=True, min_roles=1):
    selected,excluded=scoped_records(records,scope)
    # Preserve the original declarations; scope mismatches become missing.
    result=deliver(request,selected,mode)
    quality=check(result,require_full,min_roles)
    return {"delivery":result,"quality":quality,"scope":{"required":scope,
            "excluded":excluded,"notice":"Exact caller-declared scope match only."},
            "manifest":manifest(result)}

def diagnose(request, records, scope, mode="accepted"):
    from evidence_gate import gate
    selected,excluded=scoped_records(records,scope)
    g=gate(selected,mode)
    subject=request.get("subject") if isinstance(request,dict) else None
    reason=None
    if subject in excluded: reason="scope_mismatch"
    elif subject not in g["eligible"]: reason="missing_or_ineligible_review"
    return {"subject":subject,"subject_eligible":subject in g["eligible"],
            "reason":reason,"gate":g,"scope_excluded":excluded}

def main():
    import argparse,json
    p=argparse.ArgumentParser()
    p.add_argument("--request",required=True)
    p.add_argument("--provenance",required=True)
    p.add_argument("--scope",required=True)
    p.add_argument("--mode",choices=["accepted","documented"],default="accepted")
    p.add_argument("--diagnose",action="store_true")
    a=p.parse_args()
    try:
        with open(a.request,encoding="utf-8") as f: request=json.load(f)
        with open(a.provenance,encoding="utf-8") as f: records=json.load(f)
        result=diagnose(request,records,a.scope,a.mode) if a.diagnose else run(request,records,a.scope,a.mode)
        print(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2))
        if not a.diagnose and not result["quality"]["passed"]: raise SystemExit(1)
    except (ValueError,TypeError,OSError,KeyError) as e: p.error(str(e))
if __name__=="__main__": main()
