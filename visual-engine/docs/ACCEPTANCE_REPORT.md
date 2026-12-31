# 当前验收状态（非最终 V1.0 验收）

**总体：PARTIAL。不得发布或标记 RELEASE COMPLETE。** 日期：2026-12-31。

## 当前门禁快照

| 门禁 | 实际值 | 结论 |
|---|---:|---|
| 完整视觉资产（`complete_asset` 层，严格 `Asset` v1） | 400 | 未达 1,000（差 600）与 10,000（差 9,600） |
| 完整资产 schema 有效 | 400 / 400 | 通过结构校验；不等于事实/审美/人工复核 |
| 视觉域覆盖 | 20 / 20 | 已覆盖；CKU 300 条为确定性检索规则近似分配 |
| 映射层人工接受 | 400 | 三个 human full_review 批次；仅映射字段范围 |
| 升级字段人工审核 | 0 | 明确 `not_human_reviewed` |
| 待人工审核候选 | 600 | 不计入 10,000；`pending_review`，无人工接受 |
| 候选流水线合计 | 1,000 | 400 完整 + 600 待审；**只有 400 计入目标** |
| Source registry | 12 条 / 0 悬空引用 | 已通过引用审计；非独立事实核查 |
| CKU 公开知识资产 | 7,232 | 知识层，不计入视觉资产；0 条 S01 |
| 六引擎结构试验 | 全部检查通过 | 仅结构/可追溯性；不是人工或质量验收 |

## 本阶段已完成证据

- **Phase 0 基线冻结**：`complete_assets.py baseline` 生成 `data/complete-assets/mapping_baseline.json`（ID `MAPBASE-569245aa52b19285`），冻结 400 条映射、400 条候选、3 个批次、外部资产、公开知识层、12 条 Source、taxonomy 与 36 维输入的 SHA-256；修改任一输入会被 `verify-baseline` 检出。
- **Phase 1 完整资产升级**：`domain_schema.Asset` 增加可选 `research`/`review` 子对象并通过严格校验；`complete_assets.py build` 将 400 条人工接受映射升级为 400 条严格 `Asset` v1 记录，写入 `data/complete-assets/visual_assets_v1.jsonl` 与 manifest。全部 `evidence_level=derived`、`quality_status=researched`；`review` 仅声明映射层人工接受，升级字段标注未人工审核；`mechanism` 全部留空并记录状态；20 个视觉域全部覆盖。
- **统一目录与入口**：`asset_catalog.py` 统一读取 `complete_asset`/`legacy_seed`/`research_atom`/`visual_mapping` 四层并保留各自证据语义；`asset_engine.py`、`director.py`、`concept_search.py`、`creative_delivery.py`、`typed_delivery.py` 支持完整资产层；`visual_cli.py` 支持 `search/show --layer`、`validate --require-formal` 校验完整层；`database_v2.py` 新增 `complete_assets` 表与 FTS 检索；`studio.py` 新增完整资产检索/详情并将映射层改标为人工接受映射层；`release_package.py` 与 `research_audit.py` 按层报告真实计数。
- **Phase 2 六引擎试验**：`six_engine_trial.py` 在 400 条完整资产上跑通 Research → Asset → Dimension → Concept → Director → Evaluation，生成 `data/complete-assets/six_engine_trial.json`；13 项结构检查全部为 true；3 个跨域概念通过严格 `Concept`/`DirectorPlan`/`EvaluationResult` 校验，研究链接完整；36 维拆解保持 29 个显式 unknown；机制未编造；状态保持 PARTIAL。
- **扩量准备**：`candidate_pipeline.py` 盘点 600 条待审自动候选（`external_wave2` 400 条 `CVE-101`–`CVE-500`；`cku_wave3` 200 条 `CVA-301`–`CVA-500`，均来自公开 CKU 子集），全部 `pending_review` / `not_formal_asset=true`，与已接受 400 条无重叠；生成 `REVIEW-external_wave2` 与 `REVIEW-cku_wave3` 待审请求（manifest hash + 10% 抽样/高风险全量策略），`status=pending_human_review`、`human_accepted=0`、`promoted=false`。新增 `candidate_review_packet.py` 与 `data/expansion/review_packets/`，生成待人工确认的抽样清单：外部 wave2 41 条（40 抽样 + 1 高风险），公开 CKU wave3 42 条（20 抽样 + 24 高风险）；仍无人工接受。本地测试 339/339 通过；commit `8f7c56d...` 的 Actions run `52930191591` 334 tests success（上一代码版本），下载 artifact `18314348484` 校验与 clean-extract 通过。

## 未满足的关键门禁

- **数据量**：完整视觉资产 400 / 10,000；1,000 里程碑尚差 600。待审候选不是完整资产，不得计入。
- **人工审核**：600 条待审候选尚无人工抽样/全量审核决定；已生成待确认抽样清单（`data/expansion/review_packets/`，外部 41 条 + CKU 42 条），但所有决定字段为空。任何晋升必须基于真实人工批次与 manifest 校验，禁止把 AI 预审或自动候选声称为人工接受。完整资产的升级字段也尚未人工复核。
- **领域均衡**：即使假设 600 条待审候选全部通过，仍有仿生学、地质矿物、植物形态、珠宝金工、世界神话、电影摄影 6 个视觉域低于每域 50 条；需要新的许可兼容公开来源。
- **研究深度**：`mechanism` 全部为空（公开元数据未记录）；22 条仅有标识无定义；需要更完整的公开来源，不得用设计规则编造机制。
- **引擎能力**：36 维仍为词汇匹配，无完整语义解析/可执行冲突规则；概念以关键词与角色模板为主；评估仅五项结构规则；无真实图像生成/审美评估；无完整图像/视频导演高阶模板。
- **工程与交付**：TaskStore 仅只读 audit handler，多进程并发与 OS 强杀恢复未验证；无大规模性能基准；本地 UI 无浏览器 E2E；发布包必须保持 PARTIAL。

## 历史里程碑（摘要）

- 早期完成：20 领域/60 分类 taxonomy、63 条 legacy 种子（非正式资产）、36 维注册表、严格 schema v1、只读迁移预检、Source/质量门、typed 适配器、统一 CLI/本地 UI/SQLite 任务、SQLite v2、预发布包、CKU 公开/私有分流（7,232 条公开知识资产）、400 条映射的自动候选工厂/预审/人工批量晋升事务。
- 历史 Actions 与 artifact 记录见 `docs/TEST_REPORT.md`；历史包为旧构建，不代表当前完整资产层，须以重新构建并标注 PARTIAL 的包为准。

下一步：先完成 600 条待审候选的真实人工审核与必要补源，再谈 1,000 完整资产；10,000 目标在满足真实人工审核与来源要求前保持 BLOCKED/PARTIAL。
