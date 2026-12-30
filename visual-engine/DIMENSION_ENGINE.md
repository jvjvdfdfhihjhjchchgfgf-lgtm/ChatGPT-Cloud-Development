# 视觉维度拆解与比较

36 个 canonical dimension IDs 和起始词表位于 `research/dimensions.json`。查看目录与 brief 分解：

```bash
python dimension_registry.py
python dimension_engine.py --brief "月白色角色，旋转光束，浅景深，广角镜头"
python dimension_engine.py --subject CX009 --dimension form --count 5
```

Brief 输出对每一维标记 matched/unknown，保留原始命中词并将 `inferred_value` 设为 null，不补未知内容。资产比较只显示 `visual_features` 子串证据。`rhythm` 是旧兼容别名，映射到 `motion`。

全系统以词汇线索为准，不是语义理解、物理兼容或审美评估。维度 `weight` 尚未校准；兼容/冲突说明尚非全部可执行规则。详情与限制见 [`docs/DIMENSION_ENGINE.md`](docs/DIMENSION_ENGINE.md)。
