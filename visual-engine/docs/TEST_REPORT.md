# 测试报告

## 最新增量：wave2/wave3 人工接受、晋升与 1,000 完整资产（2026-12-31）

- 状态：**PARTIAL**；完整视觉资产 **1,063 / 10,000**（尚差 8,937；1,000 里程碑已达成 = 1,000 映射升级 + 63 legacy 迁移）；映射层 1,000、research_atom 12、CKU 公开知识 7,232、待审候选 0 分账统计。
- 真实人工批次：`BATCH-d451ef2162f7791a` 100、`BATCH-ae1a145e0812bd2b` 200、`BATCH-134af71b2e420565` 100（full_review）；`BATCH-b782f1884794144f` external_wave2 400（抽样并集 41，采样率 0.1025）、`BATCH-5089a71f248e3190` cku_wave3 200（抽样并集 59，采样率 0.295）。用户明确接受 CKU wave3 规则近似域与 19 条 S04 占位 source_fact 风险；无拒绝项。
- 本地命令：`cd visual-engine && python3 -m unittest discover -s tests` → **339 tests OK**（0 fail / 0 skip，2026-12-31 本地运行）。
- 关键测试更新：`test_complete_assets.py`（1,000 条 schema round-trip、基线 v2 冻结 1,000 映射/6 候选/2 外部资产/5 批次、6 个缺口领域、manifest/审计与 1,000 条临时根重建）；`test_candidate_pipeline.py`（1,000 完整、0 待审、600 条原始 wave 候选保留历史标记但已晋升、两个审核请求 accepted_and_promoted 与批次 ID/manifest）；`test_candidate_review_packet.py`（清单解析为 accepted_and_promoted、human_accepted 400/200、promoted=true、逐项决定仍 null、抽样 40/20、高风险并集 41/59）；`test_cku_visual.py`、`test_formal_visual_assets.py`、`test_visual_expansion_plan.py`、`test_database_v2.py`、`test_release_package.py`、`test_six_engine_trial.py`、`test_visual_cli.py` 全部更新为 1,000 条分层计数。
- 数据产物按新状态重新生成：`data/cku-public/visual_review_report.json`（1,000 候选/1,000 promoted）、`formal_visual_audit.json`（1,000 映射）、`visual_expansion_plan.json`（1,000 正式/0 待审）、`data/complete-assets/six_engine_trial.json`（1,000 条、13 项检查通过）、`data/expansion/pipeline_report.json`（0 待审、all_checks_passed）、`data/expansion/review_packets/*`（accepted_and_promoted）。
- 远端 CI：提交 `eddb602523744f4324ef01796f4f076baff8b98f` 的 Actions run [52938458083](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52938458083) **success**（339 tests + 全部 smoke + 打包），artifact `18317938103`（`visual-engine-development`，到期 `2027-01-07T09:19:59Z`）。
- 下载 artifact 校验：`SHA256SUMS.txt` 全部 OK；source ZIP `dd22e98d2953ad44bcc523f57d8d2cce631a111b09883af0bdf91bf44329392c`（255 entries）、data ZIP `9b050188ed54924d5cbb0da9317812d916c5705c031eea4ff6b82e19cb82e7c2`（87 entries，含完整资产、1,000 映射、5 批次、review packets，无 private/S01）、SQLite `1c08bb55cacfd594d1292e6cb7b903551262c252d03fb5df737f2f9803c2f74e`；`RELEASE_INFO.json`/`DATA_MANIFEST.json` 为 PARTIAL、commit `eddb602...`、ci_run `52938458083`、complete 1,000 / schema-valid 1,000 / mapping 1,000 / sources 12 / remaining 9,000。
- 仓库外 clean-extract：解压 CI source ZIP 到仓库外临时目录，`python3 -m unittest discover -s tests` → **339 tests OK**；`complete_assets.py verify-baseline`（`MAPBASE-47b94910be6a7389` v2）、`audit`（1,000/1,000、20/20、PARTIAL、9,000）、`candidate_pipeline.py`（1,000 完整、0 待审、all_checks_passed）、`candidate_review_packet.py`（`accepted_and_promoted`、human_accepted 600、批次 `BATCH-b782f1884794144f`/`BATCH-5089a71f248e3190`、union 41/59）、`database_v2.py --stats`（complete 1,000 / mapping 1,000 / legacy formal 0 / sources 12）与 `visual_cli.py validate --require-formal`（valid=true）均通过。
- 本地 `dist/` 已按最终 commit `eddb602...` / run `52938458083` / artifact `18317938103` 重建（PARTIAL，1,000 完整 / 1,000 映射 / 12 Source / 剩余 9,000）：source ZIP `e5d4d6ec57faac1f03099ac9fcded9b91154bfbe700795786af5e6c17290f7bb`、data ZIP `d4141f32fd4fc98fc8b5ae7373965941fa502823c6b162ec81deadea924708c9`、SQLite `13c96c04aae1578013f5a19ac0f9b715036b38225517003045d13de1f36f2449`、`DATA_MANIFEST.json` `87bf61ef40a3c106455d07976141604619dfd67998a6830f7ecf801ad85aab77`、`RELEASE_INFO.json` `78817cea7bad62786b0b0608e7e3158e90635542b8ba74a4d1d57c6663f8d333`；`SHA256SUMS.txt` 全部 OK，ZIP 无 build/cache/dist/private，两个 ZIP 分别 255/87 entries。
- 关键口径：`six_engine_trial` 评估 1.0 仅表示五项确定性文本/结构规则通过；29/36 维保持显式 unknown；机制 0 条；升级字段人工审核 0 条；映射层人工接受 1,000 条不代表升级字段已人工审核；6 个领域仍低于每域 50 条。

## 历史增量（400 条阶段，已被 1,000 条状态取代）：待审候选人工抽样清单（2026-12-31）

- 状态：**PARTIAL**；完整视觉资产 **400 / 10,000**（尚差 9,600）；映射层 400、legacy 63、research_atom 12、CKU 公开知识 7,232 分账统计。
- 代码提交：`cbe82b3514760cc84c17f4229c484e243a9d353d`（抽样清单增量，含 placeholder 高风险规则、`candidate_review_packet.py`、测试与 `data/expansion/review_packets/`）；文档/dist 追加提交单独记录。Python 本地 3.14.10；workflow 配置 Python 3.12。
- 本地命令：`cd visual-engine && python3 -m unittest discover -s tests` → **339 tests OK**（0 fail / 0 skip，2026-12-31 本地运行）。
- 新增/更新测试覆盖：
  - `tests/test_complete_assets.py`（8）：基线冻结与漂移拒绝、400 条 schema round-trip、分层计数与 PARTIAL/9,600、来源引用与视觉域覆盖、映射层人工接受 vs 升级字段未审核、机制留空、领域规则、统一目录分层与 catalog 只读适配。
  - `tests/test_six_engine_trial.py`（3）：六引擎试验结构检查、3 个严格 typed 记录与 unknown 保持、研究链接/评估边界、保存的试验报告一致性。
  - `tests/test_candidate_pipeline.py`（5）：600 条待审候选与 400 完整资产无重叠、流水线 1,000 但仅 400 计入目标、两个 pending 审核请求不声称人工接受、manifest 哈希、领域规划与 6 个缺口领域。
  - `tests/test_candidate_review_packet.py`（5）：抽样清单仍 `pending_human_review` / `human_accepted=0` / `promoted=false`、 deciding fields 为空；确定性 10% 抽样（40/20）；高风险全量合并且并集为 41/59；含 placeholder_source_fact 规则；manifest hash 与流水线/原始候选一致；Markdown 含 ID 与人工确认说明。
  - 更新 `test_visual_cli.py`、`test_studio.py`、`test_release_package.py`、`test_database_v2.py`、`test_research_audit.py`、`test_source_registry.py`：12 Sources、400 完整资产分层、`--layer` / `--complete-search`、完整资产区块与打包计数。
- 本地 CI 等价检查（2026-12-31 本地工作树，全部通过）：
  - `python3 -m unittest discover -s tests` → 339 tests OK；`python3 build.py`；`python3 -m compileall -q ...`（workflow 列表含 `candidate_review_packet.py` 与 tests）。
  - Research/brief/dimension/typed/UI demos 与 JSON 解析；`source_registry.py --strict`、`asset_quality.py`、`research_audit.py`、`migration_preflight.py`。
  - CLI/task smoke：`status`、`dimensions`、`search`、`task create/run/results`、`studio.py --help`。
  - SQLite v2：`--build` + `--stats` 断言 `assets=63, sources=12, dimensions=36, complete_assets=400, formal_asset_count=0, complete_visual_asset_count=400, mapping_layer_visual_asset_count=400, PARTIAL`；`--complete-search Biomineralization` 首条 `VA-CVA-001`；backup 与 research queue 生成成功。
  - 完整资产层 smoke：`complete_assets.py verify-baseline` / `audit`、`asset_catalog.py stats`（`by_layer` 4 层）、`visual_cli.py validate --require-formal`、`six_engine_trial.py`（`all_checks_passed=true`）、`candidate_pipeline.py`（400 完整 + 600 待审 = 1,000 流水线，仅 400 计入目标，PARTIAL）。
  - 人工抽样清单 smoke：`candidate_review_packet.py` 本地运行通过；index 为 `pending_human_review`、`human_accepted=0`、`promoted=false`；external wave2 `sample=40 / high_risk=1 / union=41`，CKU wave3 `sample=20 / high_risk=42 / union=59`（含 19 条 placeholder fact 高风险）；所有候选仍 `pending_review`、`not_formal_asset=true`。
  - CKU 公开知识 smoke：公开 7,232 条/S01=0；`cku_visual` 校验 400 候选/400 关联；promotion dry-run/run/export 400；review audit 400 promoted。
  - Creative delivery：legacy 与 complete 层（`examples/creative-delivery-complete.json`，subject `VA-CVA-001`）typed delivery 均通过。
  - 本地打包演练：`python3 release_package.py --out build/dist-test --include-untracked` 成功；`RELEASE_INFO.json` / `DATA_MANIFEST.json` 为 `PARTIAL`、`complete_visual_assets=400`、`mapping_layer_visual_assets=400`、`registered_sources=12`、`remaining_to_10000=9600`；source/data ZIP 均无 build/cache/dist/private/S01；data 包含 `data/complete-assets/*`、`data/expansion/pipeline_report.json`、wave2/wave3 待审候选与 `visual-v2.sqlite`。提交后已按 commit `8f7c56d...` / run `52930191591` 重新构建 `dist/`，并随文档更新提交。
- 本地演练修正：`visual_cli.py status > build/cli-status.json` 原先只在新 smoke 步骤生成，已在 CLI smoke 步骤补上；complete 层 typed delivery 需要 `examples/creative-delivery-complete.json`（subject `VA-CVA-001`），已加入示例并更新 workflow。
- **GitHub Actions（上一代码版本，2026-12-31）**：commit `8f7c56d03d277224bd79cdade4698d4a503eadc2` 的 Visual engine run [52930191591](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52930191591) `completed/success`，job `163870847277` 全部步骤成功（Test and build、Research/brief、CLI/task、SQLite v2、Complete asset layer & six-engine trial、CKU public knowledge、Delivery gate、Scoped batch、Creative delivery、Package、upload-artifact）；日志确认 `Ran 334 tests`。Artifact `visual-engine-development`，ID `18314348484`，9,157,289 bytes，到期 `2027-01-07T08:19:24Z`。
- 下载 artifact 校验：`SHA256SUMS.txt` 全部 OK；source ZIP `ac150b00bf4f060bf0a0c0f4b7ab36abe7245e833f0563a50f1e86037b16af97`（248 entries）、data ZIP `feee48c9c1a84b3346fe77a4e8fc3b3336ef3f581715aff1f378158d001fc2dd`（82 entries）、SQLite `c7ca1e9e7ec3ec9225426a5163120293d8ed9b41b9db0dc62b9f82782bbea476`；`RELEASE_INFO.json` 为 PARTIAL、commit `8f7c56d...`、ci_run `52930191591`，counts：complete 400 / schema-valid 400 / mapping 400 / sources 12 / remaining 9600；ZIP 无 `/build/`、`/dist/`、`__pycache__` 或私有数据，data 包含 `data/complete-assets/*`、`data/expansion/pipeline_report.json`、wave2/wave3 待审候选与 SQLite。
- 下载后 clean-extract：在仓库外临时目录解压 source ZIP，`python3 -m unittest discover -s tests` → **334 tests OK**；`complete_assets.py verify-baseline`（`MAPBASE-569245aa52b19285`）、`complete_assets.py audit`（400/400、PARTIAL、9,600）、`candidate_pipeline.py`（400 + 600 = 1,000 流水线，仅 400 计入）、`database_v2.py`（complete 400 / mapping 400 / legacy formal 0 / sources 12）与 `visual_cli.py validate --require-formal` 均通过。注：若把源码 ZIP 解压到本仓库目录内部，`test_release_package` 的 `git ls-files` 会受外层仓库影响而报 "no tracked project files found"；在仓库外干净目录解压即通过，这是测试环境路径效应，不是包内容问题。
- **最新远端 CI（抽样清单增量，2026-12-31）**：commit `cbe82b3514760cc84c17f4229c484e243a9d353d` 的 Visual engine run [52933993146](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52933993146) `completed/success`，job `163883473184` 全部步骤成功，日志确认 `Ran 339 tests`；`candidate_review_packet.py` smoke（含 placeholder 高风险后 external 41 / CKU 59）与 data ZIP 清单断言通过。Artifact `18315758756`，9,283,120 bytes，到期 `2027-01-07T08:47:15Z`。
- 下载该 artifact 校验：`SHA256SUMS.txt` 全部 OK；CI 内 source ZIP `579f4aa3888ff45585fbd78a093daa0c27387feeaa31e9625fa795343aa9f1ee`（255 entries）、data ZIP `ba5e939c0d6febd91c63d2b0e7e92567b4180e07426df832f93a0bed10b927f7`（87 entries）、SQLite `c7ca1e9e7ec3ec9225426a5163120293d8ed9b41b9db0dc62b9f82782bbea476`、`DATA_MANIFEST.json` `6afa438436f1eafee73352d709e163c394f7ac5506e353235d2a887964a6e990`、`RELEASE_INFO.json` `2ed8229cfa8c6aedcad1b1a6e5605eaf6eae4694410ef282494094b986a188e0`；ZIP 无 build/cache/dist/private。仓库外 clean-extract 后 **339 tests OK**，data ZIP 内 `index.json` 断言 external union 41、CKU high 42/union 59、pending 且 `human_accepted=0`，`candidate_review_packet.py --output-dir ...` 同样通过。
- `dist/` 已按 commit `cbe82b3...` / run `52933993146` 重建并更新 `SHA256SUMS.txt`（当前哈希见 `docs/RELEASE_NOTES.md`）。前一提交 `fdf644e...`（run `52933227997`，artifact `18315274845`）的历史包仅含当时 24 条 CKU 高风险规则，已被本构建替代；后续 docs/dist 更新提交仍会触发 CI，功能证据由 run 52933993146 建立。
- 关键口径：`six_engine_trial` 评估 1.0 仅表示五项确定性文本/结构规则通过；29/36 维保持显式 unknown；机制 0 条；升级字段人工审核 0 条；候选流水线 1,000 不等于 1,000 条完整资产。

## 历史测试记录（截至 2026-12-30）

- 日期：2026-12-30（环境日期）
- 审计基线 SHA：`7fb98e93f7715600f59330bd1ef2ba89a3cce1de`
- Python：本地 Python 3.14.10；CI workflow 配置 Python 3.12。
- 测试命令：`cd visual-engine && python3 -m unittest discover -s tests -q`

### 本地结果

| 运行 | 用途 | 测试数 | 通过 | 失败 | 跳过 |
|---|---|---:|---:|---:|---:|
| 基线审计 | 修改前现有测试套件 | 211 | 211 | 0 | 0 |
| 本批次审计器 | 加入 `test_research_audit.py` 后 | 215 | 215 | 0 | 0 |
| schema commit / Actions run `52810619371` | `test_domain_schema.py` 纳入 CI | 227 | 227 | 0 | 0 |
| migration-preflight commit / Actions run `52812959922` | 只读预检纳入 CI | 232 | 232 | 0 | 0 |
| source/evidence gate commit / Actions run `52814114214` | Source registry + asset quality gate 纳入 CI | 250 | 250 | 0 | 0 |
| 真实研究 batch 001 commit / Actions run `52815971646` | 5 条可访问来源 + 1 条访问失败 + research refs | 254 | 254 | 0 | 0 |
| 36-dimension commit / Actions run `52817604350` | typed registry + lexical decomposition 纳入 CI | 258 | 258 | 0 | 0 |
| typed delivery commit / Actions run `52820836794` | 36 维角色映射 + typed Concept/DirectorPlan/Evaluation | 264 | 264 | 0 | 0 |
| unified CLI/UI/task commit / Actions run `52822572147` | SQLite checkpoint/resume + CLI + HTML UI | 278 | 278 | 0 | 0 |
| SQLite v2/research queue commit / Actions run `52823875756` | 多表索引、中文短词 fallback、备份、空分类 queue | 286 | 286 | 0 | 0 |
| release package / final CI run `52825959007` | 源码/数据 ZIP、SQLite、manifest、SHA-256、secret scan | 288 | 288 | 0 | 0 |
| delivery evidence / final run `52827737478` | 当前交付提交、dist 与文档证据 | 288 | 288 | 0 | 0 |
| CKU 知识层+视觉候选 / Actions run `52838086999` | 公开/私有分流、自包含重建、12 条手工候选 | 294 | 294 | 0 | 0 |
| 自动视觉候选 factory + review / Actions run `52846592152` | 12 curated + 88 auto、100 条候选预审与 human 决定门 | 298 | 298 | 0 | 0 |
| 当前正式视觉资产晋升事务+batch review 本地工作树 | human-only promotion、batch 抽样/manifest、dry-run、事务/审计日志 | 307 | 307 | 0 | 0 |

审计器批次测试覆盖记录/规范化名称重复和状态拆分、taxonomy/来源统计、损坏 JSON 明确失败、空目录拒绝。schema 批次新增 12 项测试，覆盖模型 round-trip、未知/缺失字段、schema version、时间/分数约束、nested JSON 和拒绝将旧 seed 静默迁移。migration preflight 再新增 5 项测试，覆盖只读不变、重复候选、formal record 检测、strict 退出码、输出不覆盖和坏输入；source registry + quality gate 新增 18 项测试，覆盖来源 schema/ID、悬空引用、证据状态和禁止 promotion。Actions run `52814114214` 的 source/evidence suite 250/250 通过；随后 research batch 001 的完整 suite 254/254 通过。Dimension batch 的 Actions run `52817604350` 通过 258/258。`compileall`、source/quality/audit JSON、dimension registry/brief demo 和 clean-extract tests 均成功。

## GitHub Actions

- 基线：Visual engine run [52804790999](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52804790999)，状态 `completed/success`，head SHA `7fb98e93f7715600f59330bd1ef2ba89a3cce1de`。
- 本批次：Visual engine run [52809096757](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52809096757)，状态 `completed/success`，head SHA `ca19d69979f28626a706a6aa4b2b33811794b66a`。完整 suite 为 215 tests；构建/demo/smoke/package 全部步骤成功。
- Actions artifact `visual-engine-development`，ID `18265675411`，357,142 bytes，当前未过期，显示到期 `2027-01-06T18:05:35Z`；这是 7 天临时开发构建物，不是最终 V1.0 发布包。
- Run `52809096757` 下载检查：ZIP SHA-256 `781038882de8d13e8598959ab54cd379ac0d1cdce88722e14673b4734e57130d`，`unzip -t` 成功，但包含运行生成的 `build/` 与 `__pycache__/`；因此修正 workflow 打包。
- 第一次打包修正版 commit `998281e91f5a37da1cd6dec3feeeb7370777aeee` 的 run [52809437474](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52809437474) `completed/success`，215 tests；artifact ID `18265506119`，125,294 bytes，到期 `2027-01-06T18:07:20Z`。下载 ZIP SHA-256 `9255d8b91325a850aa5a35b1f90470560f3eff0a24c67c44bfa525091a15f3fc`，147 entries，`unzip -t` 成功且无 `build/`、`__pycache__/`、`.venv/`、`.env`；但路径重复为 `visual-engine/visual-engine/`，干净提取测试因此失败（tests 目录不在预期层级）。
- 最终修正版 commit `d405485ee85ddb66bef3a79e4cd36bb12d838663` 的 Actions run [52809779043](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52809779043) `completed/success`，215 tests；artifact ID `18264238859`，126,080 bytes，到期 `2027-01-06T18:09:20Z`。下载 ZIP SHA-256 `bd0bf9160fbd71127638e66ed1c64630b71d891bea4a56db975d8a6c6df375f5`，146 entries，`unzip -t` 通过，路径为单层 `visual-engine/`，无 build/cache/venv/.env。
- Schema commit `a095a536d7fe07b9c001f2989cf52e2da08dae4d` 的 run `52810619371` 通过 227 tests；artifact 历史详情留档。
- Dimension commit `9ec75d65c1ef3af8286a8b70277c70cb2b92d10e` 的 Actions run [52817604350](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52817604350) `completed/success`，258 tests；artifact ID `18267499288`，180,596 bytes，到期 `2027-01-06T18:53:59Z`。ZIP SHA-256 `952e01632006c57b45b9a33107515a7c70a7e1f577f3b2d2f986f86c9fa937f9`，163 entries，clean single-root。
- 最新 artifact clean-extract 后 258 tests 通过；registry 36 维，brief matched 6/unknown 30，unknown dimension 没有 inferred value。完整语义解析/冲突规则执行尚未实现。
- Migration-preflight commit `f2205a314eeac20106ccba7aa6b1756aea682fa8` 的 run [52812959922](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52812959922) `completed/success`，日志确认 232 tests；artifact ID `18265598159`，151,336 bytes，到期 `2027-01-06T18:27:24Z`。ZIP SHA-256 `6fb44368eaf0fe787e4854afe69f559db0018e0cc426f874c7976ffa2b6fb089`，153 entries，正确单层且无 build/cache/venv/.env。
- Source/evidence gate commit `b6328640c3b9547f0249507b40ea8b5f1b122334` 的 run [52814114214](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52814114214) `completed/success`，250 tests；artifact ID `18268125152`，161,605 bytes，到期 `2027-01-06T18:33:55Z`。ZIP SHA-256 `0f133fb1d51d733e5b258821835a88486b75200bd15ab40a8395b26906787d4e`，159 entries，正确单层、无 build/cache/venv/.env。
- Research batch 001 commit `982b475e6ef0477272a54e5b1c50761827fc053f` 的 run [52815971646](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52815971646) `completed/success`，254 tests；artifact ID `18266913854`，167,952 bytes，到期 `2027-01-06T18:44:26Z`。ZIP SHA-256 `67b0d1f9d97c86630a910db1c4f490a437477e06f0a88999691008203692588e`，160 entries，正确单层、无 build/cache/venv/.env。
- Typed delivery commit `8ba79440c29800786b431d618dc2685e70862df3` 的 run `52820836794` 通过 264 tests，artifact 历史信息留档。
- Unified CLI/UI/task commit `2f614969a79e58c335347f90788d1e9818b5be9c` 的 Actions run [52822572147](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52822572147) `completed/success`，278 tests；artifact ID `18271002157`，205,790 bytes，到期 `2027-01-06T19:22:44Z`。ZIP SHA-256 `828b5064162fa641c35fe05143bffc4b38b3c7d5eed81566624fc441d86d6bc7`，176 entries，clean single-root。
- 下载 artifact 并 clean-extract 后 278 tests；CLI status/task create/run/results、task completed、promotion false、UI help 和 36 维/typed checks 通过。
- SQLite v2/research queue commit `00600f73811499dfc59b049de38982161ab2fb61` 的 Actions run [52823875756](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52823875756) `completed/success`，286 tests；artifact ID `18271865064`，216,575 bytes，到期 `2027-01-06T19:30:24Z`。ZIP SHA-256 `3236b3011824fdcbd197f959702291c6ccc9903717b5ae7d11b1517b771e8b1c`，183 entries，clean single-root。
- 下载 artifact 并 clean-extract 后 286 tests；v2 索引 63 assets/6 sources/36 dimensions、formal_asset_count=0、queue 18 个空分类（counts_as_asset=false）通过。
- 最新发布包提交 `557bcfff2feb5fc87533d7104f547ebfe2fb28b6` 的 Actions run [52825959007](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52825959007) `completed/success`，288 tests；artifact ID `18271384993`，642,987 bytes，到期 `2027-01-06T19:42:36Z`。下载后确认 development/source/data ZIP 均不含 `/dist/`、`/build/`、`__pycache__`，数据包含 49 个文件。
- 提交到 `dist/` 的预发布包（PARTIAL）：
  - 源码 ZIP `Visual_Engine_Development_PARTIAL-src.zip` SHA-256 `39db369cd36de7e40a5a3322aea1b6fe9d4dc9daa3c5f91d11006c71d3b18dcb`
  - 数据 ZIP `Visual_Asset_Data_PARTIAL.zip` SHA-256 `d9dbb8e07252343cc21f13626a98e1ab4bc85a02313880900b07f06d223347a9`
  - SQLite `visual-v2.sqlite` SHA-256 `4861c6aac18c8f5b883ef004afbc9b44d51459a396af48cd224ef25fb0715e92`
  - 这些 hash 与 `dist/SHA256SUMS.txt` 一致；包内 `RELEASE_INFO.json` 明确 `release_status: PARTIAL`。
- 最终交付提交 `921331dda9c0b49116ea7e7abd20fb578b39ed14` 的 Actions run [52827737478](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52827737478) 通过 288 tests；artifact `18271343651`，到期 `2027-01-06T19:53:23Z`。已提交 `dist/` 包仍是 `557bcff...` 构建物。
- 正式视觉资产交付 commit `eb86facbb9e41c81a01cdb51ff1baa361d8555af` 的 Actions run [52857930271](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52857930271) `completed/success`，307 tests；artifact ID `18283649138`，4,931,744 bytes，到期 `2027-01-06T23:00:36Z`。下载/本地 dist 检查包含 100 条正式视觉资产与人工 batch 决策。
- 公开子集 7,232 条可独立重建/检索，私有 36,779 条仅留工作区；公开/私有分流、S01 排除和 12 条手工候选通过。
- 当前新增 88 条自动候选（`cku_visual_factory.py`，全部 auto_candidate/pending_review），合计 100 条候选全部通过公开来源/36 维/公开 DB 关联校验；factory 输出确定性已本地验证。
- 新增 `cku_visual_review.py`：预审 100 条候选，88 auto_pre_review、12 curated、0 needs_fix、0 promoted；human accept 才进入 promotable，ai_assisted 不可晋升。Actions run [52846592152](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52846592152) 通过 298 tests；artifact `18281025370` 有效至 `2027-01-06T21:47:16Z`。
- 当前新增 `cku_visual_promote.py` 晋升事务和 `cku_visual_batch.py` 批量人工审核：human accept 可晋升、AI assisted 不晋升、batch 样本不足/manifest 篡改拒绝、dry-run 不写库。用户确认全部 100 条候选通过人工审核后，已以 human batch `BATCH-d451ef2162f7791a`（reviewer=user，full_review=true，sample_rate=1.0）晋升 100 条正式视觉资产；`quality_status=researched`、`review_status=human_accepted`，`promotion_log=100`。本地 307 tests；Actions run `52857930271` 通过。
- 这些包不是最终 V1.0；完整 UI 浏览器交互、真实图像评估和 10,000 正式资产仍未验收。
- Runner 输出 Node.js 20 deprecation annotation；checkout/setup-python/upload-artifact 步骤被 runner 强制切换到 Node.js 24，当前 run 成功，后续需跟踪依赖版本迁移。

## 覆盖范围和限制

本测试集覆盖仓库现存各模块的一些单元行为与 CI demo。测试数量不等于业务验收通过。未验证 10,000 条数据质量、专家事实审核、真实中断恢复、干净目录完整安装/UI 端到端、百万级检索性能、模型适配、视觉成品美学评估或完整 V1.0 流程。没有报告覆盖率百分比或未运行测试为通过。

## M1–M4 增量（2026-12-31，工作树）

- **M1**：`tests/test_security.py`（SQL 注入参数化、UI HTML 转义、Source URL 协议白名单、payload 上限、损坏库检测、恢复拒绝损坏备份）；任务可靠性（多进程并发不损坏、OS 强杀后断点恢复每项恰好一次）。
- **M2**：`tests/test_legacy_migration.py`（63 条迁移过严格 Asset v1、幂等、保 ID/特征、规则派生标注、不修改源 JSON）；`tests/test_research_importer.py`（导入幂等、变更重导、队列条目语义）；别名清单（保留 ID、决策为空、禁自动合并/删除）。
- **M3**：维度规则（声明冲突/兼容检出、未声明组合不推断、brief 标记未评估维度）；概念机制（变体差异轴、机制说明）；导演三档 + 变量表；评估 20 项结构检查 + 拒绝图像评估。
- **M4**：`tests/test_export_import.py`（导出 1,063 条 JSONL+manifest、导入仅暂存、坏记录报告）；`performance_benchmark.py` 合成 10k/100k 导入/查询时延（synthetic）。
- 远端 CI：commit `cb252385...` 的 Actions run [52950289908](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52950289908) **success**（371 tests + 全部 smoke + package）；artifact 下载校验 `SHA256SUMS.txt` 全部 OK（CI source ZIP 269 entries、data ZIP、SQLite；RELEASE_INFO 为 PARTIAL、commit `cb25238...`、ci_run `52950289908`、complete 1,063 / schema-valid 1,063 / mapping 1,000 / sources 12 / remaining 8,937）。
- 仓库外 clean-extract（CI source ZIP）：`python3 -m unittest discover -s tests` → **371 tests OK**；`complete_assets.py verify-baseline`（`MAPBASE-47b94910be6a7389` v2）、`audit`（1,063/1,063、20/20、PARTIAL、8,937、mapping accepted 1,000 / legacy 迁移 63 / enrichment 0）、`candidate_pipeline.py`（1,063 完整、0 待审、all_checks_passed）、`alias_migration.py audit`（3 组同名、3 未决、0 自动合并/删除）、`visual_cli.py validate --require-formal`（valid=true）全部通过。
- 本地 `dist/` 已按最终 commit `cb25238...` / run `52950289908` 重建（PARTIAL，1,063 完整 / 1,000 映射 / 12 Source / 剩余 8,937）：source ZIP `47718146...699e25`、data ZIP `d953bb6d...0ab269`、SQLite `183fb946...186ee`、`DATA_MANIFEST.json` `4da2fa9a...af281f`、`RELEASE_INFO.json` `f5b03a6f...12dc1`；`SHA256SUMS.txt` 全部 OK。
- 本地全量：**371 tests OK**。
