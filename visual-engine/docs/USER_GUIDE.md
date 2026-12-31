# 用户指南（开发预览）

## 1. 查看系统真实状态

```bash
python3 visual_cli.py status
```

当前（2026-12-31，PARTIAL）应看到：

- 完整视觉资产 `complete_visual_assets=400`，`target={target_10000: 10000, remaining_to_10000: 9600, release_status: "PARTIAL"}`；
- 统一目录分层：`complete_asset=400`、`legacy_seed=63`、`research_atom=12`、`visual_mapping=400`；只有 `complete_asset` 计入 10,000；
- `source_registry` 12 条 Source（11 accessible、1 access_failed）；
- 旧 `assets` 仍为 63 条 legacy 记录（0 formal-valid）。

## 2. 搜索和查看资产

```bash
python3 visual_cli.py search --query 珐琅 --domain 珠宝金工 --limit 5
python3 visual_cli.py show CX012
python3 visual_cli.py search --query Biomineralization --layer complete_asset --limit 5
python3 visual_cli.py show VA-CVA-001 --layer complete_asset
```

默认搜索仍面向 legacy 目录以保持兼容；`--layer complete_asset` 查 400 条完整资产，`--layer visual_mapping` 查 400 条人工接受映射（不是完整资产）。也可打开本地页面并点击“完整视觉资产 v1”或映射层卡片查看详情。搜索结果中的研究状态/来源卡片不等于人工批准；完整资产的升级字段标注 `not_human_reviewed`。

## 3. 拆解创作需求

```bash
python3 visual_cli.py dimension-brief "月白色角色，浅景深，广角镜头"
```

输出 36 个维度的 matched/unknown；未命中的维度 `inferred_value` 为 null，不会被自动补写。六引擎试验中 29/36 维为显式 unknown。

## 4. 生成 typed 概念/导演草案

```bash
python3 visual_cli.py concept --subject CX009 --keyword 珐琅 --count 3
python3 visual_cli.py director examples/creative-delivery.json --created-at 2026-12-30T19:00:00Z
```

`director` 输出结构化 Concept、DirectorPlan 和五项规则评估。它不是最终审美评价，也不是已生成图片。

## 5. 任务恢复

```bash
python3 visual_cli.py task create --asset-id CX001 --db build/tasks.sqlite
# 复制上一步 task_id
python3 visual_cli.py task run <task_id> --db build/tasks.sqlite
python3 visual_cli.py task results <task_id> --db build/tasks.sqlite
```

ID 丢失时用 `task list` 查找。当前任务只做只读资产审核，不会自动批准或生成研究资产。

## 6. 检索 CKU 公开知识层

```bash
python3 cku_import.py build-public --dataset data/cku-public --out-sqlite build/cku-public.sqlite
python3 visual_cli.py knowledge stats
python3 visual_cli.py knowledge search Bacteria --limit 5
```

公开子集包含 S02–S05 的 7,232 条知识资产、1,090 条关系、12 个 CKU 领域；不包含 S01 术语在线内容。知识资产不计入视觉资产。

## 7. 完整资产层与扩量

```bash
python3 complete_assets.py verify-baseline
python3 complete_assets.py audit
python3 asset_catalog.py stats
python3 six_engine_trial.py
python3 candidate_pipeline.py
```

- 400 条完整视觉资产由 400 条人工接受视觉映射升级而来；映射层人工接受不等于升级字段已审核（升级字段人工审核 0 条）。
- 600 条待审自动候选（外部 wave2 400 + 公开 CKU wave3 200）仍未人工审核、未晋升，不计入 10,000；`candidate_pipeline.py` 只生成待审请求。
- 1,000 完整资产尚差 600 条，10,000 完整资产尚差 9,600 条；状态保持 PARTIAL。

## 8. 已知限制

无法在本版本中声称 10,000 条合格研究资产、完整商业导演模板、完整 18 项评估、真实图像质量判断或最终发布完成。详见 `docs/KNOWN_LIMITATIONS.md` 与 `docs/SIX_ENGINE_LOOP.md`。
