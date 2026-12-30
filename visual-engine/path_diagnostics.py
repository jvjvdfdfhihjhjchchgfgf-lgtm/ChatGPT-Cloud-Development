"""Explainable diagnostics for ranked creative paths."""
import argparse
import json
from weighted_decision import rank
from compatibility import analyze

def diagnose(brief, reviews=(), weights=None, tags=None):
    result = rank(brief, reviews, weights)
    tags = {} if tags is None else tags
    if not isinstance(tags, dict):
        raise ValueError("tags must map secondary card IDs to role tags")
    known = {t["secondary_card"] for t in result["templates"]}
    if set(tags) - known:
        raise ValueError("tags refer to an unselected secondary card")
    for t in result["templates"]:
        card = t["secondary_card"]
        t["compatibility"] = analyze(tags.get(card, {}))
        t["compatibility"]["coverage"] = "provided" if card in tags else "not_provided"
        t["diagnostics"] = []
        if card not in tags:
            t["diagnostics"].append("未提供显式标签，兼容性未知。")
        if t["compatibility"]["has_errors"]:
            t["diagnostics"].append("存在预设硬冲突，需人工处理后再使用。")
        if any(x["status"] != "accepted" for x in t["reviews"]):
            t["diagnostics"].append("部分证据尚未由调用者标记为 accepted。")
        if not t["structural_pass"]:
            t["diagnostics"].append("结构检查未通过。")
    result["diagnostic_notice"] = "诊断不改变排序或自动修复；未提供标签不等于兼容。"
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("brief")
    p.add_argument("--reviews")
    p.add_argument("--weights")
    p.add_argument("--tags", help="JSON file keyed by selected secondary card ID")
    a=p.parse_args()
    def read(path, default):
        if not path: return default
        with open(path, encoding="utf-8") as f: return json.load(f)
    try:
        print(json.dumps(diagnose(read(a.brief, {}), read(a.reviews, []),
            json.loads(a.weights) if a.weights else None, read(a.tags, {})), ensure_ascii=False, indent=2))
    except (ValueError, OSError) as e: p.error(str(e))
if __name__ == "__main__": main()
