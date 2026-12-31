# 领域数据模型与 schema v1

当前实现：`domain_schema.py`（Python 标准库 dataclass + strict validation）。序列化形式为 JSON object，`to_dict()` 输出普通 JSON-compatible 数据；`from_dict()` 拒绝非对象、未知字段和缺少必需字段，并用字段路径返回清晰错误。所有模型写入 `schema_version: 1`；未知版本会拒绝，不会静默降级。

## 模型

- `Asset`：稳定 `asset_id`、规范名/别名/语言、领域/子域/类型、定义和视觉描述、视觉特征、物理/审美属性、维度标签、应用场景、组合/冲突规则、关联资产、来源 ID、证据等级、置信度、质量状态、时间戳、schema 版本。v1 新增两个**可选**的校验子对象：
  - `research`：`fact`、`fact_status`、`mechanism`、`mechanism_status`、`visual_atoms`、`creative_translation`、`limits`、`visual_feature_origin`、`domain_assignment`、`sources` 等；用于把 Research Engine 字段附加到 `Asset`，不创建平行资产模型。`visual_feature_origin` 默认 `design_derivation`，表示视觉特征是设计推演，不是独立科学核验。
  - `review`：`review_scope`、`mapping_review_status`、`reviewer_kind`、`batch_ids`、`manifest_hashes`、`reviewed_fields`、`enrichment_review_status`、`notes`、`reviewed_at`。当前 1,063 条完整资产中：1,000 条记录 `review_scope="visual_mapping"` 的映射层人工接受（5 个批次：400 full_review + 600 抽样风险接受），63 条记录 `review_scope="legacy_seed_migration"` 的系统规则迁移；两者 `enrichment_review_status="not_human_reviewed"`，不得解读为升级字段已人工审核。
- `Source`：来源 ID、标题、机构/作者、类型、URL 或可复核标识、出版/访问时间、相关声明、许可提示、来源状态。
- `Dimension`：维度 ID、名称/定义、选项、关联资产、兼容/冲突规则、权重、组合限制、应用与可选 lexical cues。`lexical_cues` 仅用于可解释的文本子串匹配。
- `Concept`：核心命题、叙事、资产 IDs、维度配置、跨域逻辑、视觉签名、原创性说明、目标市场、提示词、评估与 provenance。
- `DirectorPlan`：主体、构图、镜头、视角、光照、材料、色彩、气氛、尺度、运动、层级、风格/负面约束、输出格式和模型适配信息。
- `EvaluationCriterion` / `EvaluationResult`：逐项分数、依据、问题、证据、建议、评估方法、置信度和目标/时间。方法只能标记为确定性规则、词汇/统计、模型或人工；schema 不会使声明本身变成真实测量。
- `Task`：任务 ID/类型/状态、输入 payload、进度、起止时间、重试数、checkpoint 与错误记录。

`quality_status` 与 `evidence_level` 分开：资产审核流状态不代表来源真实性；`Source.verification_status` 记录访问/审核过程状态，也不会自动把 Asset 提升为 `verified`。`confidence` 是显式输入，不由 schema 随机赋值。正式 Source registry 在 `research/sources.json`；旧 `source-notes.json` 不会自动升格成 Source。当前 registry 有 **12 条记录**（11 accessible、1 access_failed），且资产 refs 与研究卡 refs 分开审计，见 [`docs/RESEARCH_WORKFLOW.md`](RESEARCH_WORKFLOW.md)。

## 使用

```python
from domain_schema import Asset

asset = Asset.from_dict(payload)
normalized_json_object = asset.to_dict()
```

可以在 `visual-engine/` 目录运行 `python -m unittest discover -s tests -p 'test_domain_schema.py' -v`。

## 兼容和迁移边界

- 当前旧 seeds 由 `core.py` 等遗留接口读取；此版本不更改旧数据或调用者。
- 旧记录不满足 formal Asset 的定义、证据等级、质量状态、来源 refs 和时间戳等要求时，`Asset.from_dict()` 会报告 missing/unknown fields，而不是补虚构事实或自动批准。
- 未来迁移必须是显式、幂等、可审计的操作：保留原始 payload、稳定 ID、字段映射/损失报告和来源引用；未知旧字段进入审核报告，不直接丢弃。先将可映射记录导入 candidate，不代表它们成为 researched/verified/approved。
- 当前状态（2026-12-31）：63 条 legacy 种子已由 `legacy_migration.py` 幂等迁移为严格 `Asset` v1（`data/legacy-migration/legacy_assets_v1.jsonl`，规则派生、`quality_status=candidate`、未人工审核）；`complete_assets.py` 从 1,000 条人工接受视觉映射升级生成 1,000 条（`data/complete-assets/visual_assets_v1.jsonl`，`evidence_level="derived"`、`quality_status="researched"`）。完整资产层共 1,063 条严格 `Asset` v1（schema 1,063/1,063），覆盖 20/20 视觉域；映射层人工接受来自 5 个批次（400 full_review + 600 抽样风险接受）。完整资产层是当前唯一计入 10,000 目标的层，尚差 8,937 条，状态保持 PARTIAL；6 个视觉域仍低于每域 50 条。
