"""Deterministic structural delivery audit; not aesthetic evaluation."""
import argparse
import hashlib
import json
from collections import Counter
from asset_delivery import build

def evaluate(delivery):
    templates = delivery["templates"]
    ids = [t["secondary_card"] for t in templates]
    roles = Counter(t["role"] for t in templates)
    domains = Counter(t["domain"] for t in templates)
    limits = delivery["search_diagnostics"].get("diversity_limits", {})
    checks = {
        "count_consistent": len(templates) == delivery["produced"] <= delivery["requested"],
        "unique_secondary": len(ids) == len(set(ids)),
        "nonempty_prompts": all(bool(t["prompt"].strip()) for t in templates),
        "role_limit": not limits.get("per_role") or all(n <= limits["per_role"] for n in roles.values()),
        "domain_limit": not limits.get("per_domain") or all(n <= limits["per_domain"] for n in domains.values()),
        "numbering": [t["number"] for t in templates] == list(range(1,len(templates)+1)),
    }
    canonical = json.dumps(delivery, ensure_ascii=False, sort_keys=True, separators=(",",":"))
    return {"structural_pass": all(checks.values()), "checks": checks,
            "sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
            "role_counts": dict(sorted(roles.items())), "domain_counts": dict(sorted(domains.items())),
            "unfilled": delivery["requested"]-len(templates),
            "warning": "结构检查与内容指纹不代表审美质量、事实核验或语义一致性。"}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--request",required=True)
    a=p.parse_args()
    try:
        with open(a.request,encoding="utf-8") as f: request=json.load(f)
        result=evaluate(build(**request))
        print(json.dumps(result,ensure_ascii=False,indent=2))
        if not result["structural_pass"]: raise SystemExit(1)
    except (ValueError,OSError,TypeError) as e: p.error(str(e))
if __name__=="__main__": main()
