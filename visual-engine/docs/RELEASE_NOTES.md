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
- 公开视觉候选 12 条，全部 `creative_candidate`、`not_formal_asset`、来源 S02，未计正式视觉资产。
- 清洁打包：release source ZIP 由 git tracked 文件生成，下载 artifact 已验证。

### 预发布包

- 源码 `Visual_Engine_Development_PARTIAL-src.zip`：SHA-256 `aba0b48b8d9582dad3defd5bcd6794ed2e2fae3f55d34be7747befda9d161ebc`
- 数据 `Visual_Asset_Data_PARTIAL.zip`：SHA-256 `11b6af0c56b0c1503154f8945fcb8c0446a24c13656b9da07f56f0f3b0ba4f2f`
- SQLite `visual-v2.sqlite`：SHA-256 `29207ad9552f548b84cf2a7cb4184ab499635c8955cce9aa92ed9432b84fd358`
- 构建 commit `557bcfff2feb5fc87533d7104f547ebfe2fb28b6`；包内 `RELEASE_INFO.json` 和 `DATA_MANIFEST.json` 记录完整清单；本地/CI 解包验证 288 tests。GitHub Actions artifact `18271384993` 是限时副本（到期 `2027-01-06T19:42:36Z`）。

### 明确不含

- 10,000 条合格资产（当前正式合格 0 条，legacy 63 条）；
- 独立事实审核、完整研究采集与来源抓取调度；
- 完整创意机制/五差异变体/高阶商业导演/完整 18 项评估；
- 真实图像生成或视觉质量评估；
- 完整导入导出、多进程并发任务、公网部署或最终 Release。
