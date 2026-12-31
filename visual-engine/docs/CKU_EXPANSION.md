# CKU 视觉资产扩量计划（100 → 300 → 1,000 → 10,000）

当前状态：**PARTIAL（2026-12-31）**。只有经过真实人工批次审核并晋升的记录才能成为完整视觉资产；自动候选、AI 预审与知识资产都不计入。

## 当前真实数量

- 完整视觉资产（`complete_asset` 层）：**1,000 条**（严格 `Asset` v1，schema 有效 1,000/1,000，20/20 视觉域覆盖）
  - 首批 100 条映射：`BATCH-d451ef2162f7791a`（human full_review，sample_rate=1.0）
  - 第二批 200 条映射：`BATCH-ae1a145e0812bd2b`（`CVA-101`–`CVA-300`，human full_review，sample_rate=1.0）
  - 外部来源 100 条映射：`BATCH-134af71b2e420565`（`CVE-001`–`CVE-100`，human full_review，sample_rate=1.0）
  - 外部 wave2 400 条映射：`BATCH-b782f1884794144f`（`CVE-101`–`CVE-500`，human 抽样风险接受，抽样并集 41 = 40 抽样 + 1 高风险，实际采样率 0.1025）
  - 公开 CKU wave3 200 条映射：`BATCH-5089a71f248e3190`（`CVA-301`–`CVA-500`，human 抽样风险接受，抽样并集 59 = 20 抽样 + 42 高风险，实际采样率 0.295；用户明确接受规则近似域与 19 条占位 source_fact 风险）
  - 五个批次均为映射层人工接受；升级为完整资产后的 research/domain/usage 等字段为规则派生，未单独人工审核。
- 待人工审核自动候选：**0 条**（原 600 条已全部晋升；原始候选文件保留历史 `auto_candidate` / `pending_review` / `not_formal_asset=true` 标记）
  - 外部 wave2：400 条（`CVE-101`–`CVE-500`，`data/public-external/visual_candidates_external_wave2.jsonl`），10 个外部视觉方向各 40 条
  - 公开 CKU wave3：200 条（`CVA-301`–`CVA-500`，`data/cku-public/visual_candidates_expansion_wave3.jsonl`），全部来自公开子集，配额为 28=85、49=55、26=25、10=15、27=14、18=4、43=2
- 候选流水线合计：**1,000 条**（1,000 完整 + 0 待审）；**计入 10,000 目标的为 1,000 条**
- 1,000 完整资产里程碑已达成（尚差 **0 条**）；10,000 完整资产目标尚差 **9,000 条**

## 公开 CKU wave3 候选（已接受并晋升）

| CKU 领域 | 新增候选 | 说明 |
|---|---:|---|
| 28 社会与文化科学 | 85 | 公开 CKU；规则映射到艺术史/世界神话 |
| 49 制造科学与工业技术 | 55 | 公开 CKU；规则映射到工业设计 |
| 26 哲学与逻辑 | 25 | 公开 CKU；规则映射到哲学意识 |
| 10 材料科学与工程 | 15 | 公开 CKU；规则映射到地质矿物 |
| 27 心理学与行为科学 | 14 | 公开 CKU；规则映射到哲学意识 |
| 18 珠宝与首饰艺术 | 4 | 公开 CKU；规则映射到珠宝金工 |
| 43 地理与空间信息科学 | 2 | 公开 CKU；规则映射到地质矿物 |

这 200 条只来自公开 CKU 子集（S02–S05），未使用 S01 或私有全量数据；视觉特征为规则/设计推演，不是独立科学核验。它们已由 `BATCH-5089a71f248e3190` 人工接受并晋升，但视觉域全部为规则近似，且 19 条 S04 材料（`CVA-441`–`CVA-459`）的 `source_fact` 只是占位说明「no definition text is present in this row」；用户在确认时明确接受这两项风险，原始候选文件保持占位文本和历史标记。

## 视觉域覆盖与缺口

完整资产已覆盖 20/20 视觉域，但分布不均。晋升后仍有以下 6 个视觉域低于每域 50 条：

- 仿生学（完整 9 / 待审 0）
- 地质矿物（27 / 0）
- 植物形态（14 / 0）
- 珠宝金工（9 / 0）
- 世界神话（9 / 0）
- 电影摄影（10 / 0）

下一步需为上述缺口补充许可兼容的公开来源；不得用模板排列、同义词改写或未审核候选填充。

## 人工审核与晋升门禁

```text
公开知识/来源
→ 自动视觉候选（pending_review / not_formal_asset=true）
→ 确定性预审（不等于人工批准）
→ 真实人工抽样/全量审核（记录 reviewer、reviewer_kind=human、reason、sample_rate、manifest_hash）
→ human batch 晋升（manifest 重算校验）
→ 完整 Asset v1 升级（保留映射层人工接受范围；升级字段单独标注未人工审核）
→ 完整资产层导出与审计
```

`candidate_pipeline.py` 对 `REVIEW-external_wave2`、`REVIEW-cku_wave3` 的解析结果均为 `accepted_and_promoted`：`human_accepted` 分别 400/200，`promoted=true`，并记录对应批次 ID 与 manifest hash。

### 人工抽样清单（已解析为人工批次）

`candidate_review_packet.py` 基于固定 seed `sample-v1` 的 SHA-256 顺序抽取每波 10% 样本，并把所有高风险项全部加入清单；清单保留抽样/高风险快照，决定字段仍为 null（批次级决定记录在 `visual_batch_decisions.jsonl`）。

| 审核请求 | 候选数 | 10% 抽样 | 高风险（全量） | 需人工查看并集 | manifest_hash | 人工批次 |
|---|---:|---:|---:|---:|---|---|
| `REVIEW-external_wave2` | 400 | 40 | 1（`CVE-106` sparse fact） | **41**（实际采样率 0.1025） | `470bb124...b6df6b` | `BATCH-b782f1884794144f` |
| `REVIEW-cku_wave3` | 200 | 20 | 42（15 few visual features、8 keyword domain、1 sparse fact、19 placeholder source_fact；`CVA-441` 同时命中 keyword+placeholder） | **59**（实际采样率 0.295；`CVA-491`/`CVA-434`/`CVA-450` 同时入样） | `ef85845a...e8d2ca` | `BATCH-5089a71f248e3190` |

- 高风险规则：`source_fact` 去空白后 <40 字符；`source_fact` 是占位说明（`placeholder_source_fact`）；`visual_features` <3；`dimension_tags` <2；同 wave 名称重复；Source 缺失或非 accessible；视觉域由标题关键词规则分配（`heuristic_keyword_domain`）。
- 清单输出：`data/expansion/review_packets/index.json`、`REVIEW-external_wave2.md/.json`、`REVIEW-cku_wave3.md/.json`；状态 `accepted_and_promoted`、`human_accepted=600`（400/200）、`promoted=true`，每条目的 `decision`/`reason` 仍为 null，因为决定是批次级的。
- 人工确认理由记录在批次记录中：用户于 2026-12-31 对话中确认整批接受 external_wave2 与 cku_wave3，并接受 CKU wave3 规则近似域与占位事实风险；无拒绝项。

## 里程碑

| 里程碑 | 每视觉领域目标 | 当前缺口 |
|---|---:|---|
| 300 完整视觉资产 | 15 | 已超过（当前 1,000） |
| 1,000 完整视觉资产 | 50 | 已达成（1,000 条），但 6 个领域仍低于 50 |
| 10,000 完整视觉资产 | 500 | 数据门禁未达标；尚差 9,000 条完整资产 |

## 命令

```bash
python complete_assets.py verify-baseline
python complete_assets.py audit
python candidate_pipeline.py
python candidate_review_packet.py
python cku_visual.py stats
python visual_expansion_plan.py
```

`visual_expansion_plan.py` 保留为早期 400 条基础映射候选队列的计划工具（当前报告 1,000 条正式映射、0 条待审）；完整扩量队列与审核请求以 `candidate_pipeline.py` 生成的 `data/expansion/pipeline_report.json` 为准。
