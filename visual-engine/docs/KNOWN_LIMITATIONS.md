# 已知限制与未完成事项

状态：**PARTIAL（2026-12-31）**。任何数量声明以 `complete_assets.py audit`、`research_audit.py`、`asset_catalog.py stats` 与 `candidate_pipeline.py` 为准。

## 数据（阻断 V1.0 验收）

- 完整视觉资产 `complete_asset` 层 **400 条**，距 1,000 里程碑差 600 条，距 10,000 目标差 9,600 条。
- 400 条完整资产由 400 条人工接受视觉映射升级而来；人工接受范围仅为映射批次清单覆盖字段，**升级字段（research/domain/usage/combination 等）为确定性规则派生，`enrichment_review_status="not_human_reviewed"`，人工审核数为 0**。
- 映射层 400 条、legacy 63 条、研究卡 12 条、CKU 公开知识资产 7,232 条各自独立计数，均不计入 10,000 完整视觉资产目标。
- 600 条待审自动候选（外部 wave2 400 + 公开 CKU wave3 200）为 `auto_candidate` / `pending_review` / `not_formal_asset=true`，无人工接受记录、未晋升；候选流水线合计 1,000 不等于 1,000 完整资产。
- 即使 600 条待审候选全部通过，仿生学、地质矿物、植物形态、珠宝金工、世界神话、电影摄影 6 个视觉域仍低于每域 50 条；需要新的许可兼容公开来源，不能用排列、同义词或未审核候选补数。
- 视觉特征、提示词与色板是设计推演，不是独立科学核验；`mechanism` 全部为空并标注 `not_documented_in_selected_public_metadata`（0 条编造）；22 条完整资产的定义字段仅有标识，无公开定义文本。
- CKU 300 条的视觉域由确定性规则分配（9 exact_title、63 keyword、228 source_default），是检索辅助，不是专家分类；外部 100 条使用公开元数据 `primary_domain`。
- Source registry 12 条记录、0 悬空引用；来源可访问或公开许可声明不等于独立事实核查。
- 私有全量 CKU 数据库含 S01 29,547 条受限记录，只能留在工作区，绝不进入公开仓库。

## 功能

- 36 维仍是词汇线索/显式 unknown 拆解，不是语义理解；权重未校准，兼容/冲突规则未全部可执行。
- 概念候选主要是关键词 + 角色轮换；五变体实质差异、原创性、版权清洁未证明。
- DirectorPlan 多个字段为“未指定”，没有完整短版/高阶版/变量表/模型专属适配。
- Evaluation 只有五项确定性文本/结构规则；`six_engine_trial` 的 1.0 分只表示结构检查通过，不评估图像美感、事实正确性或语义一致性。
- 无真实图像生成/图像质量评估；无完整导入导出、完整 UI 编辑、批量概念导出和正式研究采集。
- TaskStore 只有只读 audit handler；未验证多进程并发、OS 强制杀掉后的恢复或损坏数据库恢复。
- 本地 Web 工作台只读展示/检索/组合，无浏览器端 E2E/可访问性测试，仅 loopback，不面向公网。

## 工程与交付

- SQLite v2 已索引 400 条 `complete_assets` 与 FTS，但无 10k/100k 性能基准；未完成正式迁移版本链。
- `release_package.py` 生成的包必须保持 `PARTIAL`；旧 `dist/` 记录属于历史构建，当前状态以重新构建的包与本文档为准。
- 无付费 API、无公网部署、无密钥；任何最终 V1.0 发布需要重新验收，当前 BLOCKED/PARTIAL。

V1.0 验收表见 `docs/ACCEPTANCE_REPORT.md`；六引擎当前试验见 `docs/SIX_ENGINE_LOOP.md`。
