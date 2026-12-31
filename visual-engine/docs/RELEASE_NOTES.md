# 发布说明

## 预发布状态（2026-12-31）：PARTIAL

本版本是 **V1.0 预发布开发版，状态 PARTIAL**，不是最终 V1.0。**完整视觉资产 1,000 / 10,000，尚差 9,000 条**；1,000 完整资产里程碑已达成（尚差 0 条）。

### 本阶段新增（wave2/wave3 人工接受、晋升与 1,000 完整资产层）

- **人工接受与晋升**：用户于 2026-12-31 明确确认整批接受 `external_wave2` 与 `cku_wave3`，并接受 CKU wave3 规则近似域与 19 条 S04 占位 source_fact 风险；无拒绝项。新增真实人类批次：
  - `BATCH-b782f1884794144f`：external_wave2 400 条映射，抽样并集 41（40 抽样 + 1 高风险），实际采样率 0.1025，manifest `470bb124230435726f04adb5585d85e88f95247a0e4d54bcffdd786884b6df6b`；
  - `BATCH-5089a71f248e3190`：cku_wave3 200 条映射，抽样并集 59（20 抽样 + 42 高风险，含 19 条占位 source_fact），实际采样率 0.295，manifest `ef85845a6406fcc2cc77198833d31351b0125a9987d495e9f593076eefe8d2ca`。
- **完整视觉资产层 v1**：1,000 条由人工接受视觉映射升级的严格 `Asset` v1 记录（`data/complete-assets/visual_assets_v1.jsonl`），schema 1,000/1,000，覆盖 20/20 视觉域；`evidence_level="derived"`、`quality_status="researched"`。
- **映射基线冻结**：`data/complete-assets/mapping_baseline.json`（ID `MAPBASE-47b94910be6a7389`，version 2，取代 `MAPBASE-569245aa52b19285`）以 SHA-256 冻结 1,000 条映射、6 个候选文件、5 个批次、两个外部资产文件与来源；`complete_assets.py verify-baseline` 检出漂移。
- **Research 字段**：1,000 条均含 `fact`（959 条公开定义、41 条仅有标识无定义，其中含 19 条 S04 占位事实）；`mechanism` 全部留空并标注 `not_documented_in_selected_public_metadata`（0 条编造）；视觉特征全部标注 `design_derivation`。
- **审核边界**：1,000 条仅保留映射层人工接受记录（`review_scope="visual_mapping"`，5 个批次 manifest 哈希逐一校验；400 full_review + 600 抽样风险接受）；升级字段 `enrichment_review_status="not_human_reviewed"`，人工审核 0 条。
- **统一目录**：`asset_catalog.py` 提供 `complete_asset`（1,000）、`legacy_seed`（63）、`research_atom`（12）、`visual_mapping`（1,000）四层；只有 `complete_asset` 计入 10,000 目标。`asset_engine.py`、`director.py`、`concept_search.py`、`creative_delivery.py`、`typed_delivery.py` 支持 `layer="complete_asset"`。
- **入口更新**：`visual_cli.py` 的 `status` 报告完整资产 1,000/10,000/9,000/PARTIAL，`search`/`show` 支持 `--layer`，`validate --require-formal` 校验完整资产层；`database_v2.py` 新增 `complete_assets` 表与 FTS；`studio.py` 新增“完整视觉资产 v1”检索/详情，并将旧映射区改标为“映射层 · 人工接受视觉映射”；`release_package.py` 与 `research_audit.py` 按层报告。
- **六引擎闭环试验**：`six_engine_trial.py` 在 `VA-CVA-001` 上跑通 Research → Asset → Dimension → Concept → Director → Evaluation，生成 3 个严格 `Concept` / `DirectorPlan` / `EvaluationResult`，13 项结构检查全部通过（`data/complete-assets/six_engine_trial.json`）。评估 1.0 仅为五项确定性文本/结构规则，29/36 维度保持显式 unknown；不是人工、事实、审美或图像验收。
- **扩量流水线**：`candidate_pipeline.py` 盘点 1,000 条原始候选（原 400 + wave2 400 + wave3 200），全部已晋升，`pending_candidates=0`；两个审核请求解析为 `accepted_and_promoted`（`human_accepted` 400/200、`promoted=true`）。`candidate_review_packet.py` 清单保留抽样/高风险快照并记录批次解析结果；原始候选文件保持历史 `pending_review` / `not_formal_asset=true` 标记。
- **领域缺口**：晋升后仿生学（9）、地质矿物（27）、植物形态（14）、珠宝金工（9）、世界神话（9）、电影摄影（10）6 个视觉域仍低于每域 50 条，需要新的许可兼容公开来源。
- **来源**：`research/sources.json` 共 12 条 Source（11 accessible、1 access_failed），0 悬空引用。
- **本地测试**：`python3 -m unittest discover -s tests` **339 tests OK**（2026-12-31 本地运行）。
- **CI 与包（已验证）**：提交 `eddb602523744f4324ef01796f4f076baff8b98f` 的 Actions run [52938458083](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52938458083) success（339 tests），artifact `18317938103` 已下载校验 `SHA256SUMS.txt` 全部 OK（CI source ZIP `dd22e98d...39392c`，255 entries；data ZIP `9b050188...82e7c2`，87 entries；SQLite `1c08bb55...3c2f74e`；RELEASE_INFO/DATA_MANIFEST 为 PARTIAL、1,000 完整 / 1,000 映射 / 12 Source / 剩余 9,000）。仓库外 clean-extract 后 339 tests OK，verify-baseline / audit / candidate_pipeline / review packets / database_v2 / visual_cli validate 全部通过。
- **`dist/` 重建**：由 commit `eddb602...` / run `52938458083` / artifact `18317938103` 重建（PARTIAL，1,000 完整 / 1,000 映射 / 12 Source / 剩余 9,000）：
  - 源码 `Visual_Engine_Development_PARTIAL-src.zip`：SHA-256 `e5d4d6ec57faac1f03099ac9fcded9b91154bfbe700795786af5e6c17290f7bb`
  - 数据 `Visual_Asset_Data_PARTIAL.zip`：SHA-256 `d4141f32fd4fc98fc8b5ae7373965941fa502823c6b162ec81deadea924708c9`
  - SQLite `visual-v2.sqlite`：SHA-256 `13c96c04aae1578013f5a19ac0f9b715036b38225517003045d13de1f36f2449`
  - `DATA_MANIFEST.json`：`87bf61ef40a3c106455d07976141604619dfd67998a6830f7ecf801ad85aab77`；`RELEASE_INFO.json`：`78817cea7bad62786b0b0608e7e3158e90635542b8ba74a4d1d57c6663f8d333`。

### 明确不含

- 10,000 条完整视觉资产（当前 1,000 条；9,000 条未完成）；
- 缺口领域（仿生学、地质矿物、植物形态、珠宝金工、世界神话、电影摄影）新增许可兼容公开来源与后续人工审核；
- 完整资产升级字段（research/domain/usage/combination 等）的独立人工复核；
- 独立事实审核、claim-level 来源定位、完整研究采集与抓取调度；
- 完整语义维度解析/可执行冲突规则、五差异变体、高阶商业导演模板、完整 18 项评估；
- 真实图像生成、图像/审美/原创性评估；
- 完整导入导出、多进程并发任务、浏览器 E2E、公网部署或最终 Release。

历史预发布构建记录见下方“2026-12-30 预发布状态（历史）”。更早哈希见历史段与 `docs/TEST_REPORT.md`。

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

### M1–M4 功能补强（不新增视觉资产）

- **存储与安全**：schema 迁移历史、完整性/外键检查、备份恢复（损坏拒绝）、SQL 注入/XSS/URL 协议/payload 上限回归。
- **迁移与队列**：63 条 legacy 种子幂等迁移（完整资产 1,000 → 1,063，规则派生候选态）；研究记录断点导入；同名概念可评审别名清单。
- **引擎**：维度兼容/冲突可执行规则；概念机制说明与变体差异轴；导演完整/短版/高阶三档与变量表；评估 20 项确定性结构检查并拒绝图像评估。
- **产品化**：CLI export/import；合成 10k/100k 基准；文档按 1,063/8,937 刷新。
- 状态保持 PARTIAL：10,000 数据门未达成（尚差 8,937），6 个领域低于每域 50；不得称为最终 V1.0。
- **CI 与包（已验证）**：commit `cb25238...` / Actions run [52950289908](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52950289908) success（371 tests），artifact 下载校验与仓库外 clean-extract（371 tests OK，verify-baseline/audit/pipeline/alias/CLI validate 通过）全部通过；`dist/` 已按该 commit/run 重建（PARTIAL，1,063 完整 / 1,000 映射 / 12 Source / 剩余 8,937）：
  - 源码 `Visual_Engine_Development_PARTIAL-src.zip`：`47718146b7f0edd4a2d244a922b0c7cf0cc6e2e8e900f88b6716f22b66a99e25`
  - 数据 `Visual_Asset_Data_PARTIAL.zip`：`d953bb6db207ec9b968d12d6c8313f91d5268a61aaf4112416b4e85cc50ab269`
  - SQLite `visual-v2.sqlite`：`183fb94642d9172bc252a05d6efc49c961089ad214f82ed773316d157b8186ee`
  - `DATA_MANIFEST.json`：`4da2fa9a10717d5f0bb1dd440f256ec2c54926cc842b40e5541989c3adaf281f`；`RELEASE_INFO.json`：`f5b03a6fb0be41ab23ba637e1be85d5100b9e496e4aa7a6da324072ddc412dc1`。
