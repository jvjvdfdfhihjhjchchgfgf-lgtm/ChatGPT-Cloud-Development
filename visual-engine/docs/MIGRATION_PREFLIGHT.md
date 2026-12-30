# 旧资产迁移预检报告

- 预检方式：只读；未修改 `assets/*.json`、来源数据或 SQLite。
- 生成器：`migration_preflight.py`
- 机器报告：[`MIGRATION_PREFLIGHT.json`](MIGRATION_PREFLIGHT.json)
- 复现：`cd visual-engine && python3 migration_preflight.py`
- 写入新的报告文件：`python3 migration_preflight.py --output docs/MIGRATION_PREFLIGHT.json`（如果文件已存在会拒绝覆盖）。
- 强制质量门：`python3 migration_preflight.py --strict`；当前数据有待补全字段，所以应以退出码 2 提醒调用方，不代表脚本异常。

## 汇总

| 项目 | 预检结果 |
|---|---:|
| 旧记录 | 63 |
| 唯一非空 ID | 63 |
| 重复 ID 组 | 0 |
| 规范化名称组 | 60 |
| 同名候选组 | 3 |
| 已符合 formal Asset v1 | 0 |
| 需要人工补充/审核 | 63 |
| 至少有 source-note 关联的资产 ID | 4 |
| 实际迁移 | 未执行 |

## 能安全列出的草稿字段

- `asset_id`、`name → canonical_name`、`domain`、`visual_features` 可保留为草稿映射，各 63 条。
- `creative_applications → usage_scenarios` 可作为已有应用描述草稿，43 条；这不代表用途已经审核。
- `aliases` 当前有 0 条。
- `category`、`source_type`、旧状态、`provenance`、`roles` 和 `usage` 仅保留为 review-only 元数据；不会映射成正式 asset type、evidence level 或 quality status。

## 安全映射后仍缺失的 formal 字段

| 字段 | 记录数 |
|---|---:|
| `definition` | 63 |
| `visual_description` | 63 |
| `asset_type` | 63 |
| `language` | 63 |
| `dimension_tags` | 63 |
| `combination_rules` / `incompatibilities` / `related_assets` | 各 63 |
| `source_refs` | 63 |
| `evidence_level` / `quality_status` / `confidence` | 各 63 |
| `created_at` / `updated_at` | 各 63 |
| `usage_scenarios` | 20（其余 43 条已有 `creative_applications` 草稿映射） |

Source notes 有关联到 4 个资产 ID，但 source note 不是带稳定 `source_id` 的 `Source` 对象，故不能直接填入正式 `source_refs`。其中莫比乌斯带存在同概念不同资产 ID 的记录；预检只报告，不自动合并或删除。

## 结论与后续

这 63 条目前都不能直接晋升为 strict formal Asset v1。下一步应先完成显式 Source 记录和审核字段，再建立可重跑、可备份、可对账的导入迁移；没有足够证据时继续留在候选状态。机器报告逐条包含原文件/索引、schema 错误、安全草稿映射、缺失字段、仅供审核字段、来源 note 数量和“未执行迁移”标记。
