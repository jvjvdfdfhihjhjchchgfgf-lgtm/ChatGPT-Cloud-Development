# 安装与启动

## 环境

- Python 3.10+，当前验证：Python 3.12（GitHub Actions）和 Python 3.14（本地）。
- 无第三方依赖，纯 Python 标准库。
- 不需要 API Key、网络、数据库服务或虚拟环境。

## 从干净目录运行

```bash
cd visual-engine
python3 -m unittest discover -s tests -q
python3 build.py
python3 database_v2.py --build --output build/visual-v2.sqlite
python3 cku_import.py build-public --dataset data/cku-public --out-sqlite build/cku-public.sqlite
python3 visual_cli.py status
python3 visual_cli.py knowledge stats
python3 cku_visual.py stats
python3 cku_visual.py validate --db build/cku-public.sqlite
```

## 启动本地页面

```bash
python3 studio.py --port 8765
# 浏览器打开 http://127.0.0.1:8765
```

页面只绑定 loopback，不对外公开。停止服务用 Ctrl+C。

## 常见问题

- `validate --require-formal` 返回退出码 2：当前 63 条 legacy 记录没有 formal Asset v1 必填字段/来源，这是实际数据门禁，不是安装错误。
- `task run` 重新执行同一 task_id：检查 checkpoint；已完成 task 是幂等的，失败 task 会从 `next_index` 恢复。
- 需要完整研究/10,000 条数据：本项目当前未完成，不能通过安装步骤获得。
