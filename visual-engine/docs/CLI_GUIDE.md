# 统一 CLI 指南（当前 PARTIAL 状态）

入口：`visual_cli.py`。所有命令只读取本地数据，不联网、不部署、不自动批准资产。输出是 JSON，异常以退出码 2 返回。

```bash
cd visual-engine
python3 visual_cli.py init
python3 visual_cli.py status
python3 visual_cli.py report
python3 visual_cli.py doctor
python3 visual_cli.py search --query 珐琅 --domain 珠宝金工 --limit 5
python3 visual_cli.py show CX012
python3 visual_cli.py validate
python3 visual_cli.py dimensions
python3 visual_cli.py dimension-brief "月白色角色，浅景深"
python3 visual_cli.py concept --subject CX009 --keyword 珐琅 --count 3
python3 visual_cli.py director examples/creative-delivery.json --created-at 2026-12-30T19:00:00Z
python3 visual_cli.py knowledge stats
python3 visual_cli.py knowledge search Bacteria --limit 5
python3 cku_visual.py stats
python3 cku_visual.py validate --db build/cku-public.sqlite
python3 cku_visual_review.py audit --db build/cku-public.sqlite --output data/cku-public/visual_review_report.json
python3 cku_visual_review.py promotable
python3 cku_visual_batch.py list
python3 cku_visual_promote.py run --db build/cku-public.sqlite --out build/visual-assets.sqlite --dry-run
```

## 数据与状态

- `init` 从现有 JSON 重建本地 `build/assets.sqlite` 并初始化 task 数据库；不执行研究批准或 schema 迁移。
- `status`（`report` 为别名）返回 63 条 legacy asset、6 条 Source、12 条研究引用、36 个维度和当前 task 统计；同时明确 `release_status: PARTIAL`。
- `validate` 只做结构/引用检查。`--require-formal` 在当前 0 条 formal-valid legacy 数据上会以退出码 2 失败；这不是 CLI 故障，而是真实数据门禁。
- `doctor` 只检查本地文件、build 写权限和 36 维 registry；不检查网络、凭据或发布状态。
- `concept`、`dimension-brief` 和 `director` 是确定性候选/文本结构工具。`director` 只输出 generic 适配标记，没有厂商专属参数。
- `knowledge` 查询 `data/cku-public/` 构建的公开知识层；默认 `build/cku-public.sqlite`。公开子集 7,232 条、1,090 关系、12 领域、0 条 S01；知识资产不计视觉资产。
- `cku_visual.py` 校验 100 条公开视觉候选：12 条 `creative_candidate` + 88 条 `auto_candidate`/`pending_review`，全部不是正式资产；`cku_visual_factory.py` 可重建自动候选队列。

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
