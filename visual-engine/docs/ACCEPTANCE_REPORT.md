# 当前验收状态（非最终 V1.0 验收）

**总体：PARTIAL。不得发布或标记 RELEASE COMPLETE。** 日期：2026-12-31。

## 当前门禁快照

| 门禁 | 实际值 | 结论 |
|---|---:|---|
| 完整视觉资产（`complete_asset` 层，严格 `Asset` v1） | 1,063 | 1,000 里程碑已达成（1,000 映射 + 63 legacy 迁移）；未达 10,000（差 8,937） |
| 完整资产 schema 有效 | 1,063 / 1,063 | 通过结构校验；不等于事实/审美/人工复核 |
| 视觉域覆盖 | 20 / 20 | 已覆盖；CKU 500 条为确定性检索规则近似分配 |
| 映射层人工接受 | 1,000 | 5 个人工批次（400 full_review + 600 抽样风险接受）；仅映射字段范围 |
| 升级字段人工审核 | 0 | 明确 `not_human_reviewed` |
| 待人工审核候选 | 0 | 原 600 条 wave2/wave3 已接受并晋升；无待审候选 |
| 候选流水线合计 | 1,000 | 1,000 完整 + 0 待审；计入目标 1,000 |
| Source registry | 12 条 / 0 悬空引用 | 已通过引用审计；非独立事实核查 |
| CKU 公开知识资产 | 7,232 | 知识层，不计入视觉资产；0 条 S01 |
| 六引擎结构试验 | 全部检查通过 | 仅结构/可追溯性；不是人工或质量验收 |

## 本阶段已完成证据

- **Phase 0 基线冻结**：`complete_assets.py baseline` 生成 `data/complete-assets/mapping_baseline.json`（ID `MAPBASE-47b94910be6a7389`，version 2，取代 `MAPBASE-569245aa52b19285`），冻结 1,000 条映射、1,000 条候选、6 个候选文件、5 个批次、两个外部资产文件、公开知识层、12 条 Source、taxonomy 与 36 维输入的 SHA-256；修改任一输入会被 `verify-baseline` 检出。
- **Phase 1 完整资产升级**：`domain_schema.Asset` 增加可选 `research`/`review` 子对象并通过严格校验；`complete_assets.py build` 将 1,000 条人工接受映射升级为 1,000 条严格 `Asset` v1 记录，写入 `data/complete-assets/visual_assets_v1.jsonl` 与 manifest。全部 `evidence_level=derived`、`quality_status=researched`；`review` 仅声明映射层人工接受，升级字段标注未人工审核；`mechanism` 全部留空并记录状态；20 个视觉域全部覆盖。
- **统一目录与入口**：`asset_catalog.py` 统一读取 `complete_asset`/`legacy_seed`/`research_atom`/`visual_mapping` 四层并保留各自证据语义；`asset_engine.py`、`director.py`、`concept_search.py`、`creative_delivery.py`、`typed_delivery.py` 支持完整资产层；`visual_cli.py` 支持 `search/show --layer`、`validate --require-formal` 校验完整层；`database_v2.py` 新增 `complete_assets` 表与 FTS 检索；`studio.py` 新增完整资产检索/详情并将映射层改标为人工接受映射层；`release_package.py` 与 `research_audit.py` 按层报告真实计数。
- **Phase 2 六引擎试验**：`six_engine_trial.py` 在 1,000 条完整资产上跑通 Research → Asset → Dimension → Concept → Director → Evaluation，生成 `data/complete-assets/six_engine_trial.json`；13 项结构检查全部为 true；3 个跨域概念通过严格 `Concept`/`DirectorPlan`/`EvaluationResult` 校验，研究链接完整；36 维拆解保持 29 个显式 unknown；机制未编造；状态保持 PARTIAL。
- **扩量接受与晋升**：用户于 2026-12-31 确认整批接受 `external_wave2`（400 条，`CVE-101`–`CVE-500`）与 `cku_wave3`（200 条，`CVA-301`–`CVA-500`），并明确接受 CKU wave3 规则近似域与 19 条占位 source_fact 风险；真实人工批次 `BATCH-b782f1884794144f`（抽样并集 41，采样率 0.1025）与 `BATCH-5089a71f248e3190`（抽样并集 59，采样率 0.295）已记录并晋升全部 600 条候选；`candidate_pipeline.py` 报告 `pending_candidates=0`、`all_checks_passed=true`；`candidate_review_packet.py` 清单解析为 `accepted_and_promoted`（`human_accepted` 400/200）。原始候选文件保持历史 `pending_review`/`not_formal_asset` 标记。

## 未满足的关键门禁

- **数据量**：完整视觉资产 1,063 / 10,000；10,000 目标尚差 8,937。不得把候选、知识、映射记录计入 10,000（legacy 迁移计入因其为严格 `Asset` v1，但为规则派生候选态）。
- **人工审核边界**：1,000 条映射级人工接受已完成（其中 600 条为抽样风险接受，未逐条全量复核）；完整资产的升级字段（research/domain/usage/combination 等）仍为规则派生，人工审核 0 条。禁止把映射接受或 AI 预审声称为升级字段人工接受。
- **领域均衡**：仿生学（9）、地质矿物（27）、植物形态（14）、珠宝金工（9）、世界神话（9）、电影摄影（10）6 个视觉域仍低于每域 50 条；需要新的许可兼容公开来源。
- **研究深度**：`mechanism` 全部为空（公开元数据未记录）；41 条仅有标识无定义（含 19 条 S04 占位事实）；需要更完整的公开来源，不得用设计规则编造机制。
- **引擎能力**：36 维词汇拆解 + 显式兼容/冲突规则（可执行）；概念含机制说明与五变体差异轴；导演方案有完整/短版/高阶三档与变量表；评估为 20 项确定性结构检查并明确拒绝图像评估；仍无语义理解、真实图像生成或审美评估。
- **工程与交付**：TaskStore 已验证多进程并发与 OS 强杀恢复；合成基准覆盖 10k/100k；本地 UI 无浏览器 E2E；发布包必须保持 PARTIAL。

## 历史里程碑（摘要）

- 早期完成：20 领域/60 分类 taxonomy、63 条 legacy 种子（非正式资产）、36 维注册表、严格 schema v1、只读迁移预检、Source/质量门、typed 适配器、统一 CLI/本地 UI/SQLite 任务、SQLite v2、预发布包、CKU 公开/私有分流（7,232 条公开知识资产）、400 条映射的自动候选工厂/预审/人工批量晋升事务、400 条完整资产层与六引擎结构试验、600 条候选抽样清单。
- Actions 与 artifact 记录：commit `eddb602523744f4324ef01796f4f076baff8b98f` / run `52938458083` success（339 tests），artifact `18317938103` 下载校验并仓库外 clean-extract 通过；`dist/` 已按该 commit/run 重建为 PARTIAL（1,000 完整 / 1,000 映射 / 12 Source / 剩余 9,000）。详见 `docs/TEST_REPORT.md`。

下一步：为 6 个缺口领域补充许可兼容公开来源，按真实人工批次审核后晋升；继续完成升级字段独立复核、语义/创意/评估能力与最终 V1.0 验收前，10,000 目标保持 BLOCKED/PARTIAL。
