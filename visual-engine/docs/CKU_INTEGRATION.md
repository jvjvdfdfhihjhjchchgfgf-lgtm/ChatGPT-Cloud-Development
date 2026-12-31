# CKU 知识层接入（公开/私有分流）

## 已完成

`cku_import.py` 把 CKU 作为**知识资产层**接入，不把它冒充视觉资产。

- 公开数据集：`data/cku-public/`
  - 7,232 条知识资产；
  - 1,090 条关系；
  - 4 个来源（S02 MeSH、S03 Gene Ontology、S04 PubChem、S05 GBIF）；
  - 覆盖 12 个 CKU 领域；
  - 0 条 S01 记录；
  - 0 条视觉映射（视觉层仍独立）。
- 私有全量库：`工作2区/cku-private/cku-private.sqlite`
  - 36,779 条资产；
  - 6,135 条关系；
  - 32 条视觉映射；
  - 包含 S01 29,547 条受限记录；
  - **不得提交到公开仓库或公开分发**。

## 为什么公开库没有 S01

S01 术语在线许可为个人学习研究、非商业使用、公开再分发需书面许可。因此：

- 公开子集排除所有含 S01 的资产；
- 私有全量库可本地用于检索、研究和概念探索；
- 任何对外输出不得包含 S01 原文或大规模派生内容，除非获得书面许可。

## 公开库重建

公开数据集是自包含的，不需要原始 94 MB ZIP：

```bash
cd visual-engine
python cku_import.py build-public --dataset data/cku-public --out-sqlite build/cku-public.sqlite
python cku_import.py stats --db build/cku-public.sqlite
python cku_import.py search --db build/cku-public.sqlite Bacteria --limit 5
python cku_visual.py stats
python cku_visual.py validate --db build/cku-public.sqlite
python cku_visual_factory.py --db build/cku-public.sqlite --output data/cku-public/visual_candidates_auto.jsonl --limit 88
python cku_visual_review.py audit --db build/cku-public.sqlite --output data/cku-public/visual_review_report.json
python cku_visual_review.py promotable
python cku_visual_promote.py run --db build/cku-public.sqlite --out build/visual-assets.sqlite --dry-run
```

统一 CLI：

```bash
python visual_cli.py knowledge stats
python visual_cli.py knowledge search Bacteria --limit 5
```

本地 UI 会显示“知识层 · CKU 公开子集”，并允许检索公开知识。知识资产与视觉资产分开展示。

## 从原始 CKU 包重新生成

```bash
python cku_import.py build \
  --cku /path/to/CKU_KNOWLEDGE_UNIVERSE_V1.0.zip \
  --out-sqlite build/cku-public.sqlite \
  --out-public data/cku-public \
  --mode public

# 私有全量，输出必须放在公开仓库之外
python cku_import.py build \
  --cku /path/to/CKU_KNOWLEDGE_UNIVERSE_V1.0.zip \
  --out-sqlite /path/outside/repo/cku-private.sqlite \
  --mode private
```

## 边界

- `SOURCE_LINKED` 只表示来源可追溯，不表示已验证或专家审核。
- 公开子集中 7,050 条有定义，但很多是英文 MeSH/GO 条目，没有官方中文名；不自动翻译。
- 私有库的 32 条视觉映射全部来自 S01 资产，不能进入公开库；CKU 原始公开子集的视觉映射为 0。
- 本批次另做了 **100 条公开视觉候选**：12 条手工种子 + 88 条自动候选；后续第二批 200 条公开 CKU 候选、外部 100 条公开候选合计 400 条均由真实人工 full_review batch 晋升为映射层人工接受视觉映射：`data/cku-public/visual_assets.jsonl`。原始候选文件仍保留 `not_formal_asset` 标记。
- CKU 的 50 领域 taxonomy 与当前 20 视觉领域不同，需要桥接；不要合并两套分类。
- 公开库的关系是 S03 等公开来源关系；不是跨领域视觉语义关系。
- 映射层人工接受视觉映射现为 **1,000 条**（5 个人工批次：3 个 human full_review 批次 400 条 + 2 个抽样风险接受批次 600 条；CKU 公开 500 + 外部公开 500）。完整视觉资产层 v1 为 1,000 条（严格 `Asset` v1，`complete_asset` 层，`evidence_level=derived`、`quality_status=researched`），升级字段为规则派生且未单独人工审核；1,000 里程碑已达成，10,000 目标尚差 9,000 条，状态保持 PARTIAL。视觉特征/提示词是设计推演，不是独立科学验证或专家审美结论。原外部 wave2 400 条与公开 CKU wave3 200 条已由真实人工批次接受并晋升（用户明确接受 CKU wave3 规则近似域与 19 条占位事实风险），原始候选文件保留历史 `pending_review` 标记；晋升后仍有 6 个领域低于每域 50 条，详见 `docs/CKU_EXPANSION.md` 与 `docs/SIX_ENGINE_LOOP.md`。
