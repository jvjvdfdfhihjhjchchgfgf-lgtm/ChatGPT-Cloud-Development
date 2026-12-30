"""Reproducible local batch export. No network or deployment."""
import hashlib,json,zipfile
from pathlib import Path
from scoped_delivery import run,diagnose

def encode(value):
    return (json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")

def build_batch(jobs, records, scope, mode="accepted", require_full=True, min_roles=1):
    if not isinstance(jobs,list) or not jobs: raise ValueError("jobs must be a nonempty list")
    ids=set()
    for job in jobs:
        if not isinstance(job,dict) or set(job)!={"id","request"}: raise ValueError("invalid job")
        key=job["id"]
        if not isinstance(key,str) or not key or not all(c.isascii() and (c.isalnum() or c in "-_") for c in key) or key in ids:
            raise ValueError("invalid or duplicate job id")
        ids.add(key)
    parts={}; rows=[]
    for job in sorted(jobs,key=lambda j:j["id"]):
        key=job["id"]; req=job["request"]
        diag=diagnose(req,records,scope,mode)
        if not diag["subject_eligible"]:
            rows.append({"id":key,"passed":False,"reason":diag["reason"]})
            parts[key+"/diagnostic.json"]=diag
            continue
        try:
            result=run(req,records,scope,mode,require_full,min_roles)
            q=result["quality"]
            parts[key+"/result.json"]=result
            rows.append({"id":key,"passed":q["passed"],"failed":q["failed"]})
        except (ValueError,TypeError,KeyError) as e:
            rows.append({"id":key,"passed":False,"reason":"invalid_request","detail":str(e)})
    summary={"passed":all(r["passed"] for r in rows),"jobs":rows}
    parts["summary.json"]=summary
    return parts

def write_zip(parts,path):
    # Fixed metadata and stored entries avoid timestamp/compressor variability.
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(path,"w",compression=zipfile.ZIP_STORED) as z:
        for name,value in sorted(parts.items()):
            if not name or name.startswith("/") or "\\" in name or any(p in ("",".","..") for p in name.split("/")):
                raise ValueError("invalid archive path")
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644 << 16
            z.writestr(info,encode(value))
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--jobs",required=True); p.add_argument("--provenance",required=True)
    p.add_argument("--scope",required=True); p.add_argument("--output",required=True)
    p.add_argument("--mode",choices=["accepted","documented"],default="accepted")
    p.add_argument("--allow-shortfall",action="store_true"); p.add_argument("--min-roles",type=int,default=1)
    a=p.parse_args()
    try:
        jobs=json.loads(Path(a.jobs).read_text(encoding="utf-8"))
        records=json.loads(Path(a.provenance).read_text(encoding="utf-8"))
        parts=build_batch(jobs,records,a.scope,a.mode,not a.allow_shortfall,a.min_roles)
        digest=write_zip(parts,a.output)
        print(json.dumps({"sha256":digest,"summary":parts["summary.json"]},ensure_ascii=False,indent=2))
        if not parts["summary.json"]["passed"]: raise SystemExit(1)
    except (ValueError,TypeError,OSError,KeyError) as e: p.error(str(e))
if __name__=="__main__": main()
