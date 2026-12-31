# 项目概览

《全域视觉资产研究与生成引擎》是一个本地优先的 Python 标准库项目：把视觉资产、来源、维度、概念、导演方案和评估记录结构化，并通过 CLI/SQLite/本地 Web 工作台检索和组合。

## 当前真实状态（2026-12-31）

**PARTIAL / 预发布开发版。** 10,000 条完整视觉资产目标未达成；当前完整视觉资产 **1,063 条**，尚差 **8,937 条**；1,000 完整资产里程碑已达成（1,000 映射升级 + 63 legacy 迁移）。

### 已完成并验证

- **完整视觉资产层 v1**：1,063 条严格 `Asset` 记录（1,000 条映射升级 + 63 条 legacy 迁移；`data/complete-assets/visual_assets_v1.jsonl` 与 `data/legacy-migration/legacy_assets_v1.jsonl`），schema 校验 1,063/1,063；映射升级条目 `evidence_level="derived"`、`quality_status="researched"`，legacy 迁移条目为规则派生候选态；覆盖 20/20 视觉域。
- **映射基线冻结**：`data/complete-assets/mapping_baseline.json`（ID `MAPBASE-47b94910be6a7389`，version 2，取代 `MAPBASE-569245aa52b19285`）以 SHA-256 冻结 1,000 条映射、6 个候选文件、5 个批次、两个外部资产文件、知识层与来源输入；`verify-baseline` 可检出漂移。
- **映射层**：1,000 条人工接受视觉映射（`data/cku-public/visual_assets.jsonl`），5 个人工批次共 1,000 条：3 个 full_review 批次 400 条（`BATCH-d451ef2162f7791a` 100、`BATCH-ae1a145e0812bd2b` 200、`BATCH-134af71b2e420565` 100），以及 2 个抽样风险接受批次（`BATCH-b782f1884794144f` external_wave2 400 条/41 抽样/0.1025；`BATCH-5089a71f248e3190` cku_wave3 200 条/59 抽样/0.295）；映射层单独计数，不等于完整资产层。用户明确接受 CKU wave3 规则近似域与 19 条 S04 占位 source_fact 风险，无拒绝项。
- **审核边界**：完整资产 `review` 只声明映射层人工接受；升级字段（research/domain/usage/combination 等）明确 `enrichment_review_status="not_human_reviewed"`。映射层人工接受 1,000，升级字段人工审核 0。
- **Research 字段**：`fact` 1,000/1,000（959 条公开定义、41 条仅有标识无定义）；`mechanism` 全部留空并标注 `not_documented_in_selected_public_metadata`（0 条编造）；`visual_atoms` / `creative_translation` / `limits` 1,000/1,000；视觉特征全部标注 `design_derivation`。
- **视觉域分配**：外部 500 条取公开元数据的 `primary_domain`；CKU 500 条用确定性规则（9 exact_title、71 keyword、420 source_default），20/20 视觉域覆盖，均记录方法与规则并声明为近似检索辅助。
- **六引擎闭环**：Research → Asset → Dimension → Concept → Director → Evaluation 均已在完整资产层上跑通当前资产试验（`six_engine_trial.py`，`data/complete-assets/six_engine_trial.json`，13 项结构检查通过）。试验仅检查结构与可追溯性，不是人工审核、事实核验或审美/图像评估。
- **统一目录与入口**：`asset_catalog.py` 统一适配 `complete_asset`（1,000）、`legacy_seed`（63）、`research_atom`（12）、`visual_mapping`（1,000）；`visual_cli.py`、`studio.py`、`database_v2.py`（新增 `complete_assets` 表与 FTS 检索）、`release_package.py` 均按层报告真实计数。
- **来源与知识层**：`research/sources.json` 12 条 Source（0 悬空引用）；公开 CKU 知识层 7,232 条知识资产/1,090 关系/12 领域（知识资产不计入视觉资产）；私有全量 36,779 条/32 视觉映射仅在工作区，S01 未公开。
- **扩量结果**：`candidate_pipeline.py` 报告 1,000 条原始候选全部已晋升、0 条待审；原 wave2/wave3 两个审核请求均为 `accepted_and_promoted`（`human_accepted` 400/200、`promoted=true`），对应真实人工批次与 manifest hash。

### 尚未完成

- 10,000 完整视觉资产：尚差 8,937 条；1,000 里程碑已达成（63 条 legacy 迁移为规则派生候选态）。
- 6 个仍低于每域 50 条的视觉域：仿生学（9）、地质矿物（27）、植物形态（14）、珠宝金工（9）、世界神话（9）、电影摄影（10）；需要新的许可兼容公开来源并再次人工审核晋升。
- 完整视觉资产升级字段（research/domain/usage 等）的独立人工复核；当前全部为规则派生、人工审核 0 条。
- 全链路 36 维语义解析、完整可执行冲突规则；当前仍是词汇匹配与显式 unknown。
- 完整概念创意机制、五变体实质差异门、商业导演高阶模板。
- 完整评估引擎、真实图像生成/评估、模型适配器；当前评估仅五项确定性结构规则。
- 浏览器端 E2E 与真实场景性能基准（合成基准已覆盖 10k/100k）；CLI 导入导出已提供只读导出与仅暂存导入。
- 最终 V1.0 验收与发布授权；任何包必须保持 PARTIAL。

详细六引擎闭环与试验记录见 [`docs/SIX_ENGINE_LOOP.md`](SIX_ENGINE_LOOP.md)；数量以 `research_audit.py`、`complete_assets.py audit`、`asset_catalog.py stats` 与 `candidate_pipeline.py` 的输出为准。

验证：本地 339 tests OK；commit `eddb602...` / Actions run `52938458083` success（339 tests），artifact `18317938103` 下载校验与仓库外 clean-extract 通过；`dist/` 已按该 commit/run 重建（PARTIAL，1,000 完整 / 1,000 映射 / 12 Source / 剩余 9,000）。
