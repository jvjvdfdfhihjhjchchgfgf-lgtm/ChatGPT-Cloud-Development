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
- 清洁打包：git archive 不再包含 build/cache，下载 artifact 已验证。

### 预发布包

- 源码 `Visual_Engine_Development_PARTIAL-src.zip`：SHA-256 `e1485b001f52df02f6d2e9ba293a3ce3000d1ec00dcd69c50158fff7978c7b4c`
- 数据 `Visual_Asset_Data_PARTIAL.zip`：SHA-256 `def141a5215ec376a718e1311d60fd3eac2223b8cad43f06ce5937ebae07d1f7`
- SQLite `visual-v2.sqlite`：SHA-256 `4861c6aac18c8f5b883ef004afbc9b44d51459a396af48cd224ef25fb0715e92`
- 构建 commit `32f1530b066026f34420908d6c5379498c18c2ee`；包内 `RELEASE_INFO.json` 和 `DATA_MANIFEST.json` 记录完整清单；本地解包验证 288 tests。GitHub Actions artifact `18269869437` 是限时副本。

### 明确不含

- 10,000 条合格资产（当前正式合格 0 条，legacy 63 条）；
- 独立事实审核、完整研究采集与来源抓取调度；
- 完整创意机制/五差异变体/高阶商业导演/完整 18 项评估；
- 真实图像生成或视觉质量评估；
- 完整导入导出、多进程并发任务、公网部署或最终 Release。
