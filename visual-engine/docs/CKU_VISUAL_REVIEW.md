# CKU 视觉候选审核与晋升门

> 历史记录：本文件记录首批 100 条候选的预审/人工审核流程（2026-12-30）。当前（2026-12-31）映射层共 1,000 条人工接受映射（5 个批次：400 full_review + 600 抽样风险接受），完整视觉资产 1,000 / 10,000（PARTIAL，尚差 9,000）；详见 `docs/SIX_ENGINE_LOOP.md`。

## 当前队列

- 100 条公开视觉候选：12 条 `creative_candidate` + 88 条 `auto_candidate`。
- 自动候选由 `cku_visual_factory.py` 从公开 CKU 定义/名称生成。
- 100 条候选已由用户明确确认全部通过人工审核并晋升为正式视觉资产；原始候选文件仍保留 `not_formal_asset` 标记，正式表在 `build/visual-assets.sqlite` / `data/cku-public/visual_assets.jsonl`。
- 审核报告：`data/cku-public/visual_review_report.json`。

```bash
cd visual-engine
python cku_visual_review.py audit --db build/cku-public.sqlite \
  --output data/cku-public/visual_review_report.json
python cku_visual_review.py promotable
```

## 自动预审结果

`cku_visual_review.py` 检查：

- 源资产是否存在于公开 CKU DB；
- 来源是否仅 S02–S05；
- 36 维标签是否合法；
- 视觉特征数量；
- 提示词是否足够具体；
- 是否仍标记为非正式资产；
- 源资产是否重复。

当前 100 条候选：

- `curated`: 12
- `auto_pre_review`: 88
- `needs_fix`: 0
- `promoted_formal_assets`: 100（人工 batch `BATCH-d451ef2162f7791a`）

预审不是人工审核，也不等于审美评价。

## 人工决定与晋升

```bash
# 人类审核记录
python cku_visual_review.py decide CVA-001 \
  --decision accept \
  --reviewer "curator-a" \
  --reason "source link, visual specificity and prompt checked" \
  --reviewer-kind human

# 查看可晋升候选
python cku_visual_review.py promotable
```

只有 `reviewer_kind=human` 的 `accept` 记录才进入 `promotable`。`ai_assisted` 决定不会自动晋升。批量人工审核可用 `cku_visual_batch.py`：记录 reviewer、reason、mapping_ids、sampled_ids、sample_rate 和 manifest_hash；默认至少抽样 10%，可用 `--full-review` 要求全部抽样。样本不足、AI 决定、manifest 篡改都不晋升。详见 `docs/CKU_BATCH_REVIEW.md`。

## 边界

- 88 条自动候选全部 `pending_review`。
- 12 条手工候选也需要人工确认。
- 预审通过本身不会自动变成正式资产；本批是用户明确人工确认后的 batch 晋升。
- 10,000 条视觉资产目标仍未达到。
