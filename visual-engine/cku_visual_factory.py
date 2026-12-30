"""Generate reviewable visual-mapping candidates from the public CKU subset.

These are deterministic design derivations from public definitions/names. They
are queued for review and must not be counted as formal visual assets.
"""
import argparse
import json
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent
PUBLIC_DB = ROOT / "build" / "cku-public.sqlite"
OUTPUT = ROOT / "data" / "cku-public" / "visual_candidates_auto.jsonl"
QUOTAS = {"04": 30, "05": 25, "03": 20, "49": 5, "10": 4, "11": 2, "18": 2}

# keyword -> (feature phrase, dimension)
RULES = {
    "color": ("局部色彩/色素分布", "color"), "pigment": ("局部色素色块", "color"),
    "crystal": ("晶面与晶格边界", "form"), "crystalline": ("晶面与晶格边界", "form"),
    "fiber": ("纤维/丝状纹理", "surface"), "fibre": ("纤维/丝状纹理", "surface"),
    "pattern": ("重复纹样与排列", "composition"), "light": ("透光与光束层次", "light"),
    "surface": ("界面与表层纹理", "surface"), "membrane": ("薄膜/膜层边界", "material"),
    "flower": ("花冠与花瓣层叠", "form"), "petal": ("花瓣薄透层", "surface"),
    "leaf": ("叶脉与叶缘轮廓", "form"), "bone": ("骨架与孔隙结构", "form"),
    "skeleton": ("骨架与孔隙结构", "form"), "muscle": ("纤维束与张力线", "form"),
    "virus": ("表面突起与衣壳轮廓", "form"), "bacteria": ("菌体轮廓与群体排列", "form"),
    "cell": ("细胞边界与内部层次", "internal_structure"), "molecule": ("分子结构与颗粒层次", "form"),
    "acid": ("分子结构/晶体颗粒", "form"), "salt": ("晶粒与粉末表面", "surface"),
    "protein": ("折叠链与表面层次", "surface"), "enzyme": ("分子结构/颗粒层次", "form"),
    "blood": ("流动液体与红色层次", "color"), "skin": ("表层纹理与褶皱", "surface"),
    "eye": ("光学透镜与膜层", "optics"), "retina": ("层状感光界面", "internal_structure"),
    "neuron": ("分支网络与节点", "geometry"), "shell": ("螺旋/层状壳体", "form"),
    "wood": ("木纹/年轮纹理", "surface"), "seed": ("种皮与颗粒形态", "form"),
    "root": ("根系分叉结构", "geometry"), "spore": ("球形颗粒与散布", "scale"),
    "filament": ("细丝网络", "form"), "layer": ("层叠结构", "space"),
    "tube": ("管状通道与截面", "form"), "pore": ("孔洞/筛孔结构", "surface"),
    "network": ("连接网络与节点", "geometry"), "branch": ("分叉结构", "geometry"),
    "sphere": ("球形颗粒与轮廓", "form"), "rod": ("杆状轮廓与排列", "form"),
    "spiral": ("螺旋曲线与节奏", "geometry"), "granule": ("颗粒堆积与表面", "surface"),
    "mineral": ("矿物晶面与层理", "surface"), "glass": ("透明层与折射高光", "optics"),
    "metal": ("金属表面与高光", "material"), "polymer": ("柔性链段与表面", "material"),
    "ceramic": ("釉面/脆性断面", "surface"), "fabric": ("织物经纬与褶皱", "surface"),
    "textile": ("织物经纬与褶皱", "surface"), "gem": ("切面与内部反射", "optics"),
    "silver": ("冷白金属高光", "material"), "gold": ("暖金金属高光", "material"),
}
DOMAIN_FALLBACK = {
    "04": [("微观尺度", "scale"), ("有机边界", "form"), ("组织层次", "internal_structure")],
    "05": [("解剖层次", "internal_structure"), ("透射光", "light"), ("精密结构", "form")],
    "03": [("分子结构", "form"), ("半透明层", "material"), ("高光反射", "light")],
    "10": [("材料截面", "surface"), ("层叠结构", "space"), ("表面反射", "light")],
    "11": [("光束", "light"), ("色散", "optics"), ("镜面反射", "optics")],
    "18": [("切面高光", "light"), ("镶嵌边界", "surface"), ("金属反射", "material")],
    "49": [("制造接缝", "surface"), ("结构层次", "space"), ("材料表面", "material")],
}
PALETTES = {
    "04": ["#081014", "#184A45", "#6FC7B6", "#D5B46A", "#F1E7D5"],
    "05": ["#071018", "#123047", "#5FA8C9", "#E8B75A", "#E8F0F2"],
    "03": ["#08090C", "#1D2638", "#7C9CFF", "#E6B45A", "#F4F1E8"],
    "10": ["#111111", "#3B3A35", "#A88B5A", "#D9D2C0", "#F4F0E6"],
    "11": ["#030406", "#101B2E", "#5B8CFF", "#F2C14E", "#F4F1E8"],
    "18": ["#0C0906", "#3D2A1A", "#B58B4A", "#E6D7B5", "#F5F0E6"],
    "49": ["#0C1014", "#28343B", "#7796A0", "#D2A25A", "#F0EEE8"],
}
USE_DOMAINS = {
    "04": ["科普视觉", "生物材料概念", "展览图形"], "05": ["医学可视化", "健康传播", "展览装置"],
    "03": ["科学可视化", "材料广告", "概念海报"], "10": ["材料研究", "产品视觉", "工艺广告"],
    "11": ["光学材料", "舞台视觉", "科学传播"], "18": ["珠宝广告", "工艺研究", "高级定制"],
    "49": ["工业设计", "制造品牌", "产品广告"],
}
LIGHTING = {
    "04": "暗场透射光与侧向轮廓光", "05": "内部透射光与冷色边缘光",
    "03": "单束强光与透明介质折射", "10": "柔和侧光与表面高光",
    "11": "暗场单束光与光谱色散", "18": "窄束聚光与宝石内部反射",
    "49": "柔和工业侧光与接缝阴影",
}
COMPOSITION = {
    "04": "微观主体居中，尺度参照与负空间", "05": "剖面/分层主体居中，结构清晰",
    "03": "分子或晶格主体居中，光束引导视线", "10": "材料截面特写，表面纹理形成节奏",
    "11": "对角线光路，中心暗场", "18": "单件珠宝特写，切面高光为焦点",
    "49": "产品结构剖面，接缝与材质层次为焦点",
}


def _features(row):
    text = (row["name_en"] + " " + row["definition_en"]).lower()
    features = []
    tags = []
    for keyword, (phrase, tag) in RULES.items():
        if keyword in text and phrase not in features:
            features.append(phrase)
            tags.append(tag)
    if len(features) < 2:
        for phrase, tag in DOMAIN_FALLBACK.get(row["primary_domain"], []):
            if phrase not in features:
                features.append(phrase)
                tags.append(tag)
    return features[:5], list(dict.fromkeys(tags))


def _select(db_path, limit=88):
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    existing = set()
    curated = ROOT / "data" / "cku-public" / "visual_candidates.jsonl"
    if curated.exists():
        for line in curated.read_text(encoding="utf-8").splitlines():
            if line.strip():
                existing.add(json.loads(line)["source_asset_id"])
    selected = []
    seen_names = set()
    for domain, quota in QUOTAS.items():
        rows = con.execute(
            "SELECT asset_id,name_zh,name_en,primary_domain,definition_en,source_ids,source_licenses FROM cku_assets WHERE public_safe=1 AND primary_domain=? ORDER BY asset_id",
            (domain,),
        ).fetchall()
        scored = []
        for row in rows:
            if row["asset_id"] in existing or not row["name_en"]:
                continue
            name = row["name_en"].strip().lower()
            if name in seen_names:
                continue
            features, tags = _features(row)
            hits = sum(1 for keyword in RULES if keyword in (name + " " + row["definition_en"]).lower())
            scored.append((hits, len(features), row["asset_id"], row))
        scored.sort(key=lambda item: (-item[0], -item[1], item[2]))
        picked = 0
        for hits, _, asset_id, row in scored:
            if picked >= quota:
                break
            name = row["name_en"].strip().lower()
            if name in seen_names:
                continue
            features, tags = _features(row)
            if not features:
                continue
            seen_names.add(name)
            selected.append((row, features, tags))
            picked += 1
    con.close()
    return selected[:limit]


def build(db_path=PUBLIC_DB, output=OUTPUT, limit=88):
    selected = _select(db_path, limit)
    if len(selected) < limit:
        raise ValueError(f"only found {len(selected)} auto candidates; need {limit}")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for number, (row, features, tags) in enumerate(selected, 1):
        domain = row["primary_domain"]
        palette = PALETTES.get(domain, ["#101418", "#2C3E50", "#7C9CFF", "#E6B45A", "#F4F1E8"])
        fact = (row["definition_en"] or "").strip()[:280]
        if not fact:
            fact = "Public CKU record identifies this material/compound; no definition text is present in this row."
        mapping = {
            "mapping_id": f"CVA-{number:03d}",
            "source_asset_id": row["asset_id"],
            "source_name_en": row["name_en"],
            "source_ids": json.loads(row["source_ids"]),
            "source_license": json.loads(row["source_licenses"]),
            "source_fact": fact,
            "visual_feature_origin": "design_derivation",
            "visual_features": features,
            "dimension_tags": tags,
            "structural_rule": f"以{features[0]}作为主体识别点，{features[1]}作为次级结构；保持单一视觉中心。",
            "visual_language": f"{'；'.join(features)}；色板 {' '.join(palette)}；光照：{LIGHTING.get(domain, '柔和侧光')}；构图：{COMPOSITION.get(domain, '主体居中')}",
            "color_palette": palette,
            "lighting": LIGHTING.get(domain, "柔和侧光"),
            "composition": COMPOSITION.get(domain, "主体居中，留出负空间"),
            "prompt": f"以{row['name_en']}为知识锚点，呈现{'、'.join(features[:3])}，{LIGHTING.get(domain, '柔和侧光')}，{COMPOSITION.get(domain, '主体居中')}，色板 {' '.join(palette)}，高级科学/材质视觉，主体清晰，细节可读，避免无意义文字和水印",
            "negative_prompt": "无意义文字、水印、无关联元素堆叠、过度饱和、塑料感、卡通化",
            "visual_use_domains": USE_DOMAINS.get(domain, ["概念设计"]),
            "validation_status": "auto_candidate",
            "review_status": "pending_review",
            "not_formal_asset": True,
            "limitations": "自动候选：由公开定义关键词和规则生成；视觉特征为设计推演，不是来源事实；未人工审核，不计正式视觉资产。",
            "created_at": "2026-12-30T20:30:00Z",
        }
        lines.append(json.dumps(mapping, ensure_ascii=False))
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"candidates": len(lines), "output": str(output), "status": "auto_candidate", "formal_assets": 0}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=PUBLIC_DB)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--limit", type=int, default=88)
    args = parser.parse_args(argv)
    try:
        result = build(args.db, args.output, args.limit)
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
