"""Structured creative brief to evidence-gated master templates."""
import argparse
import json
from production import produce
from compiler import PROFILES

def run(brief, reviews=()):
    if not isinstance(brief, dict):
        raise ValueError("brief must be an object")
    allowed = {"subject", "profile", "keywords", "count", "require_accepted", "must", "avoid"}
    if set(brief) - allowed:
        raise ValueError("unknown brief fields")
    subject = brief.get("subject")
    profile = brief.get("profile", "poster")
    keywords = brief.get("keywords", [])
    must, avoid = brief.get("must", []), brief.get("avoid", [])
    for values in (keywords, must, avoid):
        if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
            raise ValueError("keywords, must and avoid must be lists of nonempty strings")
    if not isinstance(subject, str) or not subject or profile not in PROFILES:
        raise ValueError("subject and valid profile required")
    if type(brief.get("require_accepted", False)) is not bool:
        raise ValueError("require_accepted must be boolean")
    result = produce(subject, profile, keywords, brief.get("count", 3), reviews,
                     brief.get("require_accepted", False))
    for t in result["templates"]:
        t["prompt"] += "\n【必需元素】" + ("、".join(must) or "保持主体辨识度")
        t["prompt"] += "\n【排除元素】" + ("、".join(avoid) or "水印、乱码、无意义堆叠")
        t["prompt"] += "\n【执行约束】保留主体；辅助语言仅服务其指定角色。"
    return dict(result, brief=brief, notice="结构化约束注入，不保证模型遵循；证据状态由调用者提供。")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("brief", help="JSON brief path")
    p.add_argument("--reviews")
    a = p.parse_args()
    try:
        with open(a.brief, encoding="utf-8") as f:
            brief = json.load(f)
        reviews = []
        if a.reviews:
            with open(a.reviews, encoding="utf-8") as f:
                reviews = json.load(f)
        print(json.dumps(run(brief, reviews), ensure_ascii=False, indent=2))
    except (ValueError, OSError) as e:
        p.error(str(e))

if __name__ == "__main__":
    main()
