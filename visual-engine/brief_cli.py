"""Generate a portable brief from an explicit JSON request."""
import argparse,json
from director import catalog
from research_bridge import build
from export_bundle import write
def run(request,output):
    required={"assignments","tags","research_roles"}
    if not isinstance(request,dict) or not required<=set(request) or set(request)-required-{"approved_ids"}: raise ValueError("invalid request fields")
    b=build(catalog(),request["assignments"],request["tags"],request["research_roles"],request.get("approved_ids"))
    write(b,output)
    return b
def main():
    p=argparse.ArgumentParser()
    p.add_argument("request"); p.add_argument("--output",default="build/brief")
    a=p.parse_args()
    try:
        with open(a.request,encoding="utf-8") as fp: request=json.load(fp)
        run(request,a.output)
    except (ValueError,OSError,TypeError,KeyError) as e: p.error(str(e))
if __name__=="__main__": main()
