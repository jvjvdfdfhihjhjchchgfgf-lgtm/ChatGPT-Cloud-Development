# 项目概览

《全域视觉资产研究与生成引擎》是一个本地优先的 Python 标准库项目：把视觉资产、来源、维度、概念、导演方案和评估记录结构化，并通过 CLI/SQLite/本地 Web 工作台检索和组合。

## 当前真实状态（2026-12-31）

**PARTIAL / 预发布开发版。** 10,000 条完整视觉资产目标未达成；当前完整视觉资产 **400 条**，尚差 **9,600 条**。

### 已完成并验证

- **完整视觉资产层 v1**：400 条由人工接受视觉映射升级的严格 `Asset` 记录（`data/complete-assets/visual_assets_v1.jsonl`），schema 校验 400/400；`evidence_level="derived"`、`quality_status="researched"`；覆盖 20/20 视觉域。
- **映射基线冻结**：`data/complete-assets/mapping_baseline.json` 以 SHA-256 冻结 400 条映射、候选、批次、知识层与来源输入；`verify-baseline` 可检出漂移。基线 ID `MAPBASE-569245aa52b19285`。
- **映射层**：400 条人工接受视觉映射（`data/cku-public/visual_assets.jsonl`），三个 human full_review 批次共 400 条（reviewer `user`，sample_rate 1.0）；映射层单独计数，不等于完整资产层。
- **审核边界**：完整资产 `review` 只声明映射层人工接受；升级字段（research/domain/usage/combination 等）明确 `enrichment_review_status="not_human_reviewed"`。人工接受 400，升级字段人工审核 0。
- **Research 字段**：`fact` 400/400（378 条公开定义、22 条仅有标识无定义）；`mechanism` 全部留空并标注 `not_documented_in_selected_public_metadata`（0 条编造）；`visual_atoms` / `creative_translation` / `limits` 400/400；视觉特征全部标注 `design_derivation`。
- **视觉域分配**：外部 100 条取公开元数据的 `primary_domain`；CKU 300 条用确定性规则（9 exact_title、63 keyword、228 source_default），20/20 视觉域覆盖，均记录方法与规则并声明为近似检索辅助。
- **六引擎闭环**：Research → Asset → Dimension → Concept → Director → Evaluation 均已在完整资产层上跑通当前资产试验（`six_engine_trial.py`，`data/complete-assets/six_engine_trial.json`，全部结构检查通过）。试验仅检查结构与可追溯性，不是人工审核、事实核验或审美/图像评估。
- **统一目录与入口**：`asset_catalog.py` 统一适配 `complete_asset`（400）、`legacy_seed`（63）、`research_atom`（12）、`visual_mapping`（400）；`visual_cli.py`、`studio.py`、`database_v2.py`（新增 `complete_assets` 表与 FTS 检索）、`release_package.py` 均按层报告真实计数。
- **来源与知识层**：`research/sources.json` 12 条 Source（0 悬空引用）；公开 CKU 知识层 7,232 条知识资产/1,090 关系/12 领域（知识资产不计入视觉资产）；私有全量 36,779 条/32 视觉映射仅在工作区，S01 未公开。
- **扩量准备**：`candidate_pipeline.py` 报告 600 条待人工审核自动候选（外部 wave2 400 + 公开 CKU wave3 200），记录两个 `pending_human_review` 审核请求与 manifest hash；候选流水线合计 1,000 条，但计入 10,000 目标的仍只有 400 条。600 条均未有人工接受记录，未晋升。

### 尚未完成

- 1,000 完整视觉资产：尚差 600 条；10,000 完整视觉资产：尚差 9,600 条。
- 600 条待审候选（及任何新增候选）的真实人工审核与晋升；目前没有为它们创建人工接受批次。即使全部计入流水线，仍有 6 个视觉域低于每域 50 条（仿生学、地质矿物、植物形态、珠宝金工、世界神话、电影摄影）。
- 完整视觉资产升级字段（research/domain/usage 等）的独立人工复核；当前全部为规则派生。
- 全链路 36 维语义解析、完整可执行冲突规则；当前仍是词汇匹配与显式 unknown。
- 完整概念创意机制、五变体实质差异门、商业导演高阶模板。
- 完整评估引擎、真实图像生成/评估、模型适配器；当前评估仅五项确定性结构规则。
- 多进程任务、完整导入导出、浏览器端 E2E 与大规模性能基准。
- 最终 V1.0 验收与发布授权；任何包必须保持 PARTIAL。

详细六引擎闭环与试验记录见 [`docs/SIX_ENGINE_LOOP.md`](SIX_ENGINE_LOOP.md)；数量以 `research_audit.py`、`complete_assets.py audit`、`asset_catalog.py stats` 与 `candidate_pipeline.py` 的输出为准。

验证：本地 339 tests OK；commit `fdf644edc59a29f3763e6ff0f8dc1d7aa15c0d65` 的 Actions run [52933227997](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52933227997) `completed/success`（339 tests），artifact `18315274845` 下载校验与仓库外 clean-extract 339 tests + packet smoke 通过；`dist/` 已按该 commit/run 重建为 PARTIAL 包（400 完整 / 400 映射 / 12 Source / 剩余 9,600）。上一 run `52930191591` 为 334-test 完整资产层首次验证。待审候选抽样清单见 `data/expansion/review_packets/`（外部 41 / CKU 42，仍无人工接受）。
