"""Compose original design seeds; no factual verification or image generation."""
import argparse
import json
from pathlib import Path
from core import load_assets

ROOT = Path(__file__).resolve().parent

def catalog():
    return {a["asset_id"]: a for a in load_assets(ROOT / "assets") if a["asset_id"].startswith("CX")}

def compose(subject, structure, material, assets=None):
    assets = catalog() if assets is None else assets
    ids = (subject, structure, material)
    if len(set(ids)) != 3:
        raise ValueError("three distinct assets required")
    try:
        selected = [assets[i] for i in ids]
    except KeyError as exc:
        raise ValueError("unknown asset: " + str(exc)) from exc
    if len({a["domain"] for a in selected}) < 3:
        raise ValueError("three distinct domains required")
    roles = dict(zip(("subject", "structure", "material"), selected))
    s, g, m = selected
    prompt = (f"原创视觉概念：{s['name']}。主体：{s['visual_features'][0]}。"
              f"结构借鉴：{g['name']}，{g['visual_features'][0]}；{g['visual_features'][1]}。"
              f"材质语言借鉴：{m['name']}，{m['visual_features'][0]}；{m['visual_features'][1]}。"
              "建立清晰主次，保持空间连接与光照一致，避免元素简单堆叠。")
    return {"prompt": prompt, "roles": {k: {"id": a["asset_id"], "domain": a["domain"],
            "status": a["research_status"]} for k, a in roles.items()},
            "limitations": ["确定性模板；非独立研究验证", "需人工检查结构、材质与审美适配"]}

def main():
    p = argparse.ArgumentParser()
    for role in ("subject", "structure", "material"):
        p.add_argument("--" + role, required=True)
    args = p.parse_args()
    try:
        print(json.dumps(compose(args.subject, args.structure, args.material), ensure_ascii=False, indent=2))
    except ValueError as exc:
        p.error(str(exc))

if __name__ == "__main__":
    main()
