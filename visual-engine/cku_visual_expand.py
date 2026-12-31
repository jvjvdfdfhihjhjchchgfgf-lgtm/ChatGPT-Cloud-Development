"""Generate the second wave of public-CKU visual candidates (101-300).

These are deterministic design derivations from public definitions/names. They
remain `auto_candidate` / `pending_review` until an explicit human batch review.
"""
import argparse
import json
from pathlib import Path
import re
import sqlite3

from cku_visual_factory import RULES as BASE_RULES

ROOT = Path(__file__).resolve().parent
PUBLIC_DB = ROOT / "build" / "cku-public.sqlite"
OUTPUT = ROOT / "data" / "cku-public" / "visual_candidates_expansion.jsonl"
EXISTING = (
    ROOT / "data" / "cku-public" / "visual_candidates.jsonl",
    ROOT / "data" / "cku-public" / "visual_candidates_auto.jsonl",
)
QUOTAS = {"05": 45, "04": 45, "03": 30, "27": 25, "28": 15, "49": 15, "26": 10, "10": 8, "11": 4, "18": 2, "43": 1}
START_ID = 101
CREATED_AT = "2026-12-31T00:00:00Z"

RULES = dict(BASE_RULES)
RULES.update({
    "emotion": ("情绪色彩与心理张力", "mood"), "behavior": ("行为轨迹与重复节奏", "narrative"),
    "mind": ("意识空间与内省氛围", "atmosphere"), "memory": ("记忆层叠与时间痕迹", "time_state"),
    "perception": ("感知界面与注意力焦点", "composition"), "stress": ("张力线与压迫空间", "composition"),
    "culture": ("文化符号与仪式构图", "cultural_semantics"), "ritual": ("仪式性排列与象征物", "cultural_semantics"),
    "symbol": ("象征图形与隐喻层次", "cultural_semantics"), "myth": ("神话母题与叙事场景", "narrative"),
    "belief": ("观念符号与信仰空间", "cultural_semantics"), "society": ("群体关系与空间叙事", "narrative"),
    "philosoph": ("抽象概念与观念空间", "atmosphere"), "ethic": ("伦理张力与象征性构图", "narrative"),
    "logic": ("结构秩序与逻辑图形", "geometry"), "vital": ("生命意象与能量流动", "motion"),
    "geograph": ("地理地貌与空间层次", "space"), "landscape": ("地貌层理与远景层次", "space"),
    "island": ("岛屿轮廓与海岸线", "silhouette"), "river": ("河道曲线与流域层次", "geometry"),
    "mountain": ("山体轮廓与地质层理", "form"), "map": ("地图等高线与空间网络", "geometry"),
    "city": ("城市肌理与建筑轮廓", "environment"), "packaging": ("包装结构、折痕与接缝", "craft"),
    "machine": ("机械结构、接缝与金属高光", "craft"), "manufactur": ("制造结构、接缝与表面", "craft"),
    "metal": ("金属表面与高光", "material"), "glass": ("透明层与折射高光", "optics"),
    "crystal": ("晶面与晶格边界", "form"), "fabric": ("织物经纬与褶皱", "surface"),
    "pattern": ("重复纹样与排列", "composition"), "light": ("透光与光束层次", "light"),
    "color": ("局部色彩/色素分布", "color"), "pigment": ("局部色素色块", "color"),
    "surface": ("界面与表层纹理", "surface"), "layer": ("层叠结构", "space"),
    "network": ("连接网络与节点", "geometry"), "branch": ("分叉结构", "geometry"),
    "spiral": ("螺旋曲线与节奏", "geometry"), "sphere": ("球形颗粒与轮廓", "form"),
    "mineral": ("矿物晶面与层理", "surface"), "fiber": ("纤维/丝状纹理", "surface"),
    "cell": ("细胞边界与内部层次", "internal_structure"), "molecule": ("分子结构与颗粒层次", "form"),
    "bone": ("骨架与孔隙结构", "form"), "virus": ("表面突起与衣壳轮廓", "form"),
    "bacteria": ("菌体轮廓与群体排列", "form"), "enzyme": ("分子结构/颗粒层次", "form"),
})

DOMAIN_FALLBACK = {
    "04": [("微观尺度", "scale"), ("有机边界", "form"), ("组织层次", "internal_structure")],
    "05": [("解剖层次", "internal_structure"), ("透射光", "light"), ("精密结构", "form")],
    "03": [("分子结构", "form"), ("半透明层", "material"), ("高光反射", "light")],
    "27": [("心理意象", "mood"), ("情绪色彩", "color"), ("象征性空间", "atmosphere")],
    "28": [("文化符号", "cultural_semantics"), ("仪式性构图", "composition"), ("社会叙事层次", "narrative")],
    "49": [("制造接缝", "craft"), ("结构层次", "space"), ("材料表面", "material")],
    "26": [("抽象概念", "atmosphere"), ("象征性几何", "geometry"), ("观念空间", "space")],
    "10": [("材料截面", "surface"), ("层叠结构", "space"), ("表面反射", "light")],
    "11": [("光束", "light"), ("色散", "optics"), ("镜面反射", "optics")],
    "18": [("切面高光", "light"), ("镶嵌边界", "surface"), ("金属反射", "material")],
    "43": [("地理地貌", "environment"), ("地图等高线", "geometry"), ("空间层次", "space")],
}
PALETTES = {
    "04": ["#081014", "#184A45", "#6FC7B6", "#D5B46A", "#F1E7D5"],
    "05": ["#071018", "#123047", "#5FA8C9", "#E8B75A", "#E8F0F2"],
    "03": ["#08090C", "#1D2638", "#7C9CFF", "#E6B45A", "#F4F1E8"],
    "27": ["#120E18", "#2B1E3A", "#8E6BBF", "#E4B45A", "#F4EEE6"],
    "28": ["#140E0A", "#3A2418", "#B06A3C", "#E0C27A", "#F5EEDF"],
    "49": ["#0C1014", "#28343B", "#7796A0", "#D2A25A", "#F0EEE8"],
    "26": ["#0A0C12", "#20263A", "#8C9AD8", "#E2C27A", "#F4F1E8"],
    "10": ["#111111", "#3B3A35", "#A88B5A", "#D9D2C0", "#F4F0E6"],
    "11": ["#030406", "#101B2E", "#5B8CFF", "#F2C14E", "#F4F1E8"],
    "18": ["#0C0906", "#3D2A1A", "#B58B4A", "#E6D7B5", "#F5F0E6"],
    "43": ["#0A1214", "#1C3B3E", "#5E9E8E", "#D6B36A", "#EEF2EA"],
}
USE_DOMAINS = {
    "04": ["科普视觉", "生物材料概念", "展览图形"], "05": ["医学可视化", "健康传播", "展览装置"],
    "03": ["科学可视化", "材料广告", "概念海报"], "27": ["心理主题视觉", "观念短片", "展览装置"],
    "28": ["文化视觉", "社会叙事海报", "品牌叙事"], "49": ["工业设计", "制造品牌", "产品广告"],
    "26": ["观念艺术", "哲学主题海报", "实验影像"], "10": ["材料研究", "产品视觉", "工艺广告"],
    "11": ["光学材料", "舞台视觉", "科学传播"], "18": ["珠宝广告", "工艺研究", "高级定制"],
    "43": ["地理可视化", "环境传播", "地图艺术"],
}
LIGHTING = {
    "04": "暗场透射光与侧向轮廓光", "05": "内部透射光与冷色边缘光",
    "03": "单束强光与透明介质折射", "27": "柔和渐变光与心理暗角",
    "28": "暖色侧光与象征性阴影", "49": "柔和工业侧光与接缝阴影",
    "26": "低照度聚光与观念性留白", "10": "柔和侧光与表面高光",
    "11": "暗场单束光与光谱色散", "18": "窄束聚光与宝石内部反射",
    "43": "自然天光与地形阴影",
}
COMPOSITION = {
    "04": "微观主体居中，尺度参照与负空间", "05": "剖面/分层主体居中，结构清晰",
    "03": "分子或晶格主体居中，光束引导视线", "27": "中心人物/意象与留白，情绪引导视线",
    "28": "象征物与叙事层次并置，节奏排列", "49": "产品结构剖面，接缝与材质层次为焦点",
    "26": "抽象主体居中，几何秩序与观念留白", "10": "材料截面特写，表面纹理形成节奏",
    "11": "对角线光路，中心暗场", "18": "单件珠宝特写，切面高光为焦点",
    "43": "地貌或地图俯视，层次由近及远",
}


def _matches(text, keyword):
    return re.search(r"(?<![a-z])" + re.escape(keyword), text) is not None


def _features(row):
    text = ((row["name_en"] or "") + " " + (row["definition_en"] or "")).lower()
    features, tags = [], []
    for keyword, (phrase, tag) in RULES.items():
        if _matches(text, keyword) and phrase not in features:
            features.append(phrase)
            tags.append(tag)
    if len(features) < 2:
        for phrase, tag in DOMAIN_FALLBACK.get(row["primary_domain"], []):
            if phrase not in features:
                features.append(phrase)
                tags.append(tag)
    if not features:
        features.append("主体轮廓")
        tags.append("form")
    return features[:5], list(dict.fromkeys(tags))


def _existing_source_ids(extra_paths=()):
    existing = set()
    for path in (*EXISTING, *extra_paths):
        path = Path(path)
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                existing.add(json.loads(line)["source_asset_id"])
    return existing


def _select(db_path, quotas, extra_paths=()):
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    existing = _existing_source_ids(extra_paths)
    selected, seen_names = [], set()
    for domain, quota in quotas.items():
        rows = con.execute(
            "SELECT asset_id,name_zh,name_en,primary_domain,definition_en,source_ids,source_licenses "
            "FROM cku_assets WHERE public_safe=1 AND primary_domain=? ORDER BY asset_id",
            (domain,),
        ).fetchall()
        scored = []
        for row in rows:
            if row["asset_id"] in existing or not (row["name_en"] or "").strip():
                continue
            name = row["name_en"].strip().lower()
            if name in seen_names:
                continue
            text = name + " " + (row["definition_en"] or "").lower()
            features, tags = _features(row)
            hits = sum(1 for keyword in RULES if _matches(text, keyword))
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
        if picked < quota:
            con.close()
            raise ValueError(f"domain {domain} only found {picked} candidates; need {quota}")
    con.close()
    return selected


def build(db_path=PUBLIC_DB, output=OUTPUT, quotas=None, start_id=START_ID, extra_paths=(),
          created_at=CREATED_AT):
    quotas = dict(quotas or QUOTAS)
    selected = _select(db_path, quotas, extra_paths)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for number, (row, features, tags) in enumerate(selected, start_id):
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
            "created_at": created_at,
        }
        lines.append(json.dumps(mapping, ensure_ascii=False))
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"candidates": len(lines), "output": str(output), "status": "auto_candidate", "formal_assets": 0}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=PUBLIC_DB)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--start-id", type=int, default=START_ID)
    parser.add_argument("--created-at", default=CREATED_AT)
    parser.add_argument("--extra", type=Path, action="append", default=[],
                        help="additional candidate files whose source assets must be excluded")
    parser.add_argument("--quota", action="append", default=[],
                        help="override quota as DOMAIN=COUNT; may be repeated")
    args = parser.parse_args(argv)
    try:
        quotas = dict(QUOTAS)
        if args.quota:
            quotas = {}
            for item in args.quota:
                code, sep, count = item.partition("=")
                if not sep or not code or not count.isdigit() or int(count) <= 0:
                    raise ValueError(f"invalid quota: {item}")
                quotas[code] = int(count)
        result = build(args.db, args.output, quotas=quotas, start_id=args.start_id,
                       extra_paths=tuple(args.extra), created_at=args.created_at)
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
