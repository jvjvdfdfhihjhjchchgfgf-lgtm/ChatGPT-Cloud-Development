# 六引擎闭环与完整资产层 v1

状态：**PARTIAL（2026-12-31）**。目标 10,000 条完整视觉资产，当前 **400 条**，尚差 **9,600 条**。不得发布或标记 RELEASE COMPLETE。

## 1. 分层计数（互不混算）

| 层 | 数量 | 是否计入 10,000 完整视觉资产 | 说明 |
|---|---:|---|---|
| `complete_asset` | 400 | 是 | 由 400 条人工接受视觉映射升级而来的严格 `Asset` v1 记录，全部通过 schema 校验 |
| `visual_mapping` | 400 | 否 | `data/cku-public/visual_assets.jsonl`，人工接受范围仅限映射批次清单字段 |
| `legacy_seed` | 63 | 否 | 旧版种子，仍为 `is_formal=0` |
| `research_atom` | 12 | 否 | 来源研究卡/视觉原子 |
| CKU 公开知识资产 | 7,232 | 否 | 知识层，不是视觉资产 |
| 待审候选（wave2 + wave3） | 600 | 否 | 自动候选，`pending_review`，尚未人工审核 |

- 候选流水线合计：400 完整 + 600 待审 = 1,000 条潜在记录；**计入 10,000 目标的仍只有 400 条**。
- 1,000 完整资产里程碑尚差 600 条；10,000 目标尚差 9,600 条。
- 已记录的人工接受批次只有三个，共 400 条映射：`BATCH-d451ef2162f7791a`（100）、`BATCH-ae1a145e0812bd2b`（200）、`BATCH-134af71b2e420565`（100），reviewer `user`，`reviewer_kind=human`，full review，`sample_rate=1.0`。

## 2. 映射基线冻结

`complete_assets.py baseline` 生成 `data/complete-assets/mapping_baseline.json`，冻结并校验以下输入的 SHA-256：400 条映射、4 个候选文件、批次决策、外部资产、公开知识层、sources、taxonomy、dimensions。当前基线 ID：`MAPBASE-569245aa52b19285`。

- 基线不含 wave2 / wave3 候选文件；新候选不会改变已冻结的 400 条升级输入。
- 任一输入变化会被 `verify-baseline` 检出并拒绝静默重建；显式 `baseline --force` 才会刷新基线。
- 批次 manifest 哈希在构建完整资产层时逐批重算并与 `visual_batch_decisions.jsonl` 比对。

## 3. 完整资产升级规则

`domain_schema.Asset` 仍是唯一核心资产模型；新增可选的 `research` 与 `review` 子对象，不创建平行的 `VisualAtomAsset`。

- `evidence_level="derived"`，`quality_status="researched"`。
- `research.fact`：来自公开知识记录或外部资产的公开定义；378 条为 `source_documented_public_definition`，22 条为 `identifier_only_no_definition_in_selected_public_metadata`（仅标识，无定义文本）。
- `research.mechanism`：全部留空，`mechanism_status="not_documented_in_selected_public_metadata"`，不从设计规则编造机制。
- `research.visual_atoms`、`creative_translation`、`limits`、`visual_feature_origin="design_derivation"` 明确标注视觉特征为设计推演。
- `research.domain_assignment` 记录视觉域分配方法与规则：
  - 外部 100 条：`external_source_domain`，取 `data/public-external/assets.jsonl` 的 `primary_domain`；
  - CKU 300 条：`cku_visual_domain_rule`，按有序精确标题/关键词/来源默认规则分配（9 条 exact_title、63 条 keyword、228 条 source_default）；这是检索辅助，不是专家分类。
  - 结果：20/20 视觉域均有覆盖。
- `review` 仅记录映射层人工接受：`review_scope="visual_mapping"`、`mapping_review_status="human_accepted"`、`reviewer_kind="human"`、批次 ID 与 manifest hash；`reviewed_fields` 不含升级字段；`enrichment_review_status="not_human_reviewed"`。完整资产层未被声称为已完成人工审核。

## 4. 六引擎闭环

| 引擎 | 入口 | 在完整资产层上的行为 |
|---|---|---|
| Research | `research_audit.py`、`Asset.research` | 统计来源引用、事实状态、机制留空与审核范围；400 条来源引用全部可解析 |
| Asset | `complete_assets.py`、`asset_catalog.py`、`database_v2.py` | 400 条 schema 校验、统一只读目录、SQLite `complete_assets` 表与 FTS |
| Dimension | `dimension_engine.py`、`dimension_registry.py` | 36 维词汇拆解与资产特征证据；未命中维度保持显式 unknown，不填推断值 |
| Concept | `concept_search.py`、`creative_delivery.py` | 支持 `layer="complete_asset"`，按关键词与角色从完整资产层检索并保留 provenance |
| Director | `director.py`、`typed_delivery.py` | 从完整资产层生成严格 `DirectorPlan`，保留未指定字段 |
| Evaluation | `typed_delivery.py` | 五项确定性文本/结构检查，输出严格 `EvaluationResult`；不是审美、事实或图像质量评估 |

统一只读目录 `asset_catalog.py` 提供 4 层适配：`complete_asset`、`legacy_seed`、`research_atom`、`visual_mapping`；`visual_cli.py`、`studio.py`、`database_v2.py`、`release_package.py` 均报告分层计数。`complete_asset` 是唯一计入 10,000 目标的层。

## 5. 当前资产试验

`python six_engine_trial.py` 生成 `data/complete-assets/six_engine_trial.json`（固定 created_at 写入版本：`2026-12-31T09:00:00Z` 本地试验；实际 CLI 运行以当前时间为准）。

- 试验主体：`VA-CVA-001`（Biomineralization，仿生学）；brief：`暗场透射光，冷色玻璃质感，微观结构居中，浅景深`；目标：`以生物矿化结构为主体、星云光色为对照的高端科普展览主视觉`；profile `concept`，关键词 `星云`，生成 3 个候选。
- 36 维拆解命中 7 个维度，29 个明确 unknown，所有 `inferred_value` 为 null。
- 3 个候选均通过严格 `Concept` / `DirectorPlan` / `EvaluationResult` 校验，均为跨域组合，研究链接完整，五项结构检查均为 1.0（仅结构规则）。
- 试验检查全部通过：400 完整资产、schema 400/400、20 领域覆盖、来源引用可解析、机制未编造（0 条）、映射层人工接受 400 保留、升级字段人工审核 0、多域概念、研究链接完整、状态保持 PARTIAL。
- **试验通过不代表人工验收通过，也不代表事实、审美、原创性或图像质量评估通过。**

## 6. 扩量准备（pipeline，不是完成资产）

`python candidate_pipeline.py` 生成 `data/expansion/pipeline_report.json`：

- `external_wave2`：400 条外部候选（`CVE-101`–`CVE-500`，资产元数据在 `data/public-external/assets_wave2.jsonl`），覆盖 10 个外部视觉方向各 40 条；
- `cku_wave3`：200 条公开 CKU 候选（`CVA-301`–`CVA-500`，`data/cku-public/visual_candidates_expansion_wave3.jsonl`），全部来自公开子集，按剩余配额侧重工业设计、艺术史、哲学意识、地质矿物等方向；
- 600 条全部为 `auto_candidate` / `pending_review` / `not_formal_asset=true`，与已接受 400 条无重叠，来源链接可在公开元数据中解析；
- 生成两个待人工审核请求（`REVIEW-external_wave2`、`REVIEW-cku_wave3`），记录 manifest hash 与默认审核策略（10% 抽样 + 高风险全量），`status=pending_human_review`、`human_accepted=0`、`promoted=false`。目前没有为这 600 条创建任何人工接受批次。
- `candidate_review_packet.py` 已生成待人工确认的确定性抽样清单（`data/expansion/review_packets/`）：外部 wave2 40 抽样 + 1 高风险 = 41 条；公开 CKU wave3 20 抽样 + 42 高风险 = 59 条（42 高风险含 19 条占位 source_fact）。清单所有决定字段为空，仍为非接受状态。
- 即使把 600 条待审候选全部计入流水线，仍有 6 个视觉域低于每域 50 条：仿生学、地质矿物、植物形态、珠宝金工、世界神话、电影摄影；1,000 完整资产与 10,000 完整资产目标都未达到。下一步必须先完成人工审查并补充公开来源，不能用候选数或模板排列充数。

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

验证：本地 334 tests OK；commit `8f7c56d...` 的 Actions run [52930191591](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52930191591) success，artifact `18314348484` clean-extract 334 tests 通过。

完整数据文件：
- `data/complete-assets/mapping_baseline.json`
- `data/complete-assets/visual_assets_v1.jsonl`
- `data/complete-assets/manifest.json`
- `data/complete-assets/six_engine_trial.json`
- `data/expansion/pipeline_report.json`
