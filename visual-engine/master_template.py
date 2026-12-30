"""Compile an inspectable, copy-ready master template from a planned variant."""
from creative_planner import plan
import argparse
import json

def build(subject, profile="poster", keywords=(), count=3):
    planning = plan(subject, profile, keywords, count)
    templates = []
    for n, variant in enumerate(planning["variants"], 1):
        c = variant["composition"]
        text = ("【视觉工程母模板｜" + str(n) + "】\n" + c["prompt"] +
                "\n【创意策略】将辅助卡片限定在" + variant["strategy"] +
                "角色；不将研究机制直接等同于真实物理性能。\n"
                "【输出约束】保持主体辨识度，避免无意义堆叠、乱码、水印与重复元素。")
        templates.append({"variant": n, "strategy": variant["strategy"], "prompt": text,
                          "provenance": c["provenance"], "evaluation": variant["evaluation"]})
    return {"subject": subject, "profile": profile, "templates": templates, "notice": planning["notice"]}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--subject", required=True)
    p.add_argument("--profile", default="poster")
    p.add_argument("--keyword", action="append", default=[])
    p.add_argument("--count", type=int, default=3)
    p.add_argument("--format", choices=["json", "text"], default="json")
    a = p.parse_args()
    try:
        result = build(a.subject, a.profile, a.keyword, a.count)
    except ValueError as e:
        p.error(str(e))
    if a.format == "text":
        print("\n\n".join(t["prompt"] for t in result["templates"]))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
if __name__ == "__main__":
    main()
