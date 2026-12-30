# 独立审查入口（开发中）

当前不是最终审计包；此文件先记录可复核入口，不能被理解为 V1.0 完成。

- 仓库：`https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development`
- 审计基线 SHA：`7fb98e93f7715600f59330bd1ef2ba89a3cce1de`
- 基线审计提交 SHA：`ca19d69979f28626a706a6aa4b2b33811794b66a`
- 当前打包修正提交 SHA：`998281e91f5a37da1cd6dec3feeeb7370777aeee`
- Actions run：`52809437474` success（Python 3.12，215 tests；artifact ID `18265506119`，7 天到期）。ZIP SHA-256 `9255d8b91325a850aa5a35b1f90470560f3eff0a24c67c44bfa525091a15f3fc`，147 entries，无 build/cache/venv/.env，但路径多嵌套一层；新的 archive root 修正已在本地 clean extraction 测试通过、待 Actions 验证。此前 run `52809096757` 的 ZIP 曾包含临时目录，完整迭代证据见 TEST_REPORT。
- 核心目录：`visual-engine/`
- 资产加载/SQLite 基础：`core.py`、`build.py`
- 资产目录和编译：`asset_engine.py`、`director.py`、`compiler.py`
- 研究卡与来源关联：`deep_research.py`、`research_enrichment.py`、`research/`
- 维度词汇匹配：`dimension_engine.py`；当前仅 6 个确定性词汇规则维度。
- 概念/交付：`concept_search.py`、`creative_delivery.py`、`master_template.py`
- 规则评估/冲突：`conflicts.py`、`quality_gate.py`、`delivery_eval.py`；不是图像美学模型。
- 本地 UI：`studio.py`；默认只监听 loopback。
- 审计命令：`cd visual-engine && python3 research_audit.py`
- 资产统计：`docs/ASSET_COVERAGE_REPORT.md`
- 基线审计：`docs/BASELINE_AUDIT.md`
- 主任务表：`docs/MASTER_TASKS.md`
- 测试：`docs/TEST_REPORT.md`
- 验收差距：`docs/ACCEPTANCE_REPORT.md`

## 方法边界

系统当前主要是 Python 标准库确定性逻辑、字符串匹配、显式规则和模板编译；未接入外部生成模型或 embedding。可离线执行的现有模块不需要付费 API。数据内有外部来源 URL 但本审计未联网访问、未验证 URL 可用性，也不能证明来源内容准确或授权状态。审核/来源元信息部分由调用者声明，不是身份认证。原创设计种子与研究事实必须分开。当前没有对成品图像做评估。

## 当前真实数字与未完成项

查看 `docs/ASSET_COVERAGE_REPORT.md` 和 `docs/ACCEPTANCE_REPORT.md`。当前 63 条记录、60 个规范化名称、3 组重名、0 条合格正式资产；10,000 目标未达成。技术债务/下一步按 `docs/MASTER_TASKS.md` 跟踪。本文件待项目最终验收时补上最终 SHA、最终目录、动作编号、构建物位置与散列、完整端到端证据和剩余限制。
