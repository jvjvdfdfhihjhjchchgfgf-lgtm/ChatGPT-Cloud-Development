# SQLite v2 索引与检索

实现：`database_v2.py`。它不是正式资产迁移：旧 assets JSON 仍是事实源，SQLite 行标记 `is_formal=0`。

```bash
python3 database_v2.py --build --output build/visual-v2.sqlite
python3 database_v2.py --output build/visual-v2.sqlite --stats
python3 database_v2.py --output build/visual-v2.sqlite --search 引力透镜 --limit 5
python3 database_v2.py --output build/visual-v2.sqlite --backup build/visual-v2-backup.sqlite
```

## 表

- `domains`、`categories`：来自 taxonomy。
- `assets`：63 条 legacy 记录及 category、record status、payload、search_text；`is_formal=0`。
- `sources`：6 条 Source registry 记录。
- `dimensions`：36 条维度。
- `asset_sources`、`messages`、`concepts`、`director_plans`、`evaluations`：关系/内容表已建立；当前没有正式 concept/evaluation 数据。
- `asset_fts`：可用时使用 FTS5 trigram；不可用时元数据标记 `fts5_trigram=0`。

## 检索语义

- FTS5 trigram 对至少 3 个字符的查询启用；1–2 个字符（例如“珐琅”）自动退化为本地 `instr` 子串扫描，以避免 trigram 无法匹配短中文词。
- 返回 `matched_by`，明确当前是 `fts5_trigram` 还是 `substring_fallback`。
- 支持 `domain` 过滤和 limit 1..500；查询参数化，未拼接 SQL 值。
- 当前不是语义/向量检索。

## 备份与限制

`backup()` 使用 SQLite backup API 生成一致副本，测试比较复制前后表计数。当前未实现增量备份调度、WAL 并发压测、10k/100k 真实资产基准或数据库迁移版本链。SQLite 的 `asset_fts` 只是中文/子串索引的实验路径，不能把结果称为语义匹配或知识验证。

`formal_asset_count` 当前为 0；`assets=63` 是 legacy 行数，不是 63 条合格正式资产。
