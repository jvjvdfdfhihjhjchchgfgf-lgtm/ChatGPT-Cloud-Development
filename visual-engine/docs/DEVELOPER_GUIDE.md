# 开发者指南

## 本地测试

```bash
cd visual-engine
python3 -m unittest discover -s tests -q
python3 -m compileall -q .
```

测试使用临时 SQLite/临时目录，不依赖网络。最近一次 GitHub Actions 验证见 `docs/TEST_REPORT.md`；不要把本地通过写成 Actions 通过。

## 主要入口

- `visual_cli.py`：统一 CLI。
- `studio.py`：loopback 页面（`page()` 可用于无浏览器测试）。
- `task_store.py`：任务持久化和检查点。
- `research_audit.py`：只读资产/来源/质量盘点。
- `database_v2.py`：v2 多表 SQLite。
- `release_package.py`：预发布源码/数据包构建。

## 修改数据规则

- 新增来源必须写 `research/sources.json`，保持 Source ID 唯一、日期带时区/合法、访问失败要记录而不是伪装成功。
- 不要把来源 note 自动转成正式 source_refs，不要把 candidate 自动改成 approved。
- 新增维度必须更新 `research/dimensions.json` 的 36 个稳定 ID 设计，并跑维度测试。
- 不要删除历史资产或合并同名 ID；合并需单独迁移和引用测试。

## 打包

```bash
python3 release_package.py --out dist
```

只从 git tracked 文件构建，自动排除 build/cache/venv；数据包包含数据清单和 SQLite。产物是 `PARTIAL` 预发布，不是最终 V1.0。生成后解压到干净目录跑测试和 CLI smoke，并记录 SHA-256。
