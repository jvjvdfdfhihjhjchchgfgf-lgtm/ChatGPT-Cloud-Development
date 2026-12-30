# Source registry 与资产证据一致性门

本批次增加 `research/sources.json`、`source_registry.py` 和 `asset_quality.py`。当前 6 条来源记录中 5 条页面返回 HTTP 200 并读到相关段落，Met 页面 1 条返回 HTTP 429、声明留空并标记访问失败。这些模块只验证本地 JSON 的 schema、引用完整性和调用者声明状态，不认证来源真伪或审核者身份。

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

## 当前真实状态

当前 Source registry 有 6 条记录（5 accessible、1 access_failed）；研究卡/notes 共 10 条记录、12 个可解析 source refs、无悬空 ID。现有 63 条旧资产仍没有 formal `source_refs`，因此 0 条通过 strict Asset schema、0 条进入 curator review、0 条被 promotion。研究卡来源关联不等于资产迁移或批准。
