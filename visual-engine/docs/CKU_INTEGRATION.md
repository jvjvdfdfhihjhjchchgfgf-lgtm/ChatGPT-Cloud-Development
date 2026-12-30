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
- 本批次另做了 **100 条公开视觉候选**：12 条手工种子 `visual_candidates.jsonl` + 88 条自动候选 `visual_candidates_auto.jsonl`。自动候选由 `cku_visual_factory.py` 从公开定义/名称按规则生成，全部 `auto_candidate` / `pending_review` / `not_formal_asset`；12 条手工种子为 `creative_candidate`。两者都不是正式视觉资产。
- CKU 的 50 领域 taxonomy 与当前 20 视觉领域不同，需要桥接；不要合并两套分类。
- 公开库的关系是 S03 等公开来源关系；不是跨领域视觉语义关系。
- 这批知识资产和 100 条视觉候选不会自动增加“正式视觉资产”数量，也不会改变 10,000 视觉资产的验收状态。88 条自动候选全部 `pending_review`；`cku_visual_review.py` 只做确定性预审，只有显式 `reviewer_kind=human` 的 `accept` 记录才可进入 promotable 列表。`cku_visual_promote.py` 只对 human accept 做事务晋升；当前 0 条人工决策，正式视觉资产仍 0。
