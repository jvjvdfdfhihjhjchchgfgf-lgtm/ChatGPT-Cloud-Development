# 独立审查入口（开发中）

当前不是最终审计包；此文件先记录可复核入口，不能被理解为 V1.0 完成。

- 仓库：`https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development`
- 审计基线 SHA：`7fb98e93f7715600f59330bd1ef2ba89a3cce1de`
- 基线审计提交 SHA：`ca19d69979f28626a706a6aa4b2b33811794b66a`
- 最新交付提交 SHA：`921331dda9c0b49116ea7e7abd20fb578b39ed14`
- 已提交预发布包构建 commit：`557bcfff2feb5fc87533d7104f547ebfe2fb28b6`
- 最新 schema 提交 SHA：`a095a536d7fe07b9c001f2989cf52e2da08dae4d`
- 最新 Actions run：`52810619371` success（Python 3.12，227 tests；artifact ID `18263554904`，到期 `2027-01-06T18:14:01Z`）。ZIP SHA-256 `49ae88963d0beebafffe14cdde0c96826d259f68e16263039c561439229125cf`，149 entries、单层 `visual-engine/`，无 build/cache/venv/.env；下载后干净解压通过 227 tests、SQLite build、audit/search/concept/creative delivery/UI CLI help。早期打包缺陷修复迭代见 TEST_REPORT。
- 核心目录：`visual-engine/`
- 统一严格 schema v1：`domain_schema.py`；模型字段/兼容策略：`docs/DATA_MODEL.md`。当前已定义但尚未全面接入遗留引擎/SQLite。
- 资产加载/SQLite 基础：`core.py`、`build.py`
- SQLite v2 多表索引/检索：`database_v2.py`；63 legacy 行 is_formal=0、6 Sources、36 dimensions、FTS/fallback；Actions run `52823875756` 通过 286 tests，artifact clean-extract 通过。
- 研究缺口队列：`research_queue.py`、`docs/RESEARCH_QUEUE.json`；18 个空分类是 queued target，不是资产。
- CKU 知识层：`cku_import.py`、`data/cku-public/`、`docs/CKU_INTEGRATION.md`。公开子集 7,232 条/1,090 关系/12 领域，排除全部 S01；私有全量 36,779 条/32 视觉映射只留工作区。知识资产不计视觉资产。
- CKU 视觉资产：`data/cku-public/visual_assets.jsonl`。100 条正式视觉资产由用户人工 batch `BATCH-d451ef2162f7791a` 晋升（reviewer=user，full_review，sample_rate=1.0）；`quality_status=researched`、`review_status=human_accepted`；`build/visual-assets.sqlite` 有 100 条 `promotion_log`。原始候选文件仍保留 candidate/non-formal 标记。
- 预发布打包：`release_package.py`；本地 `dist/` 已生成源码/数据 ZIP、SQLite、manifest、SHA-256，明确 PARTIAL；本源码/数据包均从该 commit 构建。
  - `Visual_Engine_Development_PARTIAL-src.zip` `39db369cd36de7e40a5a3322aea1b6fe9d4dc9daa3c5f91d11006c71d3b18dcb`
  - `Visual_Asset_Data_PARTIAL.zip` `d9dbb8e07252343cc21f13626a98e1ab4bc85a02313880900b07f06d223347a9`
  - `visual-v2.sqlite` `4861c6aac18c8f5b883ef004afbc9b44d51459a396af48cd224ef25fb0715e92`
  - 包构建 commit `eb86facbb9e41c81a01cdb51ff1baa361d8555af`；run `52857930271` 通过 307 tests，artifact `18283649138` 有效至 `2027-01-06T23:00:36Z`。下载后 source/data ZIP 均不含 `/dist/`、`/build/`、`__pycache__`，并包含 CKU 公开子集、100 条正式视觉资产与人工 batch 决策。
  - 更早的 run 是交付迭代记录；当前包是包含 CKU 公开数据和视觉候选的最新预发布构建。
- 资产目录和编译：`asset_engine.py`、`director.py`、`compiler.py`
- 研究卡与来源关联：`deep_research.py`、`research_enrichment.py`、`research/`
- 维度词汇匹配：`dimension_engine.py` + `dimension_registry.py` + `research/dimensions.json`；当前本地工作树登记 36 个 ID，依旧是确定性 substring cues，unknown 保持显式，权重未校准/冲突规则尚非全执行。dimension commit `9ec75d65c1ef3af8286a8b70277c70cb2b92d10e` 的 Actions run `52817604350` 通过 258 tests；artifact clean-extract/36-dimension brief smoke passed。
- 概念/交付：`concept_search.py`、`creative_delivery.py`、`master_template.py`；typed 适配器为 `typed_delivery.py`（严格 Concept/DirectorPlan/Evaluation；Actions run `52820836794` 通过 264 tests，artifact clean-extract）。
- 规则评估/冲突：`conflicts.py`、`quality_gate.py`、`delivery_eval.py`、typed evaluation；不是图像美学模型。typed evaluation 只检查五项文本/结构性质，documents 在 `docs/EVALUATION_ENGINE.md`。
- 本地 UI：`studio.py`；默认只监听 loopback。当前有状态、全域搜索/详情、brief 拆解和确定性组合；不是完整管理 UI。
- Unified CLI / 任务：`visual_cli.py`、`task_store.py`；SQLite checkpoint/resume 由 run `52822572147` 验证，artifact `18271002157` clean-extract；当前只注册只读 asset audit handler。
- 审计命令：`cd visual-engine && python3 research_audit.py`
- 迁移只读预检：`migration_preflight.py`；报告 `docs/MIGRATION_PREFLIGHT.md` / `.json`。确认 63 条当前均未通过 formal Asset v1 校验；没有实际改写或迁移。Actions run `52812959922` 通过 232 tests；artifact `18265598159` 下载并 clean-extract smoke 通过。
- Source lifecycle / quality checks：`source_registry.py`、`asset_quality.py`、`research/sources.json`、`docs/RESEARCH_WORKFLOW.md`。真实研究 batch 001 有 6 条 source records、12 条可解析 research refs；报告在 `docs/RESEARCH_BATCH_001.md`。Actions run `52815971646` 通过 254 tests；artifact 已 clean-extract。source status 不构成独立事实审核。
- 资产统计：`docs/ASSET_COVERAGE_REPORT.md`
- 基线审计：`docs/BASELINE_AUDIT.md`
- 主任务表：`docs/MASTER_TASKS.md`
- 测试：`docs/TEST_REPORT.md`
- 验收差距：`docs/ACCEPTANCE_REPORT.md`

## 方法边界

系统当前主要是 Python 标准库确定性逻辑、字符串匹配、显式规则和模板编译；未接入外部生成模型或 embedding。可离线执行的现有模块不需要付费 API。数据内有外部来源 URL 但本审计未联网访问、未验证 URL 可用性，也不能证明来源内容准确或授权状态。审核/来源元信息部分由调用者声明，不是身份认证。原创设计种子与研究事实必须分开。当前没有对成品图像做评估。

## 当前真实数字与未完成项

查看 `docs/ASSET_COVERAGE_REPORT.md` 和 `docs/ACCEPTANCE_REPORT.md`。当前 63 条 legacy 记录、60 个规范化名称、3 组重名、100 条 CKU 正式视觉资产；10,000 视觉资产目标仍未达成。技术债务/下一步按 `docs/MASTER_TASKS.md` 跟踪。本文件待项目最终验收时补上最终 SHA、最终目录、动作编号、构建物位置与散列、完整端到端证据和剩余限制。
