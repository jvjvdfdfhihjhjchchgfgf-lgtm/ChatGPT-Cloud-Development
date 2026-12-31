# 外部公开视觉来源接入（缺失视觉方向）

目标：为公开 CKU 未覆盖的视觉方向接入可追溯、许可兼容的公开元数据。只保存元数据，不下载或再分发源图片。

## 当前接入来源

| 来源 ID | 来源 | 许可 | 用途 |
|---|---|---|---|
| S06 | NASA Images API | 公共领域（NASA 媒体使用规范） | 天体物理、海洋科学 |
| S07 | Cleveland Museum of Art Open Access | CC0 | 建筑空间、高级时装、东方幻想 |
| S09 | OpenAlex | CC0 元数据 | 哲学意识、未来科幻、量子物理、数学拓扑、生成艺术 |

S08 保留给 Project Gutenberg，但本批网络不稳定未使用。

## 当前新增数据

- 外部公开资产元数据：`data/public-external/assets.jsonl`，100 条
- 外部视觉候选：`data/public-external/visual_candidates_external.jsonl`，100 条（`CVE-001`–`CVE-100`）
- 人工审核批次：`BATCH-134af71b2e420565`（reviewer=user，human full_review，sample_rate=1.0）
- 晋升状态：100 条外部候选已晋升为正式视觉资产
- 预审：400 候选、388 `auto_pre_review`、12 curated、0 needs_fix
- 候选流水线：400 条（全部正式）；20 个视觉方向均已近似覆盖

## 命令

```bash
python3 external_public_sources.py
python3 external_visual_factory.py
python3 cku_visual.py validate
python3 cku_visual_review.py audit
python3 visual_expansion_plan.py
```

本批外部候选已完成人工 full_review 并晋升；后续新增候选仍需人工 batch 审核后才能晋升，AI 预审不等于人工批准。
