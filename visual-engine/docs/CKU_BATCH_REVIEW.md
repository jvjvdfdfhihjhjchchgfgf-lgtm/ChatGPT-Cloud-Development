# CKU 批量人工审核

> 历史批次记录：本文件描述截至 2026-12-30 的批次/晋升状态。当前（2026-12-31）映射层共 1,000 条人工接受视觉映射（5 个批次：3 个 human full_review 批次 400 条 + 2 个抽样风险接受批次 600 条），完整视觉资产层 1,000 / 10,000（尚差 9,000，PARTIAL）；详见 `docs/SIX_ENGINE_LOOP.md` 与 `docs/CKU_EXPANSION.md`。

## 目的

不要求人工逐条点击 10,000 条，但仍保留人工责任和审计：

1. 人工完整审核手工种子；
2. 对自动候选抽样（默认至少 10%）；
3. 用 `cku_visual_batch.py` 记录一个 batch decision；
4. 只有 `reviewer_kind=human` 且 manifest hash 未变化的 batch 才能晋升；
5. AI 批量决定、样本不足、manifest 被篡改都会拒绝。

## 创建批量审核

```bash
cd visual-engine

# 例：12 条手工候选，要求全部抽样审核
python cku_visual_batch.py create \
  --ids CVP-001 CVP-002 CVP-003 CVP-004 CVP-005 CVP-006 CVP-007 CVP-008 CVP-009 CVP-010 CVP-011 CVP-012 \
  --sample CVP-001 CVP-002 CVP-003 CVP-004 CVP-005 CVP-006 CVP-007 CVP-008 CVP-009 CVP-010 CVP-011 CVP-012 \
  --reviewer "curator-a" \
  --reason "full review of 12 curated seeds" \
  --full-review \
  --reviewer-kind human

# 例：自动候选批次，至少抽样 ceil(10%)
python cku_visual_batch.py create \
  --ids CVA-001 CVA-002 CVA-003 \
  --sample CVA-001 \
  --reviewer "curator-a" \
  --reason "sample reviewed; batch gate passed" \
  --reviewer-kind human
```

当前示例命令只是用法；项目没有默认写入真实人工决定。`data/cku-public/visual_batch_decisions.jsonl` 当前不存在/为空。

## 晋升

```bash
python cku_visual_promote.py run \
  --db build/cku-public.sqlite \
  --out build/visual-assets.sqlite \
  --batches data/cku-public/visual_batch_decisions.jsonl
```

batch 内每条 mapping 会写入 `visual_assets`，`promotion_log` 记录 batch_id、reviewer 和 decision_id。晋升状态仍为 `researched` / `human_accepted`，不声称 `verified` 或专家审核。

## 当前状态

- 100 条候选
- 人工 batch 决策：1 条（`BATCH-d451ef2162f7791a`）
- reviewer：`user`
- `reviewer_kind=human`
- `full_review=true`，`sample_rate=1.0`
- 已晋升正式视觉资产：100 条
- 正式 JSONL：`data/cku-public/visual_assets.jsonl`
- 预审通过不等于人工批准；本批已经由用户明确确认全部通过
