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
- 公开视觉候选 100 条已由用户人工 full_review batch 晋升为 100 条正式视觉资产（`BATCH-d451ef2162f7791a`，reviewer=user）；`quality_status=researched`、`review_status=human_accepted`。
- 清洁打包：release source ZIP 由 git tracked 文件生成，下载 artifact 已验证。

### 预发布包

- 源码 `Visual_Engine_Development_PARTIAL-src.zip`：SHA-256 `39db369cd36de7e40a5a3322aea1b6fe9d4dc9daa3c5f91d11006c71d3b18dcb`
- 数据 `Visual_Asset_Data_PARTIAL.zip`：SHA-256 `d9dbb8e07252343cc21f13626a98e1ab4bc85a02313880900b07f06d223347a9`
- SQLite `visual-v2.sqlite`：SHA-256 `4861c6aac18c8f5b883ef004afbc9b44d51459a396af48cd224ef25fb0715e92`
- 包构建 commit `eb86facbb9e41c81a01cdb51ff1baa361d8555af`；包内 `RELEASE_INFO.json` 和 `DATA_MANIFEST.json` 记录完整清单；CI run `52857930271` 通过 307 tests。GitHub Actions artifact `18283649138` 是限时副本（到期 `2027-01-06T23:00:36Z`）。

### 明确不含

- 10,000 条合格资产（当前正式合格 0 条，legacy 63 条）；
- 独立事实审核、完整研究采集与来源抓取调度；
- 完整创意机制/五差异变体/高阶商业导演/完整 18 项评估；
- 真实图像生成或视觉质量评估；
- 完整导入导出、多进程并发任务、公网部署或最终 Release。
