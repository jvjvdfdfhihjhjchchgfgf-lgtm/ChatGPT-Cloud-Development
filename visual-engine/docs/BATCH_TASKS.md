# 批量任务、持久化与恢复

实现：`task_store.py`，SQLite 文件默认 `build/tasks.sqlite`。

## 真实语义

- `create` 只写一个 `pending` 任务及 JSON payload。
- `run` 按 `items` 顺序逐项调用 handler；每项结果在一个事务中写入 `task_results`，并把 `checkpoint.next_index` 推进到下一项。
- 任务异常时将状态置为 `failed`，保留已完成结果和当前 index；再次 `run` 从该 index 继续，不重跑已完成条目。
- 已完成任务再次 `run` 直接返回，不重复执行 handler。
- `cancel` 将非完成状态改为 `cancelled`；运行循环在下一项前检查取消状态。
- 结果是 JSON；不兼容值导致该任务失败，避免写入不可审计的结果。
- 没有后台 daemon。进程被 OS 杀掉后任务不会自动运行；重新打开进程并执行 `task run`/`task resume` 才会恢复。

## 当前注册任务

CLI 只注册 `audit_assets`：对给定 asset IDs 调用 `asset_quality.assess_asset`，只读检查 schema/source refs/状态一致性。它不执行网页研究、不生成资产、不自动 promotion。

## 测试

`tests/test_task_store.py` 使用临时 SQLite，覆盖：

1. 创建/重开/状态统计；
2. 中途异常后从 checkpoint 恢复，验证每项只处理一次；
3. 已完成任务幂等；
4. 取消后拒绝运行；
5. 非法参数；
6. 非 JSON 结果失败且保留 failed 状态。

`tests/test_visual_cli.py` 覆盖 CLI task create/run/results 和 JSON 输出。未覆盖多进程并发写、操作系统崩溃后的未提交事务、数据库损坏恢复和 10 万任务规模；这些仍是工程验收缺口。
