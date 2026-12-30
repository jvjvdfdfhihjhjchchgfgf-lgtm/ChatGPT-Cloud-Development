# 架构

## 数据流

```text
legacy assets JSON ──> core.load_assets ──> asset_engine/director catalog
       │                     │
       │                     ├─> research_audit (只读盘点)
       │                     ├─> database_v2 (legacy 索引, is_formal=0)
       │                     └─> migration_preflight (只读迁移预检)
       │
research/*.json ──> source_registry ──> asset_quality (一致性门)
       │
dimensions.json ──> dimension_registry/engine ──> typed_delivery
       │
task_store.py (SQLite checkpoints) <── visual_cli.py
studio.py (loopback UI) ──> catalog/dimension/audit
```

## 模块边界

- `domain_schema.py`：strict schema v1，不改变 legacy 数据。
- `core.py`：遗留 JSON 校验和基础 SQLite 单表。
- `asset_engine.py`、`director.py`、`compiler.py`、`concept_search.py`：确定性检索/角色组合/模板。
- `dimension_engine.py`、`dimension_registry.py`、`typed_delivery.py`：36 维词汇拆解和 typed 适配。
- `source_registry.py`、`asset_quality.py`：来源 registry 和一致性门；不做网络访问/事实核查。
- `task_store.py`：本地任务持久化，没有 daemon。
- `database_v2.py`：多表索引实验路径；旧 JSON 仍是事实源。
- `release_package.py`：从 git tracked 文件生成预发布包，排除 build/cache。
- `_web`：`studio.py` 本地 UI，默认 127.0.0.1。

## 非目标/边界

没有微服务、云依赖、付费模型 API 或公网部署。任何“语义”“原创性”“审美”“事实审核”能力都必须在具体实现和测试中证明，当前不能由词汇匹配或调用者声明推断。
