"""Portable brief export with provenance and review boundaries."""
import json
from pathlib import Path
def render(bundle):
    draft=bundle["draft"]
    prompt=draft.get("revised_prompt",draft["original"]["composition"]["prompt"])
    lines=["# 视觉创意简报","","## 提示词","",prompt,"","## 研究参考"]
    for e in bundle["research"]:
        c=e["card"]
        lines.extend(["","### "+c["name"]+" / "+e["role"],"- 事实："+c["fact"],"- 机制："+c["mechanism"],"- 转译："+c["translation"],"- 边界："+c["limit"],"- 来源："+c["source"]])
    lines.extend(["","## 待审查冲突"])
    for v in draft["original"]["constraint_review"]["findings"]:
        lines.append("- "+v["dimension"]+": "+v["repair_plan"])
    lines.extend(["","## 说明",bundle["notice"],"修正建议不代表冲突已经解决。"])
    return "\n".join(lines)+"\n"
def write(bundle,directory):
    p=Path(directory); p.mkdir(parents=True,exist_ok=True)
    (p/"brief.md").write_text(render(bundle),encoding="utf-8")
    (p/"brief.json").write_text(json.dumps(bundle,ensure_ascii=False,indent=2),encoding="utf-8")
