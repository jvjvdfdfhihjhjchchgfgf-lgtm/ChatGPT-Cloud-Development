# 独立审查入口（开发中，PARTIAL）

当前不是最终审计包；此文件记录可复核入口，不能被理解为 V1.0 完成。状态：**PARTIAL（2026-12-31）**，完整视觉资产 **400 / 10,000**（尚差 9,600）。

- 仓库：`https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development`
- 代码根：`visual-engine/`
- 完整资产层提交：`8f7c56d03d277224bd79cdade4698d4a503eadc2`；抽样清单增量提交：`cbe82b3514760cc84c17f4229c484e243a9d353d`（均已推送 `main`）。
- 当前 CI：commit `cbe82b3...` 的 Visual engine run [52933993146](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52933993146) `completed/success`（339 tests），artifact `18315758756`（到期 `2027-01-07T08:47:15Z`）；下载校验、clean-extract 339 tests 与 packet smoke（41/59）通过。上一 run 52933227997（339 tests）针对未含 placeholder 高风险的清单；run 52930191591（334 tests）是完整资产层首次远端验证；后续 docs/dist 更新提交也会触发 CI。

## 当前核心入口与事实

- **统一严格 schema v1**：`domain_schema.py`；`Asset` 增加可选 `research`/`review` 子对象，仍是唯一核心资产模型。字段/边界见 `docs/DATA_MODEL.md`。
- **映射基线冻结**：`complete_assets.py`；`data/complete-assets/mapping_baseline.json`（ID `MAPBASE-569245aa52b19285`）以 SHA-256 冻结 400 条映射、4 个候选文件、100 条外部资产、公开知识层、12 条 Source、taxonomy 与 36 维输入。
- **完整视觉资产层 v1**：`data/complete-assets/visual_assets_v1.jsonl`，400 条严格 `Asset` v1，schema 400/400，`evidence_level="derived"`、`quality_status="researched"`，20/20 视觉域；`data/complete-assets/manifest.json` 记录领域分布、审核/研究诚实字段与 9,600 缺口。
- **审核边界**：400 条 `review` 只声明映射层人工接受（`review_scope="visual_mapping"`；3 个 human full_review 批次 `BATCH-d451ef2162f7791a` 100、`BATCH-ae1a145e0812bd2b` 200、`BATCH-134af71b2e420565` 100，manifest 哈希构建时重算校验）；升级字段 `enrichment_review_status="not_human_reviewed"`，人工审核 0 条。
- **Research 字段**：`fact` 400/400（378 条公开定义、22 条仅标识无定义）；`mechanism` 0/400，全部留空并标注 `mechanism_status="not_documented_in_selected_public_metadata"`；`visual_atoms`/`creative_translation`/`limits` 400/400；`visual_feature_origin="design_derivation"`。视觉域分配：外部 100 条 `external_source_domain`（`primary_domain`）；CKU 300 条 `cku_visual_domain_rule`（9 exact_title、63 keyword、228 source_default），是近似检索辅助。
- **统一只读目录**：`asset_catalog.py` 四层：`complete_asset=400`、`legacy_seed=63`、`research_atom=12`、`visual_mapping=400`；仅 `complete_asset` 计入 10,000。
- **六引擎闭环**：`six_engine_trial.py` + `data/complete-assets/six_engine_trial.json`；在 `VA-CVA-001`（Biomineralization）上跑通 Research → Asset → Dimension → Concept → Director → Evaluation；13 项结构检查通过；3 个严格 `Concept`/`DirectorPlan`/`EvaluationResult`；29/36 维显式 unknown；评估 1.0 仅为五项确定性文本/结构规则。**不是人工验收、事实核查或审美/图像评估。**
- **扩量候选（未审核、不计数）**：`candidate_pipeline.py` + `data/expansion/pipeline_report.json`；`candidate_review_packet.py` + `data/expansion/review_packets/`（外部 41 条、公开 CKU 59 条；决定字段为空、`pending_human_review`）；外部 wave2 400 条（`CVE-101`–`CVE-500`，`data/public-external/assets_wave2.jsonl` + 候选文件）与公开 CKU wave3 200 条（`CVA-301`–`CVA-500`，`data/cku-public/visual_candidates_expansion_wave3.jsonl`），全部 `auto_candidate`/`pending_review`/`not_formal_asset=true`；两个 `pending_human_review` 审核请求（`REVIEW-external_wave2`、`REVIEW-cku_wave3`），`human_accepted=0`、`promoted=false`。候选流水线合计 1,000，但只有 400 条计入 10,000。
- **统一 CLI / UI / SQLite**：
  - `visual_cli.py`：`status` 报告 `complete_visual_assets=400`、`target.remaining_to_10000=9600`、`catalog.by_layer`；`search`/`show` 支持 `--layer`；`validate --require-formal` 校验完整资产层。
  - `database_v2.py`：`assets=63`（legacy，`is_formal=0`）、`formal_visual_assets=400`（映射层）、`complete_assets=400` + `complete_fts`、`sources=12`、`dimensions=36`；`--complete-search` / `--complete-domain`。
  - `studio.py`：只读 loopback 工作台，新增“完整视觉资产 v1”检索/详情，映射区改标“映射层 · 人工接受视觉映射”。
  - `release_package.py`：生成 PARTIAL 源码/数据 ZIP、SQLite、`DATA_MANIFEST.json`、`RELEASE_INFO.json`、`SHA256SUMS.txt`；包含完整/待审数据并报告 400/400/12/9,600。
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

当前结果：本地 **339 tests OK**，远端 CI run `52933993146` **339 tests success**，下载 artifact clean-extract 通过；`dist/` 已按 commit `cbe82b3...` / run `52933993146` 重新构建并保持 PARTIAL 标注（哈希见 `docs/RELEASE_NOTES.md` 与 `dist/SHA256SUMS.txt`）。

## 仍未完成（不得声称通过）

- 10,000 条完整视觉资产（当前 400；9,600 缺口）；1,000 完整资产里程碑（尚差 600）。
- 600 条待审候选的真实人工审核与晋升；任何晋升需真实 human batch、manifest 校验与版本化基线刷新。
- 升级字段的独立人工复核；完整资产 `evidence_level=derived` / `quality_status=researched` 不是独立事实核验。
- 领域均衡：即使 600 条待审全部通过，仍有仿生学、地质矿物、植物形态、珠宝金工、世界神话、电影摄影 6 个领域低于每域 50 条，需要新的许可兼容公开来源。
- 完整语义维度解析/可执行冲突规则、五差异变体、高阶商业导演模板、完整 18 项评估、真实图像生成与视觉质量评估、完整导入导出、多进程并发、浏览器 E2E、公网部署与最终 V1.0 验收。

## 方法边界

系统当前为 Python 标准库确定性逻辑、字符串匹配、显式规则和模板编译；未接入外部生成模型或 embedding。来源/审核元信息部分为调用者声明，不是身份认证或独立事实核查；规则派生视觉特征不是科学验证。`dist/` 与 Actions artifacts 均为临时/历史构建产物，Git 历史与当前测试输出才是可复核证据。详见 `docs/ACCEPTANCE_REPORT.md`、`docs/ASSET_COVERAGE_REPORT.md`、`docs/KNOWN_LIMITATIONS.md`、`docs/SIX_ENGINE_LOOP.md`。
