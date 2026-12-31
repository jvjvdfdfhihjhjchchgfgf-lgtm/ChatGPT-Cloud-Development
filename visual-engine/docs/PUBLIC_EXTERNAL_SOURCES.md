# 外部公开视觉来源接入（缺失视觉方向）

目标：为公开 CKU 未覆盖的视觉方向接入可追溯、许可兼容的公开元数据。只保存元数据，不下载或再分发源图片。

## 当前接入来源

| 来源 ID | 来源 | 许可 | 用途 |
|---|---|---|---|
| S06 | NASA Images API | 公共领域（NASA 媒体使用规范） | 天体物理、海洋科学 |
| S07 | Cleveland Museum of Art Open Access | CC0 | 建筑空间、高级时装、东方幻想 |
| S09 | OpenAlex | CC0 元数据 | 哲学意识、未来科幻、量子物理、数学拓扑、生成艺术 |

S08 保留给 Project Gutenberg，但本批网络不稳定未使用。

## 正式映射层（已人工审核）

- 外部公开资产元数据：`data/public-external/assets.jsonl`，100 条
- 外部视觉候选：`data/public-external/visual_candidates_external.jsonl`，100 条（`CVE-001`–`CVE-100`）
- 人工审核批次：`BATCH-134af71b2e420565`（reviewer=user，human full_review，sample_rate=1.0）
- 晋升状态：100 条外部候选已晋升为映射层人工接受视觉映射；随后升级为完整视觉资产 v1 的 100 条（`VA-CVE-001`–`VA-CVE-100`），完整资产升级字段为规则派生且未单独人工审核。

## 外部 wave2 候选（已接受并晋升）

- 外部公开资产元数据：`data/public-external/assets_wave2.jsonl`，400 条
- 外部视觉候选：`data/public-external/visual_candidates_external_wave2.jsonl`，400 条（`CVE-101`–`CVE-500`）
- 方向分布：东方幻想、哲学意识、天体物理、建筑空间、数学拓扑、未来科幻、海洋科学、生成艺术、量子物理、高级时装，各 40 条
- 原始候选文件保留 `auto_candidate` / `pending_review` / `not_formal_asset=true` 历史标记；是否接受以人工批次记录为准
- 审核请求：`REVIEW-external_wave2`（`data/expansion/pipeline_report.json`），`status=accepted_and_promoted`、`human_accepted=400`、`promoted=true`
- 人工批次：`BATCH-b782f1884794144f`（reviewer=user，human，full_review=false，抽样并集 41 = 40 抽样 + 1 高风险 `CVE-106`，实际采样率 0.1025；manifest `470bb124230435726f04adb5585d85e88f95247a0e4d54bcffdd786884b6df6b`）
- 晋升结果：400 条已进入映射层并升级为完整资产 v1（`VA-CVE-101`–`VA-CVE-500`）；升级字段为规则派生且未单独人工审核。

## 命令

```bash
python3 external_public_sources.py
python3 external_visual_factory.py
python3 candidate_pipeline.py
python3 cku_visual.py validate
python3 cku_visual_review.py audit
python3 visual_expansion_plan.py
```

后续新增候选仍必须经过真实人工 batch 审核后才能晋升；AI 预审不等于人工批准，完整资产层升级也不等于升级字段已人工审核。当前晋升后仍有仿生学、地质矿物、植物形态、珠宝金工、世界神话、电影摄影 6 个领域低于每域 50 条，需要新的许可兼容公开来源。
