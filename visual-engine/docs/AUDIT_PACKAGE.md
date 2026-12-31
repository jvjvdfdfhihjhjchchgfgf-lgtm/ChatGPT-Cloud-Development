# 独立审查入口（开发中，PARTIAL）

当前不是最终审计包；此文件记录可复核入口，不能被理解为 V1.0 完成。状态：**PARTIAL（2026-12-31）**，完整视觉资产 **1,063 / 10,000**（尚差 8,937），1,000 里程碑已达成（1,000 映射升级 + 63 legacy 迁移）。

- 仓库：`https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development`
- 代码根：`visual-engine/`
- 完整资产层历史提交：`8f7c56d03d277224bd79cdade4698d4a503eadc2`；抽样清单增量提交：`cbe82b3514760cc84c17f4229c484e243a9d353d`；wave2/wave3 接受与晋升改动将在本批次提交后记录新 commit/CI。
- 当前 CI：commit `cb25238...` / Actions run [52950289908](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52950289908) **success**（371 tests + smoke + package），artifact 下载校验与仓库外 clean-extract（371 tests OK，verify-baseline/audit/pipeline/alias/CLI validate 通过）；`dist/` 已按该 commit/run 重建为 PARTIAL（1,063 完整 / 1,000 映射 / 12 Source / 剩余 8,937），哈希见 `docs/RELEASE_NOTES.md` 与 `docs/TEST_REPORT.md`。此前 run `52938458083` 仅对应 1,000 完整资产版本。

## 当前核心入口与事实

- **统一严格 schema v1**：`domain_schema.py`；`Asset` 增加可选 `research`/`review` 子对象，仍是唯一核心资产模型。字段/边界见 `docs/DATA_MODEL.md`。
- **映射基线冻结**：`complete_assets.py`；`data/complete-assets/mapping_baseline.json`（ID `MAPBASE-47b94910be6a7389`，version 2）以 SHA-256 冻结 1,000 条映射、6 个候选文件、5 个批次、500 条外部资产（两个文件）、公开知识层、12 条 Source、taxonomy 与 36 维输入。
- **完整视觉资产层 v1**：`data/complete-assets/visual_assets_v1.jsonl`（1,000 条）+ `data/legacy-migration/legacy_assets_v1.jsonl`（63 条 legacy 迁移），共 1,063 条严格 `Asset` v1，schema 1,063/1,063，20/20 视觉域；`data/complete-assets/manifest.json` 记录领域分布、审核/研究诚实字段与 8,937 缺口。
- **审核边界**：1,000 条 `review` 只声明映射层人工接受（`review_scope="visual_mapping"`；3 个 human full_review 批次 `BATCH-d451ef2162f7791a` 100、`BATCH-ae1a145e0812bd2b` 200、`BATCH-134af71b2e420565` 100；以及 2 个抽样风险接受批次 `BATCH-b782f1884794144f` 400 条/41 抽样、`BATCH-5089a71f248e3190` 200 条/59 抽样；manifest 哈希构建时重算校验）；升级字段 `enrichment_review_status="not_human_reviewed"`，人工审核 0 条。CKU wave3 的规则近似域与 19 条 S04 占位 source_fact 已由用户明确接受为风险。
- **Research 字段**：`fact` 1,000/1,000（959 条公开定义、41 条仅标识无定义）；`mechanism` 0/1,000，全部留空并标注 `mechanism_status="not_documented_in_selected_public_metadata"`；`visual_atoms`/`creative_translation`/`limits` 1,000/1,000；`visual_feature_origin="design_derivation"`。视觉域分配：外部 500 条 `external_source_domain`（`primary_domain`）；CKU 500 条 `cku_visual_domain_rule`（9 exact_title、71 keyword、420 source_default），是近似检索辅助。
- **统一只读目录**：`asset_catalog.py` 四层：`complete_asset=1,000`、`legacy_seed=63`、`research_atom=12`、`visual_mapping=1,000`；仅 `complete_asset` 计入 10,000。
- **六引擎闭环**：`six_engine_trial.py` + `data/complete-assets/six_engine_trial.json`；在 `VA-CVA-001`（Biomineralization）上跑通 Research → Asset → Dimension → Concept → Director → Evaluation；13 项结构检查通过；3 个严格 `Concept`/`DirectorPlan`/`EvaluationResult`；29/36 维显式 unknown；评估 1.0 仅为五项确定性文本/结构规则。**不是人工验收、事实核查或审美/图像评估。**
- **扩量结果（已接受并晋升）**：`candidate_pipeline.py` + `data/expansion/pipeline_report.json`；`candidate_review_packet.py` + `data/expansion/review_packets/`（`status=accepted_and_promoted`，`human_accepted=600`，`promoted=true`；外部 41 条并集、公开 CKU 59 条并集；决定字段保持 null，因决定是批次级）。外部 wave2 400 条（`CVE-101`–`CVE-500`，`data/public-external/assets_wave2.jsonl` + 候选文件）与公开 CKU wave3 200 条（`CVA-301`–`CVA-500`，`data/cku-public/visual_candidates_expansion_wave3.jsonl`）已由真实人工批次晋升；原始候选文件保留 `auto_candidate`/`pending_review`/`not_formal_asset=true` 历史标记。`pending_candidates=0`，流水线合计 1,000，全部计入 10,000。
- **统一 CLI / UI / SQLite**：
  - `visual_cli.py`：`status` 报告 `complete_visual_assets=1000`、`target.remaining_to_10000=9000`、`catalog.by_layer`；`search`/`show` 支持 `--layer`；`validate --require-formal` 校验完整资产层。
  - `database_v2.py`：`assets=63`（legacy，`is_formal=0`）、`formal_visual_assets=1000`（映射层）、`complete_assets=1063` + `complete_fts`、`sources=12`、`dimensions=36`；`--complete-search` / `--complete-domain` / `--integrity` / `--restore`；`schema_history` 记录迁移链。
  - `studio.py`：只读 loopback 工作台，新增“完整视觉资产 v1”检索/详情，映射区改标“映射层 · 人工接受视觉映射”。
  - `release_package.py`：生成 PARTIAL 源码/数据 ZIP、SQLite、`DATA_MANIFEST.json`、`RELEASE_INFO.json`、`SHA256SUMS.txt`；包含完整/候选历史数据并报告 1,000/1,000/12/9,000。
- **编排与打包**：`asset_engine.py`、`director.py`、`concept_search.py`、`creative_delivery.py`、`typed_delivery.py` 支持 `layer="complete_asset"`；示例 `examples/creative-delivery-complete.json`（subject `VA-CVA-001`）。
- **来源**：`research/sources.json` 12 条（11 accessible、1 access_failed）；`source_registry.py --strict`、`asset_quality.py`、`research_audit.py` 均通过。
- **CKU 知识层**：公开 7,232 条/1,090 关系/12 领域/0 条 S01；私有 36,779 条/32 视觉映射只留工作区。知识资产不计视觉资产。

## 复核命令

```bash
cd visual-engine
python3 complete_assets.py verify-baseline
python3 complete_assets.py audit
python3 asset_catalog.py stats
python3 six_engine_trial.py
python3 candidate_pipeline.py
python3 candidate_review_packet.py
python3 visual_cli.py status
python3 visual_cli.py validate --require-formal
python3 database_v2.py --build --output build/visual-v2.sqlite
python3 database_v2.py --output build/visual-v2.sqlite --stats
python3 research_audit.py
python3 -m unittest discover -s tests
python3 release_package.py --out build/dist-verify --include-untracked
```

当前结果：本地 **371 tests OK**；commit `cb25238...` / Actions run `52950289908` success（371 tests），artifact 下载校验与仓库外 clean-extract 通过；`dist/` 已按该 commit/run 重建为 PARTIAL（1,063 完整 / 1,000 映射 / 12 Source / 剩余 8,937）。

## 仍未完成（不得声称通过）

- 10,000 条完整视觉资产（当前 1,063 = 1,000 映射升级 + 63 legacy 迁移；8,937 缺口）；1,000 完整资产里程碑已达成，但 6 个领域仍低于每域 50 条。
- 缺口领域补充许可兼容公开来源并再次人工审核晋升；任何晋升需真实 human batch、manifest 校验与版本化基线刷新。
- 升级字段的独立人工复核；完整资产 `evidence_level=derived` / `quality_status=researched` 不是独立事实核验；研究机制 0 条。
- 完整语义维度解析/可执行冲突规则、五差异变体、高阶商业导演模板、完整 18 项评估、真实图像生成与视觉质量评估、完整导入导出、多进程并发、浏览器 E2E、公网部署与最终 V1.0 验收。

## 方法边界

系统当前为 Python 标准库确定性逻辑、字符串匹配、显式规则和模板编译；未接入外部生成模型或 embedding。来源/审核元信息部分为调用者声明，不是身份认证或独立事实核查；规则派生视觉特征不是科学验证。`dist/` 与 Actions artifacts 均为临时/历史构建产物，Git 历史与当前测试输出才是可复核证据。详见 `docs/ACCEPTANCE_REPORT.md`、`docs/ASSET_COVERAGE_REPORT.md`、`docs/KNOWN_LIMITATIONS.md`、`docs/SIX_ENGINE_LOOP.md`。
