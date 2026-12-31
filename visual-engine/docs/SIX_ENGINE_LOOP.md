# 六引擎闭环与完整资产层 v1

状态：**PARTIAL（2026-12-31）**。目标 10,000 条完整视觉资产，当前 **1,063 条**（1,000 映射升级 + 63 legacy 迁移），尚差 **8,937 条**。1,000 完整资产里程碑已达成；不得发布或标记 RELEASE COMPLETE。

## 1. 分层计数（互不混算）

| 层 | 数量 | 是否计入 10,000 完整视觉资产 | 说明 |
|---|---:|---|---|
| `complete_asset` | 1,063 | 是 | 1,000 条人工接受映射升级 + 63 条 legacy 迁移的严格 `Asset` v1 记录，全部通过 schema 校验 |
| `visual_mapping` | 1,000 | 否 | `data/cku-public/visual_assets.jsonl`，人工接受范围仅限映射批次清单字段 |
| `legacy_seed` | 63 | 否 | 旧版种子，仍为 `is_formal=0` |
| `research_atom` | 12 | 否 | 来源研究卡/视觉原子 |
| CKU 公开知识资产 | 7,232 | 否 | 知识层，不是视觉资产 |
| 待审候选（wave2 + wave3） | 0 | 否 | 原 600 条已由真实人工批次接受并晋升；原始候选文件保留历史 `pending_review` 标记 |

- 候选流水线合计：1,063 完整 + 0 待审 = 1,063 条；**计入 10,000 目标的为 1,063 条**（legacy 迁移计入但为规则派生候选态）。
- 1,000 完整资产里程碑已达成（尚差 0）；10,000 目标尚差 8,937 条。
- 已记录的人工接受批次共 5 个、1,000 条映射：三个 full_review 批次 `BATCH-d451ef2162f7791a`（100）、`BATCH-ae1a145e0812bd2b`（200）、`BATCH-134af71b2e420565`（100）；两个抽样风险接受批次 `BATCH-b782f1884794144f`（external_wave2 400，抽样并集 41，采样率 0.1025）与 `BATCH-5089a71f248e3190`（cku_wave3 200，抽样并集 59，采样率 0.295）。reviewer 均为 `user`，`reviewer_kind=human`。用户明确接受 CKU wave3 的规则近似域与 19 条 S04 占位 source_fact 风险，无拒绝项。

## 2. 映射基线冻结

`complete_assets.py baseline` 生成 `data/complete-assets/mapping_baseline.json`，冻结并校验以下输入的 SHA-256：1,000 条映射、6 个候选文件、5 个批次决策、两个外部资产文件、公开知识层、sources、taxonomy、dimensions。当前基线 ID：`MAPBASE-47b94910be6a7389`（`baseline_version=2`，取代 `MAPBASE-569245aa52b19285`）。

- 基线现在包含 wave2 / wave3 候选文件与两个外部资产文件；任一输入变化会被 `verify-baseline` 检出并拒绝静默重建；显式 `baseline --force` 才会刷新基线。
- 批次 manifest 哈希在构建完整资产层时逐批重算并与 `visual_batch_decisions.jsonl` 比对。

## 3. 完整资产升级规则

`domain_schema.Asset` 仍是唯一核心资产模型；新增可选的 `research` 与 `review` 子对象，不创建平行的 `VisualAtomAsset`。

- `evidence_level="derived"`，`quality_status="researched"`。
- `research.fact`：来自公开知识记录或外部资产的公开定义；959 条为 `source_documented_public_definition`，41 条为 `identifier_only_no_definition_in_selected_public_metadata`（仅标识，无定义文本；其中含 CKU wave3 的 19 条 S04 占位 source_fact）。
- `research.mechanism`：全部留空，`mechanism_status="not_documented_in_selected_public_metadata"`，不从设计规则编造机制。
- `research.visual_atoms`、`creative_translation`、`limits`、`visual_feature_origin="design_derivation"` 明确标注视觉特征为设计推演。
- `research.domain_assignment` 记录视觉域分配方法与规则：
  - 外部 500 条：`external_source_domain`，取 `data/public-external/assets.jsonl` 与 `assets_wave2.jsonl` 的 `primary_domain`；
  - CKU 500 条：`cku_visual_domain_rule`，按有序精确标题/关键词/来源默认规则分配（9 条 exact_title、71 条 keyword、420 条 source_default）；这是检索辅助，不是专家分类；wave3 规则近似域已由人工接受为风险。
  - 结果：20/20 视觉域均有覆盖。
- `review` 仅记录映射层人工接受：`review_scope="visual_mapping"`、`mapping_review_status="human_accepted"`、`reviewer_kind="human"`、批次 ID 与 manifest hash；`reviewed_fields` 不含升级字段；`enrichment_review_status="not_human_reviewed"`。完整资产层未被声称为已完成人工审核。

## 4. 六引擎闭环

| 引擎 | 入口 | 在完整资产层上的行为 |
|---|---|---|
| Research | `research_audit.py`、`Asset.research` | 统计来源引用、事实状态、机制留空与审核范围；1,000 条来源引用全部可解析 |
| Asset | `complete_assets.py`、`asset_catalog.py`、`database_v2.py` | 1,000 条 schema 校验、统一只读目录、SQLite `complete_assets` 表与 FTS |
| Dimension | `dimension_engine.py`、`dimension_registry.py` | 36 维词汇拆解、资产特征证据与显式兼容/冲突规则（`check_conflicts`）；未命中维度保持显式 unknown，不填推断值 |
| Concept | `concept_search.py`、`creative_delivery.py` | 支持 `layer="complete_asset"`，按关键词与角色检索并保留 provenance；每个变体带机制说明、支持边界与差异轴 |
| Director | `director.py`、`typed_delivery.py` | 从完整资产层生成严格 `DirectorPlan`（完整/短版/高阶三档 + 变量表），保留未指定字段 |
| Evaluation | `typed_delivery.py` | 20 项确定性文本/结构检查，输出严格 `EvaluationResult`；明确拒绝图像评估；不是审美、事实或图像质量评估 |

统一只读目录 `asset_catalog.py` 提供 4 层适配：`complete_asset`、`legacy_seed`、`research_atom`、`visual_mapping`；`visual_cli.py`、`studio.py`、`database_v2.py`、`release_package.py` 均报告分层计数。`complete_asset` 是唯一计入 10,000 目标的层。

## 5. 当前资产试验

`python six_engine_trial.py` 生成 `data/complete-assets/six_engine_trial.json`。

- 试验主体：`VA-CVA-001`（Biomineralization，仿生学）；brief：`暗场透射光，冷色玻璃质感，微观结构居中，浅景深`；目标：`以生物矿化结构为主体、星云光色为对照的高端科普展览主视觉`；profile `concept`，关键词 `星云`，生成 3 个候选。
- 36 维拆解命中 7 个维度，29 个明确 unknown，所有 `inferred_value` 为 null。
- 3 个候选均通过严格 `Concept` / `DirectorPlan` / `EvaluationResult` 校验，均为跨域组合，研究链接完整，五项结构检查均为 1.0（仅结构规则）。
- 试验检查全部通过：1,063 完整资产、schema 1,063/1,063、20 领域覆盖、来源引用可解析、机制未编造（0 条）、映射层人工接受 1,000 保留、legacy 迁移 63 条、升级字段人工审核 0、多域概念、研究链接完整、状态保持 PARTIAL（共 13 项结构检查）。评估为 20 项确定性结构检查，明确拒绝图像评估。
- **试验通过不代表人工验收通过，也不代表事实、审美、原创性或图像质量评估通过。**

## 6. 扩量结果（已接受并晋升）

`python candidate_pipeline.py` 生成 `data/expansion/pipeline_report.json`：

- `external_wave2`：400 条外部候选（`CVE-101`–`CVE-500`，资产元数据在 `data/public-external/assets_wave2.jsonl`），覆盖 10 个外部视觉方向各 40 条；由 `BATCH-b782f1884794144f` 接受并晋升，抽样并集 41（40 抽样 + 1 高风险 `CVE-106`），实际采样率 0.1025。
- `cku_wave3`：200 条公开 CKU 候选（`CVA-301`–`CVA-500`，`data/cku-public/visual_candidates_expansion_wave3.jsonl`），全部来自公开子集；由 `BATCH-5089a71f248e3190` 接受并晋升，抽样并集 59（20 抽样 + 42 高风险，含 19 条占位 source_fact），实际采样率 0.295。规则近似域与占位事实风险已由用户明确接受。
- 原始候选文件保持 `auto_candidate` / `pending_review` / `not_formal_asset=true` 历史标记；`candidate_pipeline.py` 校验它们未被人为改写，并通过已验证的人工批次将其解析为 `accepted_and_promoted`，`pending_candidates=0`。
- `candidate_review_packet.py` 生成的清单保留在 `data/expansion/review_packets/`：外部 wave2 40 抽样 + 1 高风险 = 41 条；公开 CKU wave3 20 抽样 + 42 高风险 = 59 条；解析状态为 `accepted_and_promoted`，`human_accepted` 分别 400/200，`promoted=true`。
- 晋升后仍有 6 个视觉域低于每域 50 条：仿生学（9）、地质矿物（27）、植物形态（14）、珠宝金工（9）、世界神话（9）、电影摄影（10）；1,000 完整资产里程碑已达成，10,000 完整资产目标尚差 9,000，下一步需补充新的许可兼容公开来源。

## 7. 命令

```bash
python complete_assets.py verify-baseline
python complete_assets.py audit
python asset_catalog.py stats
python asset_catalog.py search Biomineralization --layer complete_asset
python six_engine_trial.py
python candidate_pipeline.py
python candidate_review_packet.py
python visual_cli.py status
python visual_cli.py validate --require-formal
python database_v2.py --build --output build/visual-v2.sqlite
python database_v2.py --output build/visual-v2.sqlite --complete-search Biomineralization
```

完整数据文件：
- `data/complete-assets/mapping_baseline.json`
- `data/complete-assets/visual_assets_v1.jsonl`
- `data/complete-assets/manifest.json`
- `data/complete-assets/six_engine_trial.json`
- `data/expansion/pipeline_report.json`
- `data/expansion/review_packets/index.json`
