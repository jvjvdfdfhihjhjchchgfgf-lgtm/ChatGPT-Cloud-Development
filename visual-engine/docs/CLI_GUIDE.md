# 统一 CLI 指南（当前 PARTIAL 状态）

入口：`visual_cli.py`。所有命令只读取本地数据，不联网、不部署、不自动批准资产。输出是 JSON，异常以退出码 2 返回。当前完整视觉资产 **1,063 / 10,000**（尚差 8,937 条；1,000 里程碑已达成，含 63 条 legacy 迁移），状态 `PARTIAL`。

```bash
cd visual-engine
python3 visual_cli.py init
python3 visual_cli.py status
python3 visual_cli.py report
python3 visual_cli.py doctor
python3 visual_cli.py search --query 珐琅 --domain 珠宝金工 --limit 5
python3 visual_cli.py search --query Biomineralization --layer complete_asset --limit 5
python3 visual_cli.py show VA-CVA-001 --layer complete_asset
python3 visual_cli.py show CX012
python3 visual_cli.py validate
python3 visual_cli.py validate --require-formal
python3 visual_cli.py dimensions
python3 visual_cli.py dimension-brief "月白色角色，浅景深"
python3 visual_cli.py concept --subject CX009 --keyword 珐琅 --count 3
python3 visual_cli.py director examples/creative-delivery.json --created-at 2026-12-30T19:00:00Z
python3 typed_delivery.py examples/creative-delivery-complete.json --layer complete_asset --created-at 2026-12-31T09:00:00Z
python3 creative_delivery.py examples/creative-delivery-complete.json --layer complete_asset --output build/delivery-complete
python3 visual_cli.py knowledge stats
python3 visual_cli.py knowledge search Bacteria --limit 5
python3 visual_cli.py visual-assets stats
python3 complete_assets.py verify-baseline
python3 complete_assets.py build
python3 complete_assets.py audit
python3 six_engine_trial.py
python3 candidate_pipeline.py
python3 candidate_review_packet.py
```

- `visual_cli.py` 的 `concept` / `director` 当前不暴露 `--layer`，默认使用 legacy 目录；完整资产层检索/组合走 `typed_delivery.py --layer complete_asset`、`creative_delivery.py --layer complete_asset` 与 `six_engine_trial.py`。`complete_assets.py`、`six_engine_trial.py`、`candidate_pipeline.py`、`candidate_review_packet.py` 是独立脚本入口。

## 数据与状态

- `init` 从现有 JSON 重建本地 `build/assets.sqlite` 并初始化 task 数据库；不执行研究批准或 schema 迁移。
- `status`（`report` 为别名）额外报告：
  - `complete_visual_assets`: 1,063（1,000 映射升级 + 63 legacy 迁移）
  - `target`: `{complete_visual_assets: 1063, target_10000: 10000, remaining_to_10000: 8937, release_status: "PARTIAL"}`
  - `catalog.by_layer`: `complete_asset=1063, legacy_seed=63, research_atom=12, visual_mapping=1000`；只有 `complete_asset` 计入 10,000。
  - `assets` 仍指 63 条 legacy 种子（0 formal-valid，0 approved/verified）；`source_registry` 报告 12 条 Source（11 accessible、1 access_failed）。
- 搜索/详情默认仍查 legacy 目录以保持兼容；加 `--layer complete_asset` 查完整资产层（1,063 条），加 `--layer visual_mapping` 查人工接受映射层（1,000 条，不等于完整资产）。`export` 导出某一层为 JSONL+manifest，`import` 只校验并暂存、不晋升。`legacy_seed` 与 `research_atom` 也可显式指定。
- `validate` 只做结构/引用检查。`--require-formal` 现在校验完整资产层（`data/complete-assets/visual_assets_v1.jsonl`），当前 1,000/1,000 schema 通过、0 unresolved source refs、0 unknown dimension tags；这不等于人工或事实验收。旧 legacy 63 条仍不通过 formal 校验，真实缺口由 `complete_assets.py audit` 报告。
- `doctor` 只检查本地文件、build 写权限和 36 维 registry；不检查网络、凭据或发布状态。
- `concept`、`dimension-brief` 和 `director` 是确定性候选/文本结构工具。`director` 只输出 generic 适配标记，没有厂商专属参数。`concept` / `director` 默认使用 legacy 目录；完整资产层通过 `typed_delivery.py --layer complete_asset` 或 `creative_delivery.py --layer complete_asset` 使用。
- `knowledge` 查询 `data/cku-public/` 构建的公开知识层；默认 `build/cku-public.sqlite`。公开子集 7,232 条、1,090 关系、12 领域、0 条 S01；知识资产不计视觉资产。
- `visual-assets` 查询映射层人工接受记录（500 条 CKU 公开 + 500 条外部公开 = 1,000 条映射，5 个人工批次：3 个 full_review 批次 400 条 + 2 个抽样风险接受批次 600 条）；正式导出在 `data/cku-public/visual_assets.jsonl`。完整资产是其上的升级层，分布见 `data/complete-assets/manifest.json`。

## 任务命令

```bash
python3 visual_cli.py task create --asset-id CX001 --db build/tasks.sqlite
python3 visual_cli.py task run <task_id> --db build/tasks.sqlite
python3 visual_cli.py task results <task_id> --db build/tasks.sqlite
python3 visual_cli.py task list --db build/tasks.sqlite
python3 visual_cli.py task cancel <task_id> --db build/tasks.sqlite
```

当前 CLI 只注册 `audit_assets` 任务，逐条调用 `asset_quality.assess_asset`。它不会修改资产或批准来源，也不声称能在进程被杀后自动重启；恢复需要用户再次执行 `task run`（或 `resume`）读取 checkpoint。

## 当前未实现

命令覆盖 `init`、import/export、完整研究采集、批量概念导出、最终打包等尚未接入统一 CLI。现有其他模块的 CLI 仍可独立运行，见各模块文档。
