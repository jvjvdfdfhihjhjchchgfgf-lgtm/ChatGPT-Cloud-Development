"""Prepare deterministic human-review sample packets for expansion waves.

The raw external_wave2 (400) and public CKU wave3 (200) candidate files keep
their historical pending/non-formal markers. This script selects a deterministic
10% sample per wave plus every high-risk candidate and writes review sheets.
It never creates human acceptance or promotes anything by itself; when a
verified human accept batch covers a wave, the packet reports that resolution
by reading the authoritative batch record, while per-item decision fields stay
null because the human decision was batch-level.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path

from candidate_pipeline import (
    WAVES,
    _external_map,
    _planned_domain,
    accepted_batch_for_wave,
    load_wave_candidates,
)
from complete_assets import _taxonomy_domains, _source_map
from cku_visual_batch import _manifest_hash, read_batches

ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "data" / "expansion" / "review_packets"
SAMPLE_RATE = 0.10
SAMPLE_SEED = "sample-v1"
REVIEW_POLICY = "10% batch sampling plus full review of high-risk items"
PLACEHOLDER_FACT_MARKERS = (
    "no definition text is present in this row",
    "no abstract available",
    "no description available",
)
HIGH_RISK_RULES = {
    "sparse_source_fact": "source_fact 去空白后少于 40 字符，事实锚点过短",
    "placeholder_source_fact": "source_fact 是占位说明（记录无定义/摘要/描述正文），不是真实事实锚点",
    "few_visual_features": "visual_features 少于 3 个，视觉推演特征不足",
    "few_dimension_tags": "dimension_tags 少于 2 个",
    "duplicate_source_name": "同 wave 内 source_name_en 规范化后重复",
    "source_not_accessible_or_missing": "source_ids 含缺失或非 accessible 的 Source",
    "heuristic_keyword_domain": "视觉域由标题关键词规则分配，容易误配（如 Power Plants → 植物形态）",
}
BATCH_NOTICES = {
    "external_wave2": (
        "外部 wave2 的视觉域来自公开元数据 primary_domain；规则派生视觉特征不是独立科学验证。"
        "原始候选文件保留 pending_review / not_formal_asset 历史标记；是否接受以人工批次记录为准。"
    ),
    "cku_wave3": (
        "公开 CKU wave3 的视觉域全部由 cku_visual_domain_rule 近似分配（source_default 192 条、keyword 8 条）；"
        "这是检索辅助，不是专家分类；另有 19 条 S04 材料的 source_fact 只是占位说明「无定义正文」，"
        "均已列为高风险。审核策略为 10% 抽样 + 高风险全量；人工批次若接受，需显式接受规则近似域与占位事实风险。"
        "原始候选文件保留 pending_review / not_formal_asset 历史标记；是否接受以人工批次记录为准。"
    ),
}


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _relative(path: Path) -> str:
    try:
        return Path(path).resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return str(path)


def sample_key(wave: str, mapping_id: str) -> str:
    return hashlib.sha256(f"{SAMPLE_SEED}:{wave}:{mapping_id}".encode("utf-8")).hexdigest()


def _sources_by_id() -> dict:
    return _source_map(ROOT)


def _source_status(source) -> str | None:
    if source is None:
        return None
    if isinstance(source, dict):
        return source.get("verification_status")
    return getattr(source, "verification_status", None)


def _item_record(row: dict, external: dict | None, taxonomy: list[str], registry: dict,
                 duplicate_names: set[str], sample_ids: set[str]) -> dict:
    mapping = row["mapping"]
    domain, assignment = _planned_domain(mapping, external, taxonomy)
    rule_kind = assignment["rule"].split(":", 1)[0]
    fact = (mapping.get("source_fact") or "").strip()
    features = list(mapping.get("visual_features") or [])
    tags = list(mapping.get("dimension_tags") or [])
    reasons = []
    if len(fact) < 40:
        reasons.append("sparse_source_fact")
    if any(marker in fact.casefold() for marker in PLACEHOLDER_FACT_MARKERS):
        reasons.append("placeholder_source_fact")
    if len(features) < 3:
        reasons.append("few_visual_features")
    if len(tags) < 2:
        reasons.append("few_dimension_tags")
    name_key = (mapping.get("source_name_en") or "").strip().casefold()
    if name_key in duplicate_names:
        reasons.append("duplicate_source_name")
    if any(
        _source_status(registry.get(source_id)) != "accessible"
        for source_id in mapping.get("source_ids", [])
    ):
        reasons.append("source_not_accessible_or_missing")
    if rule_kind == "keyword":
        reasons.append("heuristic_keyword_domain")
    return {
        "mapping_id": mapping["mapping_id"],
        "source_asset_id": mapping["source_asset_id"],
        "source_name_en": mapping.get("source_name_en", ""),
        "source_ids": list(mapping.get("source_ids", [])),
        "source_license": list(mapping.get("source_license", [])),
        "source_fact": fact,
        "visual_features": features,
        "dimension_tags": tags,
        "planned_domain": domain,
        "domain_assignment": {
            "method": assignment["method"],
            "rule": assignment["rule"],
            "source_domain_code": assignment.get("source_domain_code"),
        },
        "validation_status": mapping.get("validation_status"),
        "review_status": mapping.get("review_status"),
        "not_formal_asset": mapping.get("not_formal_asset"),
        "sample_included": mapping["mapping_id"] in sample_ids,
        "high_risk": bool(reasons),
        "risk_reasons": reasons,
        "decision": None,
        "reason": None,
    }


def _escape_cell(value: str, limit: int = 120) -> str:
    text = " ".join(str(value or "").split())
    if len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return text.replace("|", "\\|")


def _markdown(packet: dict) -> str:
    resolution = packet.get("resolution")
    if resolution:
        status_line = (
            f"- 状态：**{packet['status']}**（human_accepted={packet['human_accepted']}，"
            f"promoted={'true' if packet['promoted'] else 'false'}；已由真实人工批次接受并晋升，"
            "清单保留抽样/高风险审核快照）"
        )
        resolution_lines = [
            f"- 人工批次：`{resolution['batch_id']}` · reviewer `{resolution['reviewer']}` "
            f"({resolution['reviewer_kind']}) · full_review={str(resolution['full_review']).lower()} · "
            f"实际采样率 {resolution['sample_rate_actual']:.4f} · manifest `{resolution['manifest_hash']}`",
            f"- 人工确认时间：{resolution['accepted_at']}",
            f"- 人工确认理由：{resolution['reason']}",
            "- 审核范围：批次映射字段（visual_mapping）；升级为完整资产后的 research/domain/usage 等字段仍为规则派生，未单独人工审核。",
        ]
    else:
        status_line = (
            f"- 状态：**{packet['status']}**（human_accepted=0，promoted=false；"
            "本文件不是人工接受记录）"
        )
        resolution_lines = []
    lines = [
        f"# 人工审核抽样清单 · {packet['request_id']}",
        "",
        status_line,
        f"- wave：`{packet['wave']}`",
        f"- 候选批次：{packet['candidate_count']} 条；manifest_hash：`{packet['manifest_hash']}`",
        f"- 审核策略：{packet['review_policy']}",
        f"- 10% 抽样：{packet['sample_count']} 条（rate={packet['sample_rate']:.2f}，确定性 seed `{packet['sample_seed']}`）",
        f"- 高风险：{packet['high_risk_count']} 条；本次需人工查看的并集：**{packet['union_review_count']} 条**",
        f"- 批次说明：{packet['batch_notice']}",
        *resolution_lines,
        "",
        "## 抽样清单（样本 + 高风险）",
        "",
        "| # | mapping_id | 计划视觉域 | 名称 | 来源 | 视觉特征 | 来源事实（截断） | 风险标记 |",
        "|---:|---|---|---|---|---|---|---|",
    ]
    for index, item in enumerate(packet["items"], 1):
        risk = "抽样" if item["sample_included"] else ""
        if item["risk_reasons"]:
            label = "高风险：" + ", ".join(item["risk_reasons"])
            risk = f"{risk}+{label}" if risk else label
        source = ",".join(item["source_ids"])
        features = "、".join(item["visual_features"][:4])
        lines.append(
            f"| {index} | {item['mapping_id']} | {item['planned_domain']} | "
            f"{_escape_cell(item['source_name_en'], 70)} | {source} | {_escape_cell(features, 60)} | "
            f"{_escape_cell(item['source_fact'], 110)} | {_escape_cell(risk, 90) or '—'} |"
        )
    lines += [
        "",
        "## 高风险规则",
        "",
    ]
    for key, description in HIGH_RISK_RULES.items():
        count = sum(1 for item in packet["items"] if key in item["risk_reasons"])
        lines.append(f"- `{key}`（{count} 条）：{description}")
    if resolution:
        lines += [
            "",
            "## 人工确认结果",
            "",
            f"- 该 wave 整批 {packet['candidate_count']} 条映射已由人工批次 `{resolution['batch_id']}` 接受并晋升。",
            f"- 人工审核覆盖并集 {resolution['sampled_review_count']} 条（实际采样率 {resolution['sample_rate_actual']:.4f}）；"
            "未逐条全量复核，也不将本清单等同于逐条人工审核记录。",
            "- 原始候选文件继续保持 `pending_review` / `not_formal_asset=true` 历史标记；正式映射与完整资产保存在独立层。",
            "- 升级字段（research/domain/usage 等）仍标注 `not_human_reviewed`。",
            "",
        ]
    else:
        lines += [
            "",
            "## 如何确认",
            "",
            "1. 人工审阅上表；如需查看完整候选字段，读取同名 JSON 中的 `items`（含完整 fact、visual_features、domain_assignment）或原始候选文件。",
            "2. 确认后由人工明确说明接受/拒绝及理由；若接受整批，创建 human batch 时 `mapping_ids` 为整批 "
            f"{packet['candidate_count']} 条、`sampled_ids` 为本表 `union_review_ids`（{packet['union_review_count']} 条），"
            f"实际采样率 {packet['union_review_count'] / packet['candidate_count']:.4f}，"
            f"并记录 reviewer、reason 与 `manifest_hash` `{packet['manifest_hash']}`。",
            "3. 本步骤之前不得写入 `reviewer_kind=human` 的接受记录，也不得把这些候选计入 10,000 完整资产目标。",
            "",
            "> 审核范围仅限映射层字段（visual_mapping）；升级到完整 Asset v1 后的 research/domain/usage 等字段为规则派生，需另行标注 `not_human_reviewed`。",
            "",
        ]
    return "\n".join(lines)


def build_packets(output_dir: Path = OUTPUT_DIR, generated_at: str | None = None) -> dict:
    generated_at = generated_at or _now()
    taxonomy = _taxonomy_domains(ROOT)
    registry = _sources_by_id()
    external_assets = {}
    for wave in WAVES:
        if wave["context_kind"] == "external_assets":
            external_assets.update(_external_map(wave["context_file"]))
    wave_candidates = load_wave_candidates()
    batches = read_batches()
    packets = []
    for wave in WAVES:
        wave_name = wave["wave"]
        wave_rows = [row for row in wave_candidates if row["wave"] == wave_name]
        mappings = [row["mapping"] for row in wave_rows]
        names = Counter((item.get("source_name_en") or "").strip().casefold() for item in mappings)
        duplicate_names = {name for name, count in names.items() if count > 1}
        sample_count = max(1, math.ceil(len(mappings) * SAMPLE_RATE))
        ordered = sorted(mappings, key=lambda item: sample_key(wave_name, item["mapping_id"]))
        sample_ids = {item["mapping_id"] for item in ordered[:sample_count]}
        all_items = []
        for row in wave_rows:
            mapping = row["mapping"]
            external = external_assets.get(mapping["source_asset_id"])
            all_items.append(_item_record(row, external, taxonomy, registry, duplicate_names, sample_ids))
        # Review sheet = deterministic sample union every high-risk candidate.
        union_ids = sorted(
            sample_ids | {item["mapping_id"] for item in all_items if item["high_risk"]}
        )
        items = [item for item in all_items if item["mapping_id"] in set(union_ids)]
        # deterministic order: sample items in sample draw order, then extra high-risk by mapping_id
        sample_order = {item["mapping_id"]: index for index, item in enumerate(ordered[:sample_count])}
        items.sort(key=lambda item: (
            0 if item["sample_included"] else 1,
            sample_order.get(item["mapping_id"], 0) if item["sample_included"] else 0,
            item["mapping_id"] if not item["sample_included"] else "",
        ))
        high_risk_ids = sorted(item["mapping_id"] for item in items if item["high_risk"])
        request_id = "REVIEW-" + wave_name
        manifest_hash = _manifest_hash(mappings)
        batch = accepted_batch_for_wave(wave_rows, batches)
        resolution = None
        if batch:
            if set(batch.get("sampled_ids", [])) != set(union_ids):
                raise ValueError(f"{wave_name} batch sampled_ids do not match packet union_review_ids")
            if batch.get("manifest_hash") != manifest_hash:
                raise ValueError(f"{wave_name} batch manifest_hash does not match wave candidates")
            status = "accepted_and_promoted" if batch.get("promoted") else "human_accepted_not_promoted"
            resolution = {
                "status": status,
                "batch_id": batch["batch_id"],
                "decision": batch["decision"],
                "reviewer": batch["reviewer"],
                "reviewer_kind": batch["reviewer_kind"],
                "reason": batch["reason"],
                "mapping_count": len(batch["mapping_ids"]),
                "sampled_review_count": len(batch["sampled_ids"]),
                "sample_rate_actual": len(batch["sampled_ids"]) / len(batch["mapping_ids"]),
                "full_review": batch["full_review"],
                "manifest_hash": batch["manifest_hash"],
                "accepted_at": batch["created_at"],
                "promoted": bool(batch.get("promoted")),
            }
        else:
            status = "pending_human_review"
        packet = {
            "schema_version": 1,
            "dataset": "candidate-review-packet-v1",
            "request_id": request_id,
            "wave": wave_name,
            "generated_at": generated_at,
            "status": status,
            "human_accepted": len(batch["mapping_ids"]) if batch else 0,
            "promoted": bool(batch and batch.get("promoted")),
            "resolution": resolution,
            "candidate_count": len(mappings),
            "candidate_file": _relative(Path(wave["candidate_file"])),
            "manifest_hash": manifest_hash,
            "review_policy": REVIEW_POLICY,
            "sample_seed": SAMPLE_SEED,
            "sample_rate": SAMPLE_RATE,
            "sample_count": sample_count,
            "sample_ids": [item["mapping_id"] for item in ordered[:sample_count]],
            "high_risk_rules": HIGH_RISK_RULES,
            "high_risk_count": len(high_risk_ids),
            "high_risk_ids": high_risk_ids,
            "union_review_count": len(union_ids),
            "union_review_ids": [item["mapping_id"] for item in items],
            "high_risk_in_sample": len(set(high_risk_ids) & sample_ids),
            "batch_notice": BATCH_NOTICES[wave_name],
            "decision_template": {
                "reviewer": None,
                "reviewer_kind": None,
                "decision": None,
                "reason": None,
                "review_scope": "visual_mapping",
                "notice": "Template only; any recorded resolution is derived from a verified human batch record.",
            },
            "items": items,
        }
        if packet["manifest_hash"] != _manifest_hash(mappings):
            raise ValueError("manifest hash mismatch")
        packets.append(packet)

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    all_promoted = all(packet["status"] == "accepted_and_promoted" for packet in packets)
    any_resolved = any(packet["resolution"] for packet in packets)
    index_status = "accepted_and_promoted" if all_promoted else (
        "partially_resolved" if any_resolved else "pending_human_review"
    )
    index = {
        "schema_version": 1,
        "dataset": "candidate-review-packet-index-v1",
        "generated_at": generated_at,
        "status": index_status,
        "human_accepted": sum(packet["human_accepted"] for packet in packets),
        "promoted": all(packet["promoted"] for packet in packets),
        "notice": (
            "Review sheets with deterministic samples/high-risk items. Resolution is derived from verified "
            "human batch records; this generator never creates acceptance or promotion by itself."
        ),
        "packets": [],
    }
    for packet in packets:
        stem = packet["request_id"]
        json_path = output_dir / f"{stem}.json"
        md_path = output_dir / f"{stem}.md"
        json_path.write_text(json.dumps(packet, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        md_path.write_text(_markdown(packet), encoding="utf-8")
        index["packets"].append({
            "request_id": packet["request_id"],
            "wave": packet["wave"],
            "candidate_count": packet["candidate_count"],
            "manifest_hash": packet["manifest_hash"],
            "sample_count": packet["sample_count"],
            "high_risk_count": packet["high_risk_count"],
            "union_review_count": packet["union_review_count"],
            "status": packet["status"],
            "human_accepted": packet["human_accepted"],
            "promoted": packet["promoted"],
            "batch_id": packet["resolution"]["batch_id"] if packet["resolution"] else None,
            "json": _relative(json_path),
            "markdown": _relative(md_path),
        })
    (output_dir / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return index


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    parser.add_argument("--generated-at", default=None)
    args = parser.parse_args(argv)
    try:
        index = build_packets(args.output_dir, args.generated_at)
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(index, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
