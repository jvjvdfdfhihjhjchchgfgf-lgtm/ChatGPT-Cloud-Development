"""Optional structured review provenance; declarations are not verification."""
import re
from datetime import date
from urllib.parse import urlparse
from atom_engine import cards

def audit_provenance(records=()):
    if not isinstance(records,(list,tuple)): raise ValueError("records must be a list")
    catalog={c["id"]:c for c in cards()}
    seen=set()
    rows=[]
    for r in records:
        if not isinstance(r,dict): raise ValueError("invalid record")
        cid=r.get("card_id")
        if not isinstance(cid,str) or cid not in catalog or cid in seen: raise ValueError("unknown or duplicate card")
        for key in ("reviewer","date","scope","reference","status","note"):
            if not isinstance(r.get(key),str) or not r[key].strip(): raise ValueError("missing "+key)
        if r["status"] not in ("pending","accepted","rejected"): raise ValueError("invalid status")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}",r["date"]): raise ValueError("invalid date")
        date.fromisoformat(r["date"])
        u=urlparse(r["reference"])
        if u.scheme!="https" or not u.hostname or u.username or u.password: raise ValueError("reference must be public HTTPS URL")
        seen.add(cid)
        rows.append({k:r[k] for k in ("card_id","reviewer","date","scope","reference","status","note")})
    return {"records":sorted(rows,key=lambda r:r["card_id"]),
            "missing":sorted(set(catalog)-seen),
            "notice":"审核声明及引用地址仅做格式检查，不证明身份、来源真实性或事实正确。"}

def delivery_evidence(delivery, records=()):
    report=audit_provenance(records)
    index={r["card_id"]:r for r in report["records"]}
    rows=[]
    for t in delivery["templates"]:
        ids=sorted({delivery["subject"],t["secondary_card"]})
        rows.append({"number":t["number"],"cards":[
            {"card_id":i,"declared_status":index[i]["status"] if i in index else "unrecorded",
             "has_provenance":i in index} for i in ids]})
    return {"templates":rows,"missing_review_cards":sorted({c["card_id"] for row in rows for c in row["cards"] if not c["has_provenance"]}),
            "notice":report["notice"]}

def main():
    import argparse,json
    from asset_delivery import build
    p=argparse.ArgumentParser()
    p.add_argument("--request",required=True)
    p.add_argument("--provenance",required=True)
    a=p.parse_args()
    try:
        with open(a.request,encoding="utf-8") as f: request=json.load(f)
        with open(a.provenance,encoding="utf-8") as f: records=json.load(f)
        print(json.dumps(delivery_evidence(build(**request),records),ensure_ascii=False,indent=2))
    except (ValueError,TypeError,OSError) as e: p.error(str(e))
if __name__=="__main__": main()
