# 用户指南（开发预览）

## 1. 查看系统真实状态

```bash
python3 visual_cli.py status
```

当前应看到 63 条 legacy 记录、6 条 Source、36 维、0 条正式合格资产，且 `release_status` 为 `PARTIAL`。

## 2. 搜索和查看资产

```bash
python3 visual_cli.py search --query 珐琅 --domain 珠宝金工 --limit 5
python3 visual_cli.py show CX012
```

也可打开本地页面并点击资产卡片查看详情。搜索结果中的研究状态/来源卡片不等于人工批准。

## 3. 拆解创作需求

```bash
python3 visual_cli.py dimension-brief "月白色角色，浅景深，广角镜头"
```

输出 36 个维度的 matched/unknown；未命中的维度 `inferred_value` 为 null，不会被自动补写。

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

公开子集包含 S02-S05 的 7,232 条知识资产、1,090 条关系、12 个 CKU 领域；不包含 S01 术语在线内容。另有 100 条公开视觉候选（12 curated + 88 auto pending_review），预审 88 auto_pre_review、12 curated、0 needs_fix、0 promoted；只有人工 accept 或 human batch 才可进入正式晋升事务；batch 默认至少抽样 10%，当前人工决策 0，正式视觉资产 0。

## 7. 已知限制

无法在本版本中声称 10,000 条合格研究资产、完整商业导演模板、完整 18 项评估、真实图像质量判断或最终发布完成。详见 `docs/KNOWN_LIMITATIONS.md`。
