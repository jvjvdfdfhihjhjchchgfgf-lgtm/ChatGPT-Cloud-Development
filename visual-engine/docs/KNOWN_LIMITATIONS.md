# 已知限制与未完成事项

状态：**PARTIAL（2026-12-31）**。任何数量声明以 `complete_assets.py audit`、`research_audit.py`、`asset_catalog.py stats` 与 `candidate_pipeline.py` 为准。

## 数据（阻断 V1.0 验收）

- 完整视觉资产 `complete_asset` 层 **1,063 条**（1,000 映射升级 + 63 legacy 迁移），1,000 里程碑已达成，距 10,000 目标差 8,937 条。
- 1,000 条完整资产由 1,000 条人工接受视觉映射升级而来（5 个批次：400 条 full_review + 600 条抽样风险接受）；人工接受范围仅为映射批次清单覆盖字段，**升级字段（research/domain/usage/combination 等）为确定性规则派生，`enrichment_review_status="not_human_reviewed"`，人工审核数为 0**。
- 抽样风险接受批次：`BATCH-b782f1884794144f`（external_wave2 400 条，抽样并集 41，采样率 0.1025）与 `BATCH-5089a71f248e3190`（cku_wave3 200 条，抽样并集 59，采样率 0.295，含 19 条 S04 占位 source_fact）；CKU wave3 规则近似域与占位事实风险已由用户明确接受，未逐条全量复核。
- 映射层 1,000 条、研究卡 12 条、CKU 公开知识资产 7,232 条各自独立计数，均不计入 10,000 完整视觉资产目标；legacy 迁移的 63 条计入完整层但为规则派生候选态（`quality_status=candidate`）。
- 待审自动候选 0 条：原 600 条（外部 wave2 400 + 公开 CKU wave3 200）已晋升，原始候选文件保留历史 `pending_review` / `not_formal_asset=true` 标记。
- 晋升后仍有 6 个视觉域低于每域 50 条：仿生学（9）、地质矿物（27）、植物形态（14）、珠宝金工（9）、世界神话（9）、电影摄影（10）；需要新的许可兼容公开来源，不能用排列、同义词或未审核候选补数。
- 视觉特征、提示词与色板是设计推演，不是独立科学核验；`mechanism` 全部为空并标注 `not_documented_in_selected_public_metadata`（0 条编造）；41 条完整资产的定义字段仅有标识，无公开定义文本（含 19 条 S04 占位事实）。
- CKU 500 条的视觉域由确定性规则分配（9 exact_title、71 keyword、420 source_default），是检索辅助，不是专家分类；外部 500 条使用公开元数据 `primary_domain`。
- Source registry 12 条记录、0 悬空引用；来源可访问或公开许可声明不等于独立事实核查。
- 私有全量 CKU 数据库含 S01 29,547 条受限记录，只能留在工作区，绝不进入公开仓库。

## 功能

- 36 维词汇拆解 + 显式兼容/冲突规则（`research/dimension-rules.json` 可执行）；权重为起点值未用真实效果校准；拆解保持显式 unknown。
- 概念候选为关键词 + 角色轮换 + 机制说明与差异轴；五变体差异轴已结构化，原创性、版权清洁仍未证明。
- DirectorPlan 提供完整/短版/高阶三档与变量表；模型专属参数仍明确“未指定”，不编造厂商参数。
- Evaluation 为 20 项确定性文本/结构规则并明确拒绝图像评估；`six_engine_trial` 的 1.0 分只表示结构检查通过，不评估图像美感、事实正确性或语义一致性。
- 无真实图像生成/图像质量评估；无完整导入导出、完整 UI 编辑、批量概念导出和正式研究采集。
- TaskStore 已验证多进程并发、OS 强杀后断点恢复与损坏库检测；损坏库恢复依赖备份恢复路径。
- 本地 Web 工作台只读展示/检索/组合，无浏览器端 E2E/可访问性测试，仅 loopback，不面向公网。

## 工程与交付

- SQLite v2 已索引 1,063 条 `complete_assets` 与 FTS，schema 迁移历史与完整性/恢复检查已实现；合成基准覆盖 10k/100k（`performance_benchmark.py`），非真实场景时延。
- `release_package.py` 生成的包必须保持 `PARTIAL`；旧 `dist/` 记录属于历史构建，当前状态以重新构建的包与本文档为准。
- 无付费 API、无公网部署、无密钥；任何最终 V1.0 发布需要重新验收，当前 BLOCKED/PARTIAL。

V1.0 验收表见 `docs/ACCEPTANCE_REPORT.md`；六引擎当前试验见 `docs/SIX_ENGINE_LOOP.md`。
