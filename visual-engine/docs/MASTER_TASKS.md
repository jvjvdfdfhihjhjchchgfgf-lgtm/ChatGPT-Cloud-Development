# V1.0 总任务清单

状态说明：`DONE` 仅代表本行验收证据已存在；`IN PROGRESS` 为当前批次；`OPEN` 尚未完成；`BLOCKED` 依赖外部授权/工具。此清单不代表总体 V1.0 已完成。优先级按安全和依赖排序，允许在实现中拆分，但不得降低验收标准。

## 阶段 0 — 接管与基线

| ID | 优先级 | 目标 / 前置 | 验收标准与测试 | 状态 | 证据 |
|---|---|---|---|---|---|
| AUD-001 | P0 | 核验仓库、main、代码、Actions、现有测试 | 记录仓库地址、SHA、分支、CI 真实状态，不覆盖其他项目 | DONE | `docs/BASELINE_AUDIT.md`；run 52804790999 success |
| AUD-002 | P0 | 建立可复跑资产盘点 | 脚本分别统计原始记录、规范化重名、来源、审核状态、分类和字段缺失；坏输入失败；兼容已有 API | DONE | `research_audit.py`、`tests/test_research_audit.py`；215 tests pass |
| AUD-003 | P0 | 形成真实差距与依赖任务表 | 每项有唯一编号、验收、测试、状态和证据 | DONE | 本文件与 `docs/BASELINE_AUDIT.md` |

## 阶段 1 — 统一协议与安全边界

| ID | 优先级 | 目标 / 前置 | 验收标准与测试 | 状态 | 证据 |
|---|---|---|---|---|---|
| CORE-001 | P0 | 统一 Asset/Source/Dimension/Concept/DirectorPlan/Evaluation/Task schema | JSON Schema 或等价 Python 校验器；错误含字段路径；版本字段、兼容策略与迁移测试 | DONE | `domain_schema.py` 提供 strict schema v1 和 8 个模型类型（EvaluationCriterion/EvaluationResult 为评估子模型）；`test_domain_schema.py` 验证字段/类型/版本与旧 seed 不隐式升级。与旧模块全面接线及实际迁移由 CORE-003 跟踪 |
| CORE-002 | P0 | 导入和数据库完整性 | 事务、外键、唯一 ID、非破坏更新、备份/恢复和失败回滚集成测试 | DONE | `database_v2.py`：schema 迁移历史（`schema_history`）、`--integrity` 完整性/外键检查、`--restore` 备份恢复（损坏备份拒绝）、`_connect` busy_timeout；`tests/test_security.py`、`tests/test_database_v2.py` |
| SEC-001 | P0 | 安全威胁与依赖审查 | 增加 SECURITY 文档；对路径穿越、过大输入、URL 请求边界、HTML/XSS、SQL/命令注入设置回归测试 | DONE | SQL 注入参数化、UI HTML 转义、Source URL 协议白名单、任务 payload 上限、损坏库检测回归（`tests/test_security.py`） |
| CORE-003 | P1 | 迁移与向后兼容 | 从现有 63 条旧数据加载和迁移，不丢 ID/来源声明，迁移可重跑 | DONE | `legacy_migration.py` 幂等迁移 63 条 legacy 种子为严格 `Asset` v1（保 ID/来源声明/特征），规则派生、`quality_status=candidate`、未人工审核；`tests/test_legacy_migration.py` 5 tests |

## 阶段 2 — 研究与资产质量

| ID | 优先级 | 目标 / 前置 | 验收标准与测试 | 状态 | 证据 |
|---|---|---|---|---|---|
| RES-001 | P1 | 来源/证据对象和审核状态 | 声明来源、访问状态、引用片段位置、审核者声明与独立核验状态分离；禁止无证据晋升 | IN PROGRESS | `source_registry.py` + `research/sources.json` 建立 formal Source registry。当前 **12 条记录**（11 accessible、1 HTTP 429 failed：SRC-MET），研究 refs 12/12 可解析；完整资产 layer 来源引用 S02/S03/S04/S06/S07/S09 全部可解析。claim-level locators、独立研究者复核和 authenticated review 仍缺 |
| RES-002 | P1 | 离线可用的研究队列与增量导入 | 任务 ID、幂等、失败重试/隔离、检查点与 resume；模拟进程中断测试 | DONE | `research_importer.py` 断点/幂等/隔离导入研究记录到持久队列；`alias_migration.py` 生成 3 组同名概念可评审别名清单（禁自动合并/删除）；`tests/test_research_importer.py` 5 tests |
| RES-003 | P1 | 资产质量门 | 必需字段、状态、来源证据与重复报告；正式库只收人工/规则门槛允许记录 | IN PROGRESS | `asset_quality.py` 做 strict schema/Source refs/声明状态一致性，不自动 promotion；legacy 63 条仍 0 条过 formal schema；完整资产层 1,000 条通过 strict `Asset` v1（`complete_assets.py audit`，`evidence_level=derived`/`quality_status=researched`，非独立事实核验） |
| RES-004 | P2 | 真实来源研究批次 | 每条有可追溯来源和短证据说明；访问失败明确标记；独立去重；不将创意推演标成事实 | IN PROGRESS | `RESEARCH_BATCH_001.md`：5 accessible + 1 HTTP 429 failed，10 records/12 refs。另有 CKU 公开子集 7,232 条知识资产；尚未第二研究者审核 |
| CKU-001 | P1 | 接入 CKU 知识层 | S01 不得进公开仓库；公开子集可独立重建；知识/视觉资产分账；来源与许可可追溯 | IN PROGRESS | 公开 7,232 条/1,090 关系/12 领域；私有 36,779 条/32 视觉映射留在工作区；cku_import tests 和 CLI 已通过本地验证，Actions 待本批次 |
| CKU-002 | P1 | 公开视觉候选试点 | 只使用公开来源；视觉特征标记 design_derivation；候选不自动计入正式资产 | DONE | 首批 100 条（12 curated + 88 auto）由 batch `BATCH-d451ef2162f7791a` 晋升；第二批 200 条（CVA-101–CVA-300）由 batch `BATCH-ae1a145e0812bd2b` 晋升；共 300 条正式视觉资产；`visual_assets.jsonl` |
| CKU-003 | P1 | 视觉候选审核/晋升门 | 预审不等于批准；human accept/batch 才 promotable；记录 reviewer/reason；不自动晋升 | DONE | `cku_visual_review.py` + `cku_visual_promote.py` + `cku_visual_batch.py`；5 个人工批次共 1,000 条映射晋升：三批 human full_review（`BATCH-d451ef2162f7791a` 100、`BATCH-ae1a145e0812bd2b` 200、`BATCH-134af71b2e420565` 100，sample_rate=1.0）+ 两批抽样风险接受（`BATCH-b782f1884794144f` 400 条/41 抽样/0.1025、`BATCH-5089a71f248e3190` 200 条/59 抽样/0.295），reviewer=user，reviewer_kind=human；manifest 哈希在完整资产构建时逐批重验；本地 339 tests |
| CKU-004 | P1 | 正式视觉资产接入主系统与审计 | 统一 SQLite/CLI/UI 可检索正式资产；输出领域/质量审计报告 | IN PROGRESS | 映射层 1,000 条经 `formal_visual_assets.py`、`visual_cli.py visual-assets`、`database_v2.py formal_visual_assets`、`studio.py` 映射区展示；完整资产层 1,000 条经 `complete_assets.py`、`asset_catalog.py`、`database_v2.py complete_assets`、`visual_cli.py --layer complete_asset`、`studio.py 完整视觉资产 v1` 接入；20/20 视觉域，仍以 1,000/10,000 PARTIAL 计 |
| CKU-005 | P1 | 第二批公开视觉候选扩量（100 → 300 正式） | 从公开 CKU 生成 200 条新候选，人工 full_review 后晋升，不自动晋升 | DONE | `cku_visual_expand.py` + `visual_candidates_expansion.jsonl`（200 条，CVA-101–CVA-300）；batch `BATCH-ae1a145e0812bd2b`，full_review=true，sample_rate=1.0，200 条晋升；正式视觉资产 300 条 |
| CKU-006 | P1 | 缺失视觉方向外部公开来源接入 | 为 9 个缺失方向接入公开、许可兼容元数据；人工 full_review 后晋升 | DONE | `external_public_sources.py` + `external_visual_factory.py`；NASA S06 / Cleveland S07 / OpenAlex S09；`data/public-external/assets.jsonl` 100 条；`visual_candidates_external.jsonl` 100 条（CVE-001–CVE-100）；batch `BATCH-134af71b2e420565`，full_review=true，sample_rate=1.0，100 条晋升；正式视觉资产 400 条；20 方向近似覆盖 |
| AST-001 | P1 | 重复候选与稳定引用 | 对三组历史同名概念输出可解释候选；定义人工合并/别名/redirect 迁移，不自动删除 | OPEN | baseline 三组同名，ID 不同 |
| AST-002 | P2 | V1.0 资产规模建设 | 逐批有来源、字段完整、独立价值、去重与质量复核；达到 10,000 合格资产才可通过数据门 | BLOCKED（数据门未达标） | 完整视觉资产 **1,000**（严格 `Asset` v1，`complete_asset` 层，唯一计入 10,000 的层），尚差 **9,000**；1,000 里程碑已达成。另有映射层 1,000、legacy 63、research_atom 12、CKU 公开知识 7,232、待审候选 0（均不计目标）；`research_queue` 仅列 18 个空分类研究目标，不计资产。仍有仿生学、地质矿物、植物形态、珠宝金工、世界神话、电影摄影 6 个领域低于每域 50 条；缺口不能用排列组合补齐 |

## 阶段 2.5 — 完整资产层与六引擎闭环（2026-12-31）

| ID | 优先级 | 目标 / 前置 | 验收标准与测试 | 状态 | 证据 |
|---|---|---|---|---|---|
| CMP-001 | P0 | 映射基线冻结与完整 Asset v1 升级 | 冻结映射输入 SHA-256；升级字段可追溯；不修改原映射；schema 全部有效；升级字段不冒充人工审核 | DONE（基线 v2） | `complete_assets.py baseline/build/verify-baseline/audit`；`data/complete-assets/mapping_baseline.json`（`MAPBASE-47b94910be6a7389` v2，取代 `MAPBASE-569245aa52b19285`，冻结 1,000 映射/6 候选文件/500 外部资产/5 批次/12 Source）、`visual_assets_v1.jsonl`（1,000）、`manifest.json`；`test_complete_assets.py` 9 tests |
| CMP-002 | P0 | 六引擎闭环结构试验 | Research→Asset→Dimension→Concept→Director→Evaluation 在完整层跑通；严格 typed 记录；unknown 保持；机制不编造；状态 PARTIAL | DONE（结构试验） | `six_engine_trial.py` + `data/complete-assets/six_engine_trial.json`；在 1,000 条完整资产上 13 项结构检查通过，3 个严格 Concept/DirectorPlan/EvaluationResult，29/36 unknown，机制 0；`test_six_engine_trial.py` 3 tests；不是人工/事实/审美验收 |
| CMP-003 | P1 | 统一目录与按层入口 | 四层目录只读适配；CLI/UI/SQLite/打包按层报告；complete 层可检索/验证 | DONE | `asset_catalog.py` 四层适配；`visual_cli.py --layer`/`validate --require-formal`；`database_v2.py complete_assets` + FTS；`studio.py` 完整资产区块；`release_package.py` 分层计数；`typed_delivery.py --layer complete_asset` |
| EXP-001 | P1 | 1,000 扩量候选准备（不晋升） | 600 条候选结构/来源校验；与 400 条已接受无重叠；生成审核请求；不得声称人工接受 | DONE（候选准备阶段） | `candidate_pipeline.py` + `data/expansion/pipeline_report.json`；外部 wave2 400（`CVE-101`–`CVE-500`）+ 公开 CKU wave3 200（`CVA-301`–`CVA-500`）；后续已由真实人工批次接受并晋升（见 EXP-002）；`test_candidate_pipeline.py` 5 tests |
| EXP-002 | P1 | 600 条待审候选人工审核与晋升 | 真实人工按抽样 + 高风险清单确认，记录 reviewer/reason/sample_rate/manifest_hash；通过后以版本化基线刷新扩量 | DONE | 用户于 2026-12-31 明确确认整批接受 external_wave2 与 cku_wave3，并接受 CKU wave3 规则近似域与 19 条占位事实风险；批次 `BATCH-b782f1884794144f`（400 条/41 抽样/0.1025）与 `BATCH-5089a71f248e3190`（200 条/59 抽样/0.295）已记录并晋升 600 条；基线 v2 `MAPBASE-47b94910be6a7389`；完整资产 1,000；晋升后仍有 6 个领域 <50（仿生学 9、地质矿物 27、植物形态 14、珠宝金工 9、世界神话 9、电影摄影 10） |
| EXP-003 | P1 | 待审候选人工抽样清单 | 确定性 10% 抽样 + 高风险全量；清单不写入逐条人工决定，批次级决定保留在批次记录；给出整批 mapping_ids 与实际 sampled_ids/manifest_hash | DONE（已解析为人工批次） | `candidate_review_packet.py` + `data/expansion/review_packets/`；外部 wave2 40 抽样 + 1 高风险 = 41，CKU wave3 20 抽样 + 42 高风险 = 59（含 19 条 placeholder fact）；清单 `status=accepted_and_promoted`、`human_accepted=400/200`（总 600）、`promoted=true`，逐项目决定字段保持 null；`test_candidate_review_packet.py` 5 tests；本地 339 tests OK |

## 阶段 3 — 数据库、检索与维度

| ID | 优先级 | 目标 / 前置 | 验收标准与测试 | 状态 | 证据 |
|---|---|---|---|---|---|
| DB-001 | P1 | SQLite 多表/索引/迁移 | 资产、来源、领域、维度、关系、概念、评估、任务和 schema version；外键和事务测试 | IN PROGRESS | `database_v2.py` 多表/索引/来源/维度/关系/内容空表已建，旧资产明确 is_formal=0；正式概念/评估写入与完整迁移未做；Actions run 52823875756 通过 |
| DB-002 | P2 | 可说明的中文检索 | 精确、别名、字段/标签/领域组合筛选；明确 lexical/FTS 算法，缺 FTS 能力时降级 | IN PROGRESS | SQLite v2 FTS5 trigram + 短查询 substring fallback，返回 matched_by；仍非语义检索，组合标签筛选未完整接入；run 52823875756 通过 |
| DB-003 | P2 | 规模基准 | 生成明确标注的合成 benchmark fixtures，不算研究资产；记录 10k/100k 查询和导入时延 | DONE（合成） | `performance_benchmark.py` 合成 10k/100k 导入与查询时延（明确标注 synthetic，不算研究资产、不声称真实场景时延） |
| DIM-001 | P1 | 维度对象和扩展/冲突规则 | schema 包含定义、值、权重、兼容/冲突；支持种子、确定性、冲突原因；物理例外需显式标注 | IN PROGRESS | 36 维 typed registry + cues 已由 Actions run 52817604350 验证；权重未校准，兼容/冲突字段是说明性文本，不是完整执行规则 |
| DIM-002 | P2 | 用户 brief 结构化拆解 | 规则能力与未知/缺失项分开，未知不得臆造；同输入+种子可复现 | IN PROGRESS | `dimension_engine.decompose_brief()` 对 36 维输出 literal cue 与 unknown、无 inferred value；run 52817604350 通过，仍是词汇规则而非语义解析 |

## 阶段 4 — 概念、导演、评估闭环

| ID | 优先级 | 目标 / 前置 | 验收标准与测试 | 状态 | 证据 |
|---|---|---|---|---|---|
| CON-001 | P1 | 有解释的跨域概念机制 | 记录资产 ID、推理机制、支持/推演边界、变化维度和风险；差异不止改名/颜色 | IN PROGRESS | `typed_delivery.py` 输出严格 Concept、资产/研究 provenance、36 维 unknown 和限制；仍为关键词角色轮换，变体差异与创造力机制未验收 |
| CON-002 | P2 | 五个实质差异变体 | 至少在视觉机制/构图/材质/空间/叙事中多项不同；变体去重测试 | DONE（结构） | `concept_search.generate` 每个变体带 `variation_axis`（composition/material/space/narrative 轮换）与 `mechanism`（解释、支持边界、风险）；差异轴结构化，原创性/版权清洁仍未证明 |
| DIR-001 | P1 | 结构化导演方案与提示词 | camera/light/material/composition/aspect/negative constraints 结构字段；完整、短版、高阶版和变量表 | DONE | typed 输出 `director_plan` / `director_plan_short` / `director_plan_high` 三档 + `variable_table`；未指定字段仍明确标注；`tests/test_typed_delivery.py` |
| DIR-002 | P2 | 通用语言模型适配器 | 不硬编码未经确认的模型参数；适配与核心导演逻辑分离 | IN PROGRESS | 当前只输出 generic_natural_language 标记；没有外部模型调用，也没有编造厂商参数 |
| EVA-001 | P1 | 可解释的文本/结构质量评分 | 明确规则、分数、证据、置信度和建议；禁止随机评分 | DONE（20 项结构） | typed adapter 输出 20 项 deterministic criteria（规则/分数/证据/建议/置信度），明确拒绝图像评估；不是审美/事实/图像评估 |
| EVA-002 | P2 | 视觉评估边界 | 无真实图像和视觉模型时必须拒绝声称评图；文本/图像评估分离 | DONE | typed 结果含 `image_evaluation_refused=true` 与拒绝理由；target_type 仍为 prompt_text_and_structure |

## 阶段 5 — 产品化与可靠交付

| ID | 优先级 | 目标 / 前置 | 验收标准与测试 | 状态 | 证据 |
|---|---|---|---|---|---|
| CLI-001 | P2 | 统一 CLI | init/status/search/show/import/export/validate/report/doctor 等有真实功能、帮助、退出码、JSON 和中文测试 | IN PROGRESS | `visual_cli.py` 的 init/status/search/show/validate/doctor/dimensions/concept/director/task 已验证；新增 `export`（分层 JSONL+manifest）与 `import`（仅校验暂存、不晋升）；批量概念导出仍待完成 |
| UI-001 | P2 | 本地真实操作 UI | 搜索、详情、来源、维度、概念、导演、评估、任务、导入导出实际调用引擎；手机/桌面测试 | IN PROGRESS | `studio.py` 状态/全域搜索/详情/brief/组合已由 run 52822572147 验证；无导入导出、导演编辑或浏览器 E2E |
| TASK-001 | P2 | 可恢复批量任务 | persisted state、检查点、幂等、取消和进程重启恢复；并发冲突回归测试 | IN PROGRESS | `task_store.py` SQLite checkpoint/results/cancel/idempotent 由 run 52822572147 验证；只注册只读 audit handler，多进程并发/OS kill 未测 |
| DOC-001 | P3 | 文档与示例 | 文档每条命令在干净环境运行；端到端示例由系统实际产出 | IN PROGRESS | 新增安装/用户/架构/开发者/限制/安全/发布说明，预发布命令已验证；30 个真实案例/完整手册未完成 |
| CI-001 | P2 | CI/数据质量/构建工作流 | 测试、编译、数据门、安全静态检查、构建/校验和；只报真实结果 | OPEN | 现有单 workflow CI 基础有效 |
| CI-002 | P2 | 清洁源代码包 | 下载 artifact 并检查 ZIP 不含 build/cache/venv/secret；解压干净目录做安装与 smoke test | DONE | Run 52809779043 artifact 18264238859；ZIP clean/single-root，下载后 clean extraction 通过 215 tests + SQLite build/audit/search/concept/creative delivery/UI CLI smoke。完整发行验收仍由 REL-001 跟踪 |
| REL-001 | P3 | 可重建发行包 | 干净目录安装、初始化、导入、检索、概念、导出、UI、测试；SHA-256 真实记录 | IN PROGRESS | `release_package.py` 生成预发布源码/数据 ZIP、SQLite、manifest、SHA-256；明确 PARTIAL，干净目录验收待最终构建 |
| REL-002 | P3 | 最终独立审查包/验收 | AUDIT_PACKAGE、ACCEPTANCE、KNOWN_LIMITATIONS、状态交接与真实证据 | OPEN | 总体 V1.0 尚未验收 |

## 当前批次完成证据

- 基线代码：`7fb98e93f7715600f59330bd1ef2ba89a3cce1de`。
- 本批次审计器与回归测试：`python3 -m unittest discover -s tests -q`，215 tests passed。
- 审计器提交 `ca19d69979f28626a706a6aa4b2b33811794b66a`；Actions run [52809096757](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52809096757) success，full suite 215 tests；artifact ID `18265675411`（到期时间见 TEST_REPORT）。
- 清洁打包提交 `d405485ee85ddb66bef3a79e4cd36bb12d838663`；run `52809779043` success，下载 artifact clean-extract smoke 通过。
- schema commit `a095a536d7fe07b9c001f2989cf52e2da08dae4d`；Actions run `52810619371` success，227 tests；artifact ID `18263554904`，ZIP SHA-256 见 TEST_REPORT，下载后 clean-extract 业务 smoke 通过。
- migration-preflight commit `f2205a314eeac20106ccba7aa6b1756aea682fa8`；Actions run `52812959922` success，232 tests；artifact `18265598159` 下载后 clean-extract，预检 JSON 和 SQLite 63 行对账通过；无数据迁移。
- Source registry/质量门 commit `b6328640c3b9547f0249507b40ea8b5f1b122334`；Actions run `52814114214` 通过 250 tests。
- 真实研究 batch 001 commit `982b475e6ef0477272a54e5b1c50761827fc053f`；Actions run `52815971646` 通过 254 tests；artifact `18266913854` clean-extract，6 Source records/12 research refs/0 dangling IDs checked。正式 Asset 仍 0 valid / 0 promotion。
- Dimension commit `9ec75d65c1ef3af8286a8b70277c70cb2b92d10e`；Actions run `52817604350` 通过 258 tests；artifact `18267499288` clean-extract，36-dimension registry/brief demo pass。
- Typed delivery/36-ID role mapping commit `8ba79440c29800786b431d618dc2685e70862df3`；Actions run `52820836794` 通过 264 tests；artifact `18270950064` clean-extract，3 distinct concept/36 dimensions/unknown preserved。
- Unified CLI/local UI/task commit `2f614969a79e58c335347f90788d1e9818b5be9c`；Actions run `52822572147` 通过 278 tests；artifact `18271002157` clean-extract，CLI/task/UI smoke 通过。
- SQLite v2/research queue commit `00600f73811499dfc59b049de38982161ab2fb61`；Actions run `52823875756` 通过 286 tests；artifact `18271865064` clean-extract，多表/短中文 fallback/backup/18 个空分类 queue 验证通过。
- Release package 最终验证：build commit `557bcfff2feb5fc87533d7104f547ebfe2fb28b6`/run `52825959007` 通过 288 tests/artifact `18271384993`；三个 ZIP 均不含 dist/build/cache，数据包 49 个文件；本地 dist 与 SHA256SUMS 一致。最终交付提交 `921331dda9c0b49116ea7e7abd20fb578b39ed14`/run `52827737478` 也通过 288 tests（artifact `18271343651`）。
- CKU 接入与人工审核：公开 7,232 条/1,090 关系/12 领域，私有 36,779 条/32 视觉映射；首批 100 条由 batch `BATCH-d451ef2162f7791a` 晋升，第二批 200 条由 batch `BATCH-ae1a145e0812bd2b` 晋升，外部 100 条由 batch `BATCH-134af71b2e420565` 晋升；正式视觉资产共 400 条（`quality_status=researched`、`review_status=human_accepted`）。本地 316 tests；距离 10,000 仍差 9,600。
- 正式视觉资产已接入统一 SQLite/CLI/UI，并生成 `data/cku-public/formal_visual_audit.json`：400 条正式资产，20 个视觉方向均已近似覆盖；下一步按 20 领域配额补到 1,000 条。
- 第二批扩量：`visual_candidates_expansion.jsonl` 200 条新候选（CVA-101–CVA-300）已全部人工 full_review 并晋升。
- 外部公开来源：`external_public_sources.py` 抓取 100 条公开元数据（NASA S06 / Cleveland S07 / OpenAlex S09），`external_visual_factory.py` 生成 100 条外部候选（CVE-001–CVE-100）；batch `BATCH-134af71b2e420565` 已晋升；`visual_expansion_plan.json` 显示正式 400 条、待审核 0 条、流水线 400 条，20 个视觉方向均已近似覆盖；详见 `docs/PUBLIC_EXTERNAL_SOURCES.md`。

## 当前批次完成证据（2026-12-31，1,000 条阶段）

- 完整视觉资产 **1,063 / 10,000（PARTIAL，尚差 8,937；1,000 里程碑已达成 = 1,000 映射升级 + 63 legacy 迁移）**；`complete_asset=1,063`、`visual_mapping=1,000`、`legacy_seed=63`、`research_atom=12`、CKU 公开知识 7,232、待审候选 0 分账。
- 真实人工批次：`BATCH-d451ef2162f7791a` 100、`BATCH-ae1a145e0812bd2b` 200、`BATCH-134af71b2e420565` 100（full_review）；`BATCH-b782f1884794144f` external_wave2 400（抽样并集 41，采样率 0.1025，manifest `470bb124...b6df6b`）；`BATCH-5089a71f248e3190` cku_wave3 200（抽样并集 59，采样率 0.295，manifest `ef85845a...e8d2ca`）；全部 reviewer=user、reviewer_kind=human，无拒绝项。用户明确接受 CKU wave3 规则近似域与 19 条 S04 占位 source_fact 风险。
- `complete_assets.py verify-baseline`：`MAPBASE-47b94910be6a7389`（version 2，取代 `MAPBASE-569245aa52b19285`）冻结 1,000 映射/1,000 候选/6 个候选文件/500 外部资产（2 文件）/12 Source/5 批次，0 漂移。
- `complete_assets.py audit`：schema 1,063/1,063，20/20 视觉域，0 unresolved source refs，0 unknown dimension tags，机制 0，映射层人工接受 1,000 + legacy 迁移 63，升级字段人工审核 0；来源 S02 392、S03 67、S04 42、S06 60、S07 70、S09 370；规则域 9 exact_title、71 keyword、420 source_default；6 个领域 <50。
- `six_engine_trial.py`：在 1,000 条完整资产上 13 项结构检查全部通过，3 个严格 typed 记录；29/36 维 unknown；状态 PARTIAL。
- `candidate_pipeline.py`：1,000 条原始候选全部晋升、0 条待审；两个审核请求解析为 `accepted_and_promoted`；`all_checks_passed=true`；原始 wave2/wave3 文件保留历史 `pending_review` / `not_formal_asset=true` 标记。
- `candidate_review_packet.py`：清单 `status=accepted_and_promoted`、`human_accepted=600`、`promoted=true`；抽样/高风险并集仍为外部 41、CKU 59。
- `research/sources.json` 12 条（11 accessible、1 access_failed），研究引用 12/12 可解析。
- 本地：`python3 -m unittest discover -s tests` → **339 tests OK**；`visual_review_report.json`、`formal_visual_audit.json`、`visual_expansion_plan.json`、`six_engine_trial.json` 已按 1,000 条状态重新生成；`release_package.py` 本地演练验证 PARTIAL/1,000/1,000/12/9,000。
- 远端 GitHub Actions：commit `eddb602523744f4324ef01796f4f076baff8b98f` / run `52938458083` success（339 tests + 全部 smoke + package），artifact `18317938103` 下载校验与仓库外 clean-extract（339 tests OK，verify-baseline/audit/pipeline/packets/db/CLI validate 通过）。`dist/` 已按该 commit/run 重建为 PARTIAL（1,000 完整 / 1,000 映射 / 12 Source / 剩余 9,000），哈希见 `docs/RELEASE_NOTES.md` 与 `docs/TEST_REPORT.md`。
- 下一步：为仿生学、地质矿物、植物形态、珠宝金工、世界神话、电影摄影 6 个缺口领域补充许可兼容公开来源，按真实人工批次审核晋升；升级字段人工审核仍为 0，研究机制仍为 0；10,000 目标保持 BLOCKED/PARTIAL。

## M1–M4 完成证据（2026-12-31，工作树）

- **M1 地基**：SQLite v2 schema 迁移历史 + 完整性/外键检查 + 备份恢复（损坏库拒绝恢复）；任务队列多进程并发、OS 强杀断点恢复、损坏库检测；安全回归（SQL 注入参数化、UI HTML 转义、Source URL 协议白名单、payload 上限）。
- **M2 迁移与队列**：`legacy_migration.py` 幂等迁移 63 条 legacy 种子（保 ID/特征/来源声明，规则派生、`quality_status=candidate`、未人工审核），完整资产 1,000 → 1,063；`research_importer.py` 断点/幂等研究记录导入；`alias_migration.py` 3 组同名概念可评审别名清单（禁自动合并/删除）。
- **M3 引擎深化**：维度兼容/冲突规则可执行（`research/dimension-rules.json` + `dimension_engine.check_conflicts`），权重校准方法文档化；概念变体带机制说明与差异轴；导演方案完整/短版/高阶三档 + 变量表；评估 20 项确定性结构检查并明确拒绝图像评估。
- **M4 产品化**：CLI `export`/`import`（只读导出 + 仅暂存导入）；合成 10k/100k 性能基准（`performance_benchmark.py`，明确 synthetic）；文档/工作流按 1,063/8,937 与新模块刷新。
- 本地全量：`python3 -m unittest discover -s tests` → **371 tests OK**。
- 状态保持 PARTIAL：10,000 数据门未达成（尚差 8,937）；6 个领域仍低于每域 50；升级字段人工审核 0；机制 0；无语义理解/真实图像生成/浏览器 E2E。
