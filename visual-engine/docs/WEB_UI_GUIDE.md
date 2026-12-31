# 本地 Web 工作台指南

```bash
cd visual-engine
python3 studio.py --port 8765
```

打开 `http://127.0.0.1:8765`。服务只绑定 loopback，不是公网部署；不要将其暴露到局域网或互联网。

## 当前可用

- 系统状态：分层目录计数（`complete_asset=1000`、`legacy_seed=63`、`research_atom=12`、`visual_mapping=1000`）、12 条 Source、36 维注册、task 统计；明确 1,000/10,000、剩余 9,000、`PARTIAL`。
- **完整视觉资产 v1** 区块：检索/查看 1,000 条严格 `Asset` v1 记录；详情显示 `evidence_level=derived`、`quality_status=researched`、research 字段（fact/mechanism 状态/visual atoms/creative translation/limits）、domain assignment 方法/规则、review 范围（仅映射层人工接受，升级字段 `not_human_reviewed`）。
- **映射层 · 人工接受视觉映射** 区块：1,000 条人工接受映射（5 个人工批次：400 条 full_review + 600 条抽样风险接受）；页面明确标注“不是完整资产”。
- legacy 目录卡片与单资产详情：63 条 legacy 种子、来源 note 数量、研究状态、维度词汇证据。
- 全文式名称/视觉特征过滤与领域筛选。
- 原创 seed 三域组合，输出确定性模板，并明确限制。
- Brief 词汇拆解：显示命中维度数和 unknown 数，不推断未命中值。

## 当前不可用或未验证

- 没有编辑、导入、导出、删除、审核或发布按钮；不能把页面上的候选或映射当作完整资产或已审核升级字段。
- 没有真实图像生成或图像质量评分。
- 没有完整任务启动 UI；任务目前通过 CLI 运行，页面只显示统计。
- 没有公网 HTTPS、多用户权限或 CSRF 设计；不应对外提供服务。
- 页面在手机窄屏上使用响应式布局，但完整浏览器端交互/可访问性尚未做自动化端到端验证。

HTML 构建函数 `page()` 已有单元测试覆盖基础页面、过滤、转义、完整资产/映射层区块、组合成功/失败；这不等同浏览器 E2E。
