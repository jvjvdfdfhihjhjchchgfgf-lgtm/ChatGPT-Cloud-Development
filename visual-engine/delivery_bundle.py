"""Export a gated delivery as deterministic JSON artifacts."""
import argparse,json
from pathlib import Path
from evidence_gate import deliver
from quality_gate import check
from delivery_manifest import manifest

def bundle(request,records=(),mode="accepted",require_full=True,min_roles=1):
    result=deliver(request,records,mode)
    quality=check(result,require_full,min_roles)
    return {"delivery.json":result,"quality.json":quality,"manifest.json":manifest(result)}

def write_bundle(parts,directory):
    directory=Path(directory)
    directory.mkdir(parents=True,exist_ok=True)
    for name,value in sorted(parts.items()):
        if name not in ("delivery.json","quality.json","manifest.json"): raise ValueError("invalid output name")
        (directory/name).write_text(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+"\n",encoding="utf-8")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--request",required=True)
    p.add_argument("--provenance",required=True)
    p.add_argument("--output",required=True)
    p.add_argument("--mode",choices=["accepted","documented"],default="accepted")
    p.add_argument("--allow-shortfall",action="store_true")
    p.add_argument("--min-roles",type=int,default=1)
    a=p.parse_args()
    def read(path):
        with open(path,encoding="utf-8") as f: return json.load(f)
    try:
        parts=bundle(read(a.request),read(a.provenance),a.mode,not a.allow_shortfall,a.min_roles)
        write_bundle(parts,a.output)
        print(json.dumps(parts["quality.json"],ensure_ascii=False,indent=2))
        if not parts["quality.json"]["passed"]: raise SystemExit(1)
    except (ValueError,TypeError,OSError,KeyError) as e: p.error(str(e))
if __name__=="__main__": main()
