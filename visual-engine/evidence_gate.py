"""Opt-in provenance gate for commercial delivery; declarations are not verification."""
from evidence_provenance import audit_provenance, delivery_evidence
from asset_delivery import build
from delivery_eval import evaluate

def gate(records=(), minimum="accepted"):
    if minimum not in ("accepted","documented"): raise ValueError("invalid gate mode")
    report=audit_provenance(records)
    index={r["card_id"]:r for r in report["records"]}
    eligible=[]
    excluded=[]
    for cid in sorted(set(index)|set(report["missing"])):
        r=index.get(cid)
        ok=r is not None and (r["status"]=="accepted" if minimum=="accepted" else r["status"]!="rejected")
        (eligible if ok else excluded).append(cid)
    return {"eligible":eligible,"excluded":excluded,"mode":minimum,"notice":report["notice"]}

def deliver(request, records=(), mode="accepted"):
    if not isinstance(request,dict): raise ValueError("request must be object")
    g=gate(records,mode)
    subject=request.get("subject")
    if subject not in g["eligible"]: raise ValueError("subject lacks eligible provenance")
    # Existing review interface is the single selection gate. Do not allow conflicting overrides.
    if "reviews" in request or "require_accepted" in request: raise ValueError("gate owns review status")
    index={r["card_id"]:r for r in audit_provenance(records)["records"]}
    reviews=[{"card_id":cid,"status":("accepted" if cid in g["eligible"] else "rejected"),
              "note":index[cid]["note"] if cid in index else "No provenance"} for cid in sorted(set(g["eligible"]+g["excluded"]))]
    d=build(**request,reviews=reviews,require_accepted=True)
    return {"delivery":d,"gate":g,"evidence":delivery_evidence(d,records),"audit":evaluate(d)}

def main():
    import argparse,json
    p=argparse.ArgumentParser()
    p.add_argument("--request",required=True)
    p.add_argument("--provenance",required=True)
    p.add_argument("--mode",choices=["accepted","documented"],default="accepted")
    a=p.parse_args()
    try:
        with open(a.request,encoding="utf-8") as f: req=json.load(f)
        with open(a.provenance,encoding="utf-8") as f: records=json.load(f)
        print(json.dumps(deliver(req,records,a.mode),ensure_ascii=False,indent=2))
    except (ValueError,TypeError,OSError) as e: p.error(str(e))
if __name__=="__main__": main()
