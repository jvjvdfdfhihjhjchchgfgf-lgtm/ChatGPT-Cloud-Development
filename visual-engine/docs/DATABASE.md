# SQLite v2 索引与检索

实现：`database_v2.py`。它不是正式资产迁移：旧 assets JSON 仍是事实源，SQLite 行标记 `is_formal=0`。完整资产层、映射层、legacy 与知识层在库中**分表/分账**，不得混算。

```bash
python3 database_v2.py --build --output build/visual-v2.sqlite
python3 database_v2.py --output build/visual-v2.sqlite --stats
python3 database_v2.py --output build/visual-v2.sqlite --search 引力透镜 --limit 5
python3 database_v2.py --output build/visual-v2.sqlite --complete-search Biomineralization --limit 5
python3 database_v2.py --output build/visual-v2.sqlite --complete-domain 仿生学 --limit 5
python3 database_v2.py --output build/visual-v2.sqlite --backup build/visual-v2-backup.sqlite
```

## 表

- `domains`、`categories`：来自 taxonomy（20 领域/60 分类）。
- `assets`：63 条 legacy 记录及 category、record status、payload、search_text；`is_formal=0`。
- `sources`：12 条 Source registry 记录（11 accessible、1 access_failed）。
- `dimensions`：36 条维度。
- `formal_visual_assets`：映射层 1,000 条人工接受视觉映射（5 个人工批次：400 条 full_review + 600 条抽样风险接受；不等于完整资产）。
- `complete_assets`：完整视觉资产 1,063 条严格 `Asset` v1（1,000 映射升级 + 63 legacy 迁移）；**唯一计入 10,000 目标的表**。
- `complete_fts`：`complete_assets` 的 FTS5 trigram 检索索引（不可用时降级）。
- `asset_sources`、`messages`、`concepts`、`director_plans`、`evaluations`：关系/内容表已建立；当前没有正式 concept/evaluation 数据。
- `asset_fts`：legacy `assets` 的 FTS5 trigram；不可用时元数据标记 `fts5_trigram=0`。

## 检索语义

- FTS5 trigram 对至少 3 个字符的查询启用；1–2 个字符（例如“珐琅”）自动退化为本地 `instr` 子串扫描，以避免 trigram 无法匹配短中文词。
- 返回 `matched_by`，明确当前是 `fts5_trigram` 还是 `substring_fallback`。
- 支持 `domain` 过滤和 limit 1..500；查询参数化，未拼接 SQL 值。完整资产用 `--complete-search` / `--complete-domain` 检索。
- 当前不是语义/向量检索。

## 备份与限制

`backup()` 使用 SQLite backup API 生成一致副本，测试比较复制前后表计数。当前未实现增量备份调度、WAL 并发压测、10k/100k 真实资产基准或数据库迁移版本链。SQLite 的 FTS 表只是中文/子串索引的实验路径，不能把结果称为语义匹配或知识验证。

`--stats` 分别报告：`assets=63`（legacy，`is_formal=0`）、`formal_visual_assets=1000`（映射层）、`complete_assets=1000`（完整资产层，schema 1,000/1,000，剩余 9,000）、`sources=12`、`dimensions=36`。`formal_asset_count` 仅指通过严格 schema 的完整资产层；legacy 63 条不计入 10,000 目标。
