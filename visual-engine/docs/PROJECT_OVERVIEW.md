# 项目概览

《全域视觉资产研究与生成引擎》是一个本地优先的 Python 标准库项目：把视觉资产、来源、维度、概念、导演方案和评估记录结构化，并通过 CLI/SQLite/本地 Web 工作台检索和组合。

## 当前真实状态

**PARTIAL / 预发布开发版。** 已完成：

- 63 条 legacy 视觉种子（不是正式合格资产）；
- 6 条 Source registry 记录（5 个页面直接访问成功，1 个 HTTP 429 明确失败）；
- 10 条源文档研究记录、12 个可解析研究引用（不等于正式资产 source_refs）；
- 36 个稳定维度 ID 的注册与词汇 brief 拆解；
- 严格 schema v1 模型、只读迁移预检、来源/资产一致性门；
- typed Concept/DirectorPlan/Evaluation 适配器（五项文本/结构规则）；
- SQLite v2 多表索引、FTS5/降级检索、备份和任务 checkpoint/resume；
- 统一 CLI、本地 loopback 页面和 18 个空分类研究队列；
- CKU 知识层：公开子集 7,232 条知识资产/1,090 关系/12 领域；私有全量 36,779 条/32 视觉映射仅在工作区，S01 未公开。
- 公开视觉候选：100 条（12 curated + 88 auto pending_review）；预审 88 auto_pre_review、12 curated、0 needs_fix、0 promoted；human-only 晋升事务和 batch 抽样审核已实现，但当前人工决策 0，正式视觉资产 0。

尚未完成：

- 10,000 条合格独立视觉资产，目前正式合格资产 0；CKU 知识资产不能替代视觉资产；
- 全链路 36 维语义解析、完整可执行冲突规则；
- 完整概念创意机制、五变体差异门、商业导演高阶模板；
- 完整评估引擎、真实图像生成/评估、模型适配器；
- 正式研究采集、来源独立复核、多进程任务和完整导入导出；
- 最终 V1.0 验收与发布授权。

任何数量或功能声明以 `PROJECT_STATE.md`、`ASSET_COVERAGE_REPORT.md`、`TEST_REPORT.md` 和 `ACCEPTANCE_REPORT.md` 为准。
