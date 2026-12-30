"""Deterministic visual prompt compiler."""
import argparse
import json
from director import catalog

PROFILES = {
    "poster": ("9:16", "主体居中偏上，前中后景分层，保留标题留白", "主光塑形，边缘光分离轮廓"),
    "concept": ("16:9", "广角环境叙事，清晰主次与尺度参照", "环境光与局部光源形成层次"),
    "product": ("1:1", "产品主体清晰，三分之四视角，背景简洁", "大面积柔光与可控高光展示材质"),
}

def compile_prompt(records, structure, language, profile="poster"):
    if profile not in PROFILES:
        raise ValueError("unknown profile")
    index = {a["asset_id"]: a for a in records}
    if structure not in index or language not in index:
        raise ValueError("unknown asset id")
    a, b = index[structure], index[language]
    if a["domain"] == b["domain"]:
        raise ValueError("choose different domains")
    aspect, camera, light = PROFILES[profile]
    af, bf = a["visual_features"], b["visual_features"]
    if not af or not bf:
        raise ValueError("missing visual features")
    sections = {
        "主体结构": f"以{a['name']}为结构原型，采用{'、'.join(af)}。",
        "跨域语言": f"将{b['name']}的{'、'.join(bf)}转译为表面纹理与空间节奏，不替代主体结构。",
        "构图镜头": camera + "。",
        "光影": light + "。",
        "约束": "保持结构可辨、材质层次清楚；避免无意义堆叠、文字水印与视觉噪声。",
    }
    prompt = f"原创视觉概念｜{a['name']} × {b['name']}｜{aspect}\n" + "\n".join(f"{k}：{v}" for k,v in sections.items())
    return {"type": "compiled_prompt", "profile": profile, "aspect": aspect,
            "inputs": [structure, language], "sections": sections, "prompt": prompt,
            "provenance": [{"asset_id": x["asset_id"], "review_status": x.get("review_status", "未评审"),
                            "source_notes": x["source_notes"]} for x in (a,b)],
            "notice": "规则生成草案；来源注释不等于审核通过，需人工评审。"}

def evaluate(result):
    """Structural checks only, not an aesthetic or factual quality score."""
    sections = result.get("sections", {})
    checks = {
        "required_sections": all(bool(sections.get(k)) for k in ("主体结构", "跨域语言", "构图镜头", "光影", "约束")),
        "aspect_supported": result.get("aspect") in {p[0] for p in PROFILES.values()},
        "two_distinct_inputs": len(set(result.get("inputs", []))) == 2,
        "provenance_present": len(result.get("provenance", [])) == 2,
        "prompt_present": bool(result.get("prompt")),
    }
    return {"checks": checks, "structural_pass": all(checks.values()),
            "notice": "仅检查结构完整性，不评价审美、科学正确性或图像生成效果。"}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("structure")
    parser.add_argument("language")
    parser.add_argument("--profile", choices=PROFILES, default="poster")
    args = parser.parse_args()
    try:
        result = compile_prompt(catalog(), args.structure, args.language, args.profile)
    except ValueError as e:
        parser.error(str(e))
    result["evaluation"] = evaluate(result)
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
