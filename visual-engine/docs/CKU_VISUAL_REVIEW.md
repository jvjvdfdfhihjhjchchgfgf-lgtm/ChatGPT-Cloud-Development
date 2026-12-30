# CKU 视觉候选审核与晋升门

## 当前队列

- 100 条公开视觉候选：12 条 `creative_candidate` + 88 条 `auto_candidate`。
- 自动候选由 `cku_visual_factory.py` 从公开 CKU 定义/名称生成。
- 全部 `not_formal_asset`，正式视觉资产仍为 **0**。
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
- `promoted_formal_assets`: 0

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
- 任何候选都不得因为“预审通过”而变成正式视觉资产。
- 10,000 条视觉资产目标仍未达到。
