"""Reproducible delivery manifests and comparison."""
import hashlib,json
from delivery_eval import evaluate

def digest(value):
    raw=json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()

def manifest(result):
    d=result["delivery"]
    a=evaluate(d)
    rows=[]
    for t in d["templates"]:
        rows.append({"number":t["number"],"secondary_card":t["secondary_card"],
                     "role":t["role"],"domain":t["domain"],"prompt_sha256":digest(t["prompt"])})
    return {"schema":"visual-delivery-manifest/1","subject":d["subject"],
            "requested":d["requested"],"produced":d["produced"],"templates":rows,
            "delivery_sha256":a["sha256"],"gate_sha256":digest(result["gate"]),
            "evidence_sha256":digest(result["evidence"]),"structural_pass":a["structural_pass"]}

def compare(before,after):
    if before.get("schema")!="visual-delivery-manifest/1" or after.get("schema")!="visual-delivery-manifest/1":
        raise ValueError("unsupported manifest schema")
    keys=sorted(set(before)|set(after))
    return {"identical":before==after,"changed_fields":[k for k in keys if before.get(k)!=after.get(k)]}

def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--request",required=True)
    p.add_argument("--provenance",required=True)
    p.add_argument("--mode",choices=["accepted","documented"],default="accepted")
    p.add_argument("--compare")
    a=p.parse_args()
    def read(path):
        with open(path,encoding="utf-8") as f: return json.load(f)
    try:
        from evidence_gate import deliver
        m=manifest(deliver(read(a.request),read(a.provenance),a.mode))
        print(json.dumps(compare(read(a.compare),m) if a.compare else m,ensure_ascii=False,indent=2))
    except (ValueError,TypeError,OSError,KeyError) as e: p.error(str(e))
if __name__=="__main__": main()
