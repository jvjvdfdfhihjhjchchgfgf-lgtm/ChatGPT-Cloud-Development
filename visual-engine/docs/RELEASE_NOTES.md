# 发布说明

## 预发布状态（2026-12-30）

本提交是 **V1.0 预发布开发版，状态 PARTIAL**，不是最终 V1.0。

### 已加入

- 只读资产/数据质量审计和可复跑 JSON 报告。
- strict schema v1 模型及只读迁移预检。
- Source registry、6 条来源、研究引用校验和资产证据一致性门。
- 36 维 typed registry、词汇 brief 拆解和启发式角色映射。
- typed Concept/DirectorPlan/Evaluation 适配器及五项确定性评估。
- 统一 CLI、本地 loopback 页面、SQLite 任务 checkpoint/resume。
- SQLite v2 多表索引、FTS5/短中文 fallback、备份和 18 个空分类研究队列。
- CKU 知识层公开子集 7,232 条/1,090 关系/12 领域，S01 全部排除；私有全量 36,779 条/32 视觉映射只在工作区。
- 公开视觉候选 100 条（12 curated + 88 auto pending_review），预审 88 auto_pre_review/12 curated/0 needs_fix/0 promoted；human-only 晋升事务和 batch 抽样审核已实现，当前人工决策 0，未计正式视觉资产。
- 清洁打包：release source ZIP 由 git tracked 文件生成，下载 artifact 已验证。

### 预发布包

- 源码 `Visual_Engine_Development_PARTIAL-src.zip`：SHA-256 `051801898ecf0bc09c2e2c5c6a0d386c2a0daf2a0cc033e3aaa20239535f866d`
- 数据 `Visual_Asset_Data_PARTIAL.zip`：SHA-256 `40e26309344a40f0e79f9b71668f28467f5a6b7be7a206809250856ae4f358c3`
- SQLite `visual-v2.sqlite`：SHA-256 `4861c6aac18c8f5b883ef004afbc9b44d51459a396af48cd224ef25fb0715e92`
- 包构建 commit `e8777bc0d42b47ef36e17c086f5a3607d4a86f66`；包内 `RELEASE_INFO.json` 和 `DATA_MANIFEST.json` 记录完整清单；CI run `52844573445` 通过 295 tests。GitHub Actions artifact `18279403609` 是限时副本（到期 `2027-01-06T21:34:37Z`）。

### 明确不含

- 10,000 条合格资产（当前正式合格 0 条，legacy 63 条）；
- 独立事实审核、完整研究采集与来源抓取调度；
- 完整创意机制/五差异变体/高阶商业导演/完整 18 项评估；
- 真实图像生成或视觉质量评估；
- 完整导入导出、多进程并发任务、公网部署或最终 Release。
