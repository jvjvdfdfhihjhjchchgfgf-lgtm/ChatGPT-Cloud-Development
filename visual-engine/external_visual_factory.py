"""Generate visual-mapping candidates from external public metadata.

Candidates remain auto_candidate / pending_review and are not formal assets.
Visual features are design derivations from titles/definitions, not source facts.
"""
import argparse
import json
from pathlib import Path

from external_public_sources import load_assets

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "data" / "public-external" / "assets.jsonl"
OUTPUT = ROOT / "data" / "public-external" / "visual_candidates_external.jsonl"
START_ID = 1
CREATED_AT = "2026-12-31T04:00:00Z"

DOMAIN_CONFIG = {
    "天体物理": {
        "features": ["星云气体与尘埃层次", "星体辐射与光谱色", "深空尺度与引力结构"],
        "tags": ["light", "form", "space", "scale"],
        "palette": ["#03050C", "#101A3A", "#4E6FD8", "#C9A6FF", "#F4E9D0"],
        "lighting": "深空暗场与星体辐射光", "composition": "主体居中，尺度参照与深空负空间",
        "uses": ["天文科普", "科幻概念", "展览视觉"],
    },
    "海洋科学": {
        "features": ["海流与水体层理", "海床地形与沉积纹理", "海洋生物/矿物群落"],
        "tags": ["environment", "surface", "space", "material"],
        "palette": ["#031018", "#0B3A4A", "#2E8FA3", "#9AD6C8", "#E8F2EC"],
        "lighting": "水下透射光与体积光", "composition": "剖面或俯视，水体层次由近及远",
        "uses": ["海洋科普", "环境传播", "展览装置"],
    },
    "建筑空间": {
        "features": ["建筑轮廓与透视", "结构层次与空间纵深", "材质接缝与光影"],
        "tags": ["space", "geometry", "material", "light"],
        "palette": ["#12100D", "#3A332B", "#8A7A66", "#D6C8B0", "#F4EFE6"],
        "lighting": "自然侧光与结构阴影", "composition": "透视引导线，空间层次清晰",
        "uses": ["建筑可视化", "空间设计", "概念场景"],
    },
    "高级时装": {
        "features": ["服装轮廓与剪裁", "织物经纬与褶皱", "装饰纹样与工艺细节"],
        "tags": ["silhouette", "craft_detail", "surface", "material"],
        "palette": ["#0E0B0C", "#3B2230", "#9A5B6B", "#D8B98A", "#F5EDE2"],
        "lighting": "柔和棚拍侧光与织物高光", "composition": "单件服装或局部特写，轮廓为焦点",
        "uses": ["时装视觉", "面料研究", "品牌广告"],
    },
    "东方幻想": {
        "features": ["山水层叠与留白", "祥云/龙纹等东方纹样", "水墨与矿物色层次"],
        "tags": ["composition", "cultural_semantics", "surface", "space"],
        "palette": ["#0B0D0C", "#2C3B34", "#7B8F7A", "#C8B27A", "#F2EBDD"],
        "lighting": "柔和天光与雾气层次", "composition": "山水层叠，留白与远景引导视线",
        "uses": ["东方美学", "概念场景", "文化视觉"],
    },
    "哲学意识": {
        "features": ["意识意象与观念空间", "象征性几何与隐喻层次", "内省氛围与留白"],
        "tags": ["atmosphere", "mood", "narrative", "space"],
        "palette": ["#0A0B10", "#24263A", "#7C82B8", "#D8C28A", "#F2EFE8"],
        "lighting": "低照度聚光与观念性留白", "composition": "中心意象与大面积负空间，隐喻引导",
        "uses": ["观念艺术", "哲学主题海报", "实验影像"],
    },
    "未来科幻": {
        "features": ["未来城市/机械结构", "科技光效与界面层次", "异星/未来空间叙事"],
        "tags": ["environment", "narrative", "light", "geometry"],
        "palette": ["#05070C", "#17203A", "#4D7CFF", "#F0B35A", "#F4F0E6"],
        "lighting": "冷色科技光与局部暖色点光", "composition": "纵深透视与科技界面层次",
        "uses": ["科幻概念", "未来品牌", "影视概念"],
    },
    "量子物理": {
        "features": ["量子波函数/概率云", "粒子轨迹与场线", "微观尺度与能量结构"],
        "tags": ["form", "motion", "scale", "optics"],
        "palette": ["#02040A", "#0E1A3A", "#5B7CFF", "#E6B45A", "#F4F1E8"],
        "lighting": "暗场能量光与粒子轨迹高光", "composition": "微观主体居中，轨迹与场线引导视线",
        "uses": ["科学可视化", "科普海报", "概念影像"],
    },
    "数学拓扑": {
        "features": ["曲面/流形结构", "拓扑变形与连续曲面", "几何网格与空间关系"],
        "tags": ["geometry", "form", "space", "internal_structure"],
        "palette": ["#0A0C12", "#222A44", "#7C8FD8", "#E2C27A", "#F4F1E8"],
        "lighting": "柔和侧光与曲面高光", "composition": "连续曲面居中，网格线展示变形",
        "uses": ["数学可视化", "科学传播", "生成视觉"],
    },
    "生成艺术": {
        "features": ["算法生成的重复单元", "参数化网格与秩序", "程序化色彩与节奏"],
        "tags": ["geometry", "composition", "color", "novelty"],
        "palette": ["#08090C", "#1B2138", "#6F8CFF", "#E6B45A", "#F4F1E8"],
        "lighting": "自发光屏幕与均匀数字光", "composition": "参数化网格重复，节奏与秩序为焦点",
        "uses": ["生成艺术", "数字展览", "品牌视觉"],
    },
}

RULES = {
    "nebula": ("星云气体与尘埃层次", "light"), "galaxy": ("星系旋臂与恒星分布", "form"),
    "supernova": ("爆发能量与辐射结构", "light"), "ocean": ("海流与水体层理", "environment"),
    "vent": ("热液喷口与矿物沉积", "material"), "architecture": ("建筑轮廓与透视", "space"),
    "cathedral": ("建筑轮廓与透视", "space"), "palace": ("建筑轮廓与透视", "space"),
    "fashion": ("服装轮廓与剪裁", "silhouette"), "costume": ("服装轮廓与剪裁", "silhouette"),
    "garment": ("服装轮廓与剪裁", "silhouette"), "silk": ("织物经纬与褶皱", "surface"),
    "textile": ("织物经纬与褶皱", "surface"), "dragon": ("祥云/龙纹等东方纹样", "cultural_semantics"),
    "mountain": ("山水层叠与留白", "composition"), "cloud": ("山水层叠与留白", "composition"),
    "philosoph": ("意识意象与观念空间", "atmosphere"), "mind": ("意识意象与观念空间", "atmosphere"),
    "consciousness": ("意识意象与观念空间", "atmosphere"), "science fiction": ("未来城市/机械结构", "environment"),
    "future": ("未来城市/机械结构", "environment"), "quantum": ("量子波函数/概率云", "form"),
    "topology": ("曲面/流形结构", "geometry"), "generative": ("算法生成的重复单元", "geometry"),
}


def _features(asset):
    text = asset["name_en"].lower()
    features, tags = [], []
    for keyword, (phrase, tag) in RULES.items():
        if keyword in text and phrase not in features:
            features.append(phrase)
            tags.append(tag)
    for phrase in DOMAIN_CONFIG[asset["primary_domain"]]["features"]:
        if len(features) >= 3:
            break
        if phrase not in features:
            features.append(phrase)
    for tag in DOMAIN_CONFIG[asset["primary_domain"]]["tags"]:
        if len(tags) >= 4:
            break
        if tag not in tags:
            tags.append(tag)
    return features[:5], tags[:5]


def build(assets_path=ASSETS, output=OUTPUT, start_id=START_ID):
    assets = load_assets(assets_path)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for number, asset in enumerate(assets, start_id):
        domain = asset["primary_domain"]
        config = DOMAIN_CONFIG[domain]
        features, tags = _features(asset)
        fact = (asset["definition_en"] or asset["name_en"]).strip()[:320]
        palette = config["palette"]
        mapping = {
            "mapping_id": f"CVE-{number:03d}",
            "source_asset_id": asset["asset_id"],
            "source_name_en": asset["name_en"],
            "source_ids": asset["source_ids"],
            "source_license": asset["source_licenses"],
            "source_fact": fact,
            "visual_feature_origin": "design_derivation",
            "visual_features": features,
            "dimension_tags": tags,
            "structural_rule": f"以{features[0]}作为主体识别点，{features[1]}作为次级结构；保持单一视觉中心。",
            "visual_language": f"{'；'.join(features)}；色板 {' '.join(palette)}；光照：{config['lighting']}；构图：{config['composition']}",
            "color_palette": palette,
            "lighting": config["lighting"],
            "composition": config["composition"],
            "prompt": f"以{asset['name_en']}为知识锚点，呈现{'、'.join(features[:3])}，{config['lighting']}，{config['composition']}，色板 {' '.join(palette)}，高级视觉，主体清晰，细节可读，避免无意义文字和水印",
            "negative_prompt": "无意义文字、水印、无关联元素堆叠、过度饱和、塑料感、卡通化",
            "visual_use_domains": config["uses"],
            "validation_status": "auto_candidate",
            "review_status": "pending_review",
            "not_formal_asset": True,
            "limitations": "自动候选：由公开元数据关键词和领域规则生成；视觉特征为设计推演，不是来源事实；未人工审核，不计正式视觉资产。",
            "created_at": CREATED_AT,
        }
        lines.append(json.dumps(mapping, ensure_ascii=False))
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"candidates": len(lines), "output": str(output), "status": "auto_candidate", "formal_assets": 0}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, default=ASSETS)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--start-id", type=int, default=START_ID)
    args = parser.parse_args(argv)
    try:
        result = build(args.assets, args.output, args.start_id)
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
