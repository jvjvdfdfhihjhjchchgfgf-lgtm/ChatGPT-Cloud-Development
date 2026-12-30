# Dimension Engine v1: 36 维登记与确定性线索拆解

## 当前能力

- 36 个稳定 dimension IDs 载于 `research/dimensions.json`，由 `dimension_registry.py` 用 strict `Dimension` schema 验证。
- 每个维度有名称、定义、起始选项、可组合/冲突说明、应用方向和词汇线索；数据文件不代表这些词表完整、经过专家校准或对任何图像模型通用。
- `dimension_engine.py --brief "..."` 为每个维度返回 `matched` 或 `unknown`、命中的原文线索、`inferred_value: null` 和方法说明。未知维度不会被模型擅自补齐。
- `dimension_engine.py --subject CX009 --dimension form --count 5` 比较资产的 `visual_features`，只返回词汇匹配证据。
- 旧维度 `rhythm` 暂以兼容别名映射到 canonical `motion`；不是完整意义等价。

## 明确限制

这是确定性的大小写不敏感子串匹配。匹配到一个 cue 不等于理解上下文、识别否定语义、物理兼容或审美质量；未匹配不表示用户需求里没有该维度。输出的 `unknown` 需要用户补充或另一个明确启用的解析方法处理。

`weight` 当前统一为 0.5 中性初始值，未校准、不参与评分。维度 `compatibility_rules` 和 `conflict_rules` 目前是描述性约束，不代表所有规则已有可执行检测器；冲突检查仍由现有 `conflicts.py` 显式标签规则承担。

## 测试

```bash
cd visual-engine
python3 dimension_registry.py
python3 dimension_engine.py --brief "月白色角色，旋转光束，浅景深，广角镜头"
python3 -m unittest discover -s tests -p 'test_dimension_engine.py' -v
```

`dimension_delivery.py` 将 36 个 canonical dimensions 映射到现有四种组合角色，作为启发式分工；没有线索时返回空 variants，不编造候选。测试覆盖 registry 数量/ID、旧 alias、线索证据、未知维度保持空值、角色映射和既有资产 cross-domain lexical comparison。它不证明语义分解或 36 个维度都有高质量资产覆盖。
