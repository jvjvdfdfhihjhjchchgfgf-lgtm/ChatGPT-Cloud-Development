# CKU 视觉候选晋升事务

> 历史批次记录：本文件描述截至 2026-12-30 的批次/晋升状态。当前（2026-12-31）映射层共 1,000 条人工接受视觉映射（5 个批次：3 个 human full_review 批次 400 条 + 2 个抽样风险接受批次 600 条），完整视觉资产层 1,000 / 10,000（尚差 9,000，PARTIAL）；详见 `docs/SIX_ENGINE_LOOP.md` 与 `docs/CKU_EXPANSION.md`。

## 原则

- 自动候选和预审结果不能直接进入正式视觉资产表。
- 只有 `reviewer_kind=human` 的 `accept` 决策可以进入 `promotable`。
- `ai_assisted` 决策、`reject`、缺失公开源资产的候选都会被拒绝。
- 晋升使用 SQLite 事务；每一条正式视觉资产都保留 `decision_id`、`reviewer`、来源和来源许可。
- `quality_status` 为 `researched`，`review_status` 为 `human_accepted`；不声称 `verified` 或专家审核。

## 命令

```bash
cd visual-engine

# dry-run 只检查，不写正式资产表
python cku_visual_promote.py run \
  --db build/cku-public.sqlite \
  --out build/visual-assets.sqlite \
  --dry-run

python cku_visual_promote.py stats --out build/visual-assets.sqlite
```

## 人工决策后

```bash
python cku_visual_review.py decide CVA-001 \
  --decision accept \
  --reviewer "curator-a" \
  --reason "source link, visual specificity and prompt checked" \
  --reviewer-kind human

python cku_visual_promote.py run \
  --db build/cku-public.sqlite \
  --decisions data/cku-public/visual_review_decisions.jsonl \
  --out build/visual-assets.sqlite
```

## 当前状态

- 100 条候选已由人工 reviewer `user` 以 `full_review` 批量 accept
- `BATCH-d451ef2162f7791a`
- `reviewer_kind=human`，`sample_rate=1.0`
- 已写入正式视觉资产：100 条
- `quality_status=researched`，`review_status=human_accepted`
- `promotion_log`：100 行
- 正式 JSONL：`data/cku-public/visual_assets.jsonl`

正式晋升后仍需要进一步来源/许可审计和独立复核；本事务不自动扩大 10,000 条视觉资产目标。
