# 发布说明

## 预发布状态（2026-12-31）：PARTIAL

本版本是 **V1.0 预发布开发版，状态 PARTIAL**，不是最终 V1.0。**完整视觉资产 400 / 10,000，尚差 9,600 条**；1,000 完整资产里程碑尚差 600 条。

### 本阶段新增（完整资产层与六引擎闭环）

- **完整视觉资产层 v1**：400 条由人工接受视觉映射升级的严格 `Asset` v1 记录（`data/complete-assets/visual_assets_v1.jsonl`），schema 400/400，覆盖 20/20 视觉域；`evidence_level="derived"`、`quality_status="researched"`。
- **映射基线冻结**：`data/complete-assets/mapping_baseline.json`（ID `MAPBASE-569245aa52b19285`）以 SHA-256 冻结 400 条映射、候选、3 个人工批次、外部资产与来源；`complete_assets.py verify-baseline` 检出漂移。
- **Research 字段**：400 条均含 `fact`（378 条公开定义、22 条仅有标识无定义）；`mechanism` 全部留空并标注 `not_documented_in_selected_public_metadata`（0 条编造）；视觉特征全部标注 `design_derivation`。
- **审核边界**：400 条仅保留映射层人工接受记录（`review_scope="visual_mapping"`，3 个 human full_review 批次，manifest 哈希逐一校验）；升级字段 `enrichment_review_status="not_human_reviewed"`，人工审核 0 条。
- **统一目录**：`asset_catalog.py` 提供 `complete_asset`（400）、`legacy_seed`（63）、`research_atom`（12）、`visual_mapping`（400）四层；只有 `complete_asset` 计入 10,000 目标。`asset_engine.py`、`director.py`、`concept_search.py`、`creative_delivery.py`、`typed_delivery.py` 支持 `layer="complete_asset"`。
- **入口更新**：`visual_cli.py` 的 `status` 报告完整资产 400/10,000/9,600/PARTIAL，`search`/`show` 支持 `--layer`，`validate --require-formal` 校验完整资产层；`database_v2.py` 新增 `complete_assets` 表与 FTS；`studio.py` 新增“完整视觉资产 v1”检索/详情，并将旧映射区改标为“映射层 · 人工接受视觉映射”；`release_package.py` 与 `research_audit.py` 按层报告。
- **六引擎闭环试验**：`six_engine_trial.py` 在 `VA-CVA-001` 上跑通 Research → Asset → Dimension → Concept → Director → Evaluation，生成 3 个严格 `Concept` / `DirectorPlan` / `EvaluationResult`，13 项结构检查全部通过（`data/complete-assets/six_engine_trial.json`）。评估 1.0 仅为五项确定性文本/结构规则，29/36 维度保持显式 unknown；不是人工、事实、审美或图像验收。
- **扩量准备**：`candidate_pipeline.py` 盘点 600 条待审自动候选（外部 wave2 `CVE-101`–`CVE-500` 400 条 + 公开 CKU wave3 `CVA-301`–`CVA-500` 200 条），生成 `data/expansion/pipeline_report.json` 与两个 `pending_human_review` 审核请求（`human_accepted=0`、`promoted=false`）；候选不计入 10,000 目标。
- **来源**：`research/sources.json` 共 12 条 Source（11 accessible、1 access_failed），0 悬空引用。
- **本地测试**：`python3 -m unittest discover -s tests` 334 tests OK（2026-12-31 本地工作树）。
- **CI**：commit `8f7c56d03d277224bd79cdade4698d4a503eadc2` 的 Actions run [52930191591](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52930191591) `completed/success`，334 tests；artifact `18314348484`（到期 `2027-01-07T08:19:24Z`），下载校验 SHA256SUMS/ZIP/clean-extract 334 tests 全部通过。
- **当前 PARTIAL 包（由 commit `8f7c56d...` / run `52930191591` 构建并提交到 `dist/`）**：
  - 源码 `Visual_Engine_Development_PARTIAL-src.zip`：SHA-256 `f92cf7e9dcc553185d1f74fe9dc14799043819255ccce050d53b0963e3e27054`
  - 数据 `Visual_Asset_Data_PARTIAL.zip`：SHA-256 `fd025f1c7cb79b8c4fa52eed8262b5efcdae892951a06e8ecc890a9d3bdb1307`
  - SQLite `visual-v2.sqlite`：SHA-256 `a2a1364568db3214f0ba4f6db1064c81c2065797e4b8d94d96eaf06a65cdbcbb`
  - `DATA_MANIFEST.json`：SHA-256 `3f525fccf595f79866b74dda29fbab21210135c73ed2c2795976f761e9a55c19`；`RELEASE_INFO.json`：SHA-256 `247eb1d9b17bc62539195d7c5c6dd3997eca238860aace531423d313e298ab42`
  - 包内 `RELEASE_INFO.json` 明确 `release_status=PARTIAL`、`complete_visual_assets=400`、`complete_assets_schema_valid=400`、`mapping_layer_visual_assets=400`、`registered_sources=12`、`remaining_to_10000=9600`。
  - 注意：CI artifact 内的 ZIP 由当次 CI 环境重新构建，哈希与提交到 `dist/` 的包不同（`ac150b00...` / `feee48c9...`），但内容计数与校验结果一致；以 `SHA256SUMS.txt` 对应关系为准。

### 明确不含

- 10,000 条完整视觉资产（当前 400 条；9,600 条未完成）；1,000 完整资产里程碑（尚差 600 条）；
- 600 条待审候选的人工审核与晋升；任何自动晋升或 AI 预审冒充人工接受；
- 完整资产升级字段（research/domain/usage/combination 等）的独立人工复核；
- 独立事实审核、claim-level 来源定位、完整研究采集与抓取调度；
- 完整语义维度解析/可执行冲突规则、五差异变体、高阶商业导演模板、完整 18 项评估；
- 真实图像生成、图像/审美/原创性评估；
- 完整导入导出、多进程并发任务、浏览器 E2E、公网部署或最终 Release。

历史预发布构建记录见下方“2026-12-30 预发布状态（历史）”。`dist/` 中当前包为上述 2026-12-31 PARTIAL 构建；更早哈希见历史段与 `docs/TEST_REPORT.md`。

## 预发布状态（2026-12-30）：历史

本提交是 **V1.0 预发布开发版，状态 PARTIAL**，不是最终 V1.0。

### 已加入

- 只读资产/数据质量审计和可复跑 JSON 报告。
- strict schema v1 模型及只读迁移预检。
- Source registry、研究引用校验和资产证据一致性门（当时 6 条来源，现为 12 条）。
- 36 维 typed registry、词汇 brief 拆解和启发式角色映射。
- typed Concept/DirectorPlan/Evaluation 适配器及五项确定性评估。
- 统一 CLI、本地 loopback 页面、SQLite 任务 checkpoint/resume。
- SQLite v2 多表索引、FTS5/短中文 fallback、备份和 18 个空分类研究队列。
- CKU 知识层公开子集 7,232 条/1,090 关系/12 领域，S01 全部排除；私有全量 36,779 条/32 视觉映射只在工作区。
- 公开视觉候选 100 条已由用户人工 full_review batch 晋升为 100 条正式视觉资产（`BATCH-d451ef2162f7791a`，reviewer=user）；`quality_status=researched`、`review_status=human_accepted`。
- 清洁打包：release source ZIP 由 git tracked 文件生成，下载 artifact 已验证。

### 预发布包（历史构建）

- 源码 `Visual_Engine_Development_PARTIAL-src.zip`：SHA-256 `39db369cd36de7e40a5a3322aea1b6fe9d4dc9daa3c5f91d11006c71d3b18dcb`
- 数据 `Visual_Asset_Data_PARTIAL.zip`：SHA-256 `d9dbb8e07252343cc21f13626a98e1ab4bc85a02313880900b07f06d223347a9`
- SQLite `visual-v2.sqlite`：SHA-256 `4861c6aac18c8f5b883ef004afbc9b44d51459a396af48cd224ef25fb0715e92`
- 包构建 commit `eb86facbb9e41c81a01cdb51ff1baa361d8555af`；包内 `RELEASE_INFO.json` 和 `DATA_MANIFEST.json` 记录完整清单；CI run `52857930271` 通过 307 tests。GitHub Actions artifact `18283649138` 是限时副本（到期 `2027-01-06T23:00:36Z`）。
