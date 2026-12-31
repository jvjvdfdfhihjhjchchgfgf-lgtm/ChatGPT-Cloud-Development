# Source registry 与资产证据一致性门

`research/sources.json`、`source_registry.py` 和 `asset_quality.py` 构成来源与证据一致性门。当前 registry 共 **12 条 Source 记录**：11 条 `accessible`（早期页面研究 5 条 + 6 条公开知识/外部元数据来源 S02/S03/S04/S06/S07/S09），1 条 `access_failed`（Met 页面 HTTP 429，声明留空）。这些模块只验证本地 JSON 的 schema、引用完整性和调用者声明状态，不认证来源真伪或审核者身份。

## Source registry 格式

每条来源对应一个稳定 `source_id`，至少包括标题、来源类型、URL/标识、访问时间、verification status 和具体相关声明。可选填写机构/作者、出版日期及许可说明。最小示例（仅作结构示例，不是实际研究来源）：

```json
{
  "source_id": "SRC-EXAMPLE-001",
  "title": "来源标题",
  "source_type": "institutional_document",
  "source_url_or_identifier": "https://example.invalid/reference",
  "accessed_at": "2026-12-30T12:00:00Z",
  "verification_status": "not_checked",
  "relevant_claims": ["待核对的具体声明"],
  "license_or_usage_note": "待确认使用条件",
  "schema_version": 1
}
```

这是格式模板，不是可用来源；`example.invalid` 不代表真实页面。registry 以 `research/sources.json` 为事实文件，Source ID 重复、缺字段或非法日期都会报错。已有 `source-notes.json` 不会自动变成正式 Source。

运行：

```bash
cd visual-engine
python3 source_registry.py
python3 asset_quality.py
python3 research_audit.py
```

## 状态约束

- `not_checked`、`access_failed`、`stale` 不能支撑 source-documented/reviewed/verified 的升级。
- source-documented 至少要求所有 Source IDs 可解析、状态不低于 accessible，并包含具体 `relevant_claims`。
- reviewed 要求 Source 的 caller-declared status 为 reviewed 或 verified；verified 要求每条 status 为 verified。此处“status 满足”只是元数据一致性，不能证明事实。
- `original_design` 可以无 Source，但必须明确标注为原创设计等级；这也不是科学研究结论。
- `derived` 必须声明至少一个 parent asset 或 source ref，且已有 source ref 不得悬空。
- `verified` / `approved` Asset 状态没有可信 reviewer-attestation 对象时会被标出为调用者声明，不能由此门自动放行。
- 任何检查都不会改写 Asset；输出仅包含 `ready_for_curator_review` 建议，不含自动批准或 promotion。

## 当前真实状态（2026-12-31）

- **Source registry**：12 条记录，11 accessible、1 access_failed；研究卡/notes 12 个可解析 source refs、无悬空 ID。
- **完整视觉资产层**：1,000 条严格 `Asset` v1（`data/complete-assets/visual_assets_v1.jsonl`），`evidence_level="derived"`、`quality_status="researched"`；`research_audit.py` 报告 0 unresolved source refs、0 unknown dimension tags、0 unknown domains。
- **来源引用分布**：S02 392、S03 67、S04 42、S06 60、S07 70、S09 370。
- **Research 字段**：`fact` 1,000/1,000（959 条 `source_documented_public_definition`、41 条 `identifier_only_no_definition_in_selected_public_metadata`，其中含 19 条 S04 占位事实）；`mechanism` 0/1,000，全部留空并标注 `mechanism_status="not_documented_in_selected_public_metadata"`，不从设计规则编造；`visual_atoms` / `creative_translation` / `limits` 1,000/1,000；`visual_feature_origin="design_derivation"`。
- **审核边界**：`review` 只声明映射层人工接受（`review_scope="visual_mapping"`、1,000 条、5 个批次 manifest 校验通过：3 个 human full_review 批次 400 条 + 2 个抽样风险接受批次 600 条）；升级字段 `enrichment_review_status="not_human_reviewed"`，人工审核 0 条。`evidence_level="derived"` 与 `quality_status="researched"` 是规则派生等级，不是独立事实核验。
- **legacy 63 条**：仍没有 formal `source_refs`、0 条通过 strict Asset v1 schema、0 条进入 curator review、0 条被 promotion。研究卡来源关联不等于资产迁移或批准。
- **待审候选 0 条**：原 600 条（外部 wave2 400 + 公开 CKU wave3 200）已由真实人工批次 `BATCH-b782f1884794144f` 与 `BATCH-5089a71f248e3190` 接受并晋升，计入 1,000 完整资产；原始候选文件保留历史 `pending_review` / `not_formal_asset=true` 标记。晋升后仍有 6 个视觉域低于每域 50 条，需要新的许可兼容公开来源。详见 [`docs/SIX_ENGINE_LOOP.md`](SIX_ENGINE_LOOP.md) 与 [`docs/CKU_EXPANSION.md`](CKU_EXPANSION.md)。
