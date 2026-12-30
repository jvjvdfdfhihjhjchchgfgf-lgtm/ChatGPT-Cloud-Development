"""Explicit role-tag compatibility and non-destructive diagnostics."""
from conflicts import review

def analyze(role_tags):
    if not isinstance(role_tags, dict) or any(not isinstance(k, str) or not isinstance(v, dict) for k,v in role_tags.items()):
        raise ValueError("role_tags must map role names to dimension tags")
    merged = {}
    for role, dimensions in role_tags.items():
        review(dimensions)  # validate even if no conflict
        for dim, tags in dimensions.items():
            for tag in tags:
                merged.setdefault(dim, {}).setdefault(tag, []).append(role)
    result = review({dim: list(tags) for dim,tags in merged.items()})
    findings = []
    for finding in result["findings"]:
        origins = {tag: sorted(set(merged[finding["dimension"]][tag])) for tag in finding["tags"]}
        findings.append(dict(finding, origins=origins))
    return {"findings": findings, "has_errors": result["has_errors"],
            "notice": "Only caller-supplied tags and preset rules; no semantic inference or automatic repair."}
