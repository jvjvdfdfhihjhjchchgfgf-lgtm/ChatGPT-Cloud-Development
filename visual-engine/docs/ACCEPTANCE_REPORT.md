# 当前验收状态（非最终 V1.0 验收）

**总体：PARTIAL。不得发布或标记 RELEASE COMPLETE。**

## 已有证据

- 严格 schema v1 模型（Asset/Source/Dimension/Concept/DirectorPlan/Evaluation/Task）已提交；Actions run `52810619371` 通过 227/227。模型仍待接入遗留模块与 SQLite。
- 只读迁移预检工具和逐条 JSON/Markdown 报告已提交；63 条均需人工补充，0 条自动迁移。Actions run `52812959922` 通过 232/232；下载 artifact clean-extract smoke 通过。数据库迁移仍未做。
- Source registry / asset quality gate 已提交；Actions run `52814114214` 通过 250/250。真实研究 batch 001 已提交，Actions run `52815971646` 通过 254/254，6 条 Source records（5 accessible、1 429 failed），12 条 research refs 可解析；formal legacy Asset schema-valid 仍为 0、promotion 0。
- 36 维 registry 与词汇 brief decomposition 已提交；Actions run `52817604350` 通过 258/258，artifact clean-extract 通过。unknown 保持显式；不是语义解析，权重未校准，冲突规则未全部可执行。
- typed Concept/DirectorPlan/Evaluation 适配器已提交；Actions run `52820836794` 通过 264/264，artifact clean-extract 通过。有严格 schema、稳定 concept ID 和五项确定性评估；不是原创性、美学或图像质量评估。
- Unified CLI、本地 UI 和 SQLite 任务恢复已提交；Actions run `52822572147` 通过 278/278，artifact clean-extract 后 CLI/task/UI smoke 通过。仍无完整导入导出、浏览器 E2E 或并发进程验证。
- SQLite v2 与 research queue 已提交；Actions run `52823875756` 通过 286/286，artifact clean-extract 通过。63 legacy 行仍非正式资产，18 个空分类只是研究目标。数据 10,000 门禁仍为 BLOCKED。
- 预发布包已从 commit `557bcfff2feb5fc87533d7104f547ebfe2fb28b6` 生成：源码 ZIP、数据 ZIP、SQLite、manifest、SHA-256；Actions run `52825959007` 通过 288 tests/artifact `18271384993`，本地干净解包 288 tests 和 SQLite/queue checks 通过。
- CKU 知识层已接入本地工作树：公开子集 7,232 条/1,090 关系/12 领域可独立重建；私有 36,779 条/32 视觉映射仅留工作区，S01 未进公开库。首批 100 条视觉候选由用户人工 full_review batch `BATCH-d451ef2162f7791a` 晋升；第二批 200 条（`CVA-101`–`CVA-300`）由用户人工 full_review batch `BATCH-ae1a145e0812bd2b` 晋升。当前正式视觉资产 300 条，距 10,000 条仍差 9,700 条；这些资产的视觉特征是设计推演，不是独立科学核验。当前 316 tests；包必须标注 PARTIAL，不得称 V1.0 RELEASE COMPLETE。
- 300 条正式视觉资产已接入主系统：`database_v2.py` 新增 `formal_visual_assets` 表与检索；`visual_cli.py` 新增 `visual-assets stats/search/show/audit`，`status` 输出 `formal_visual_assets`；`studio.py` 增加正式资产检索/详情。领域/质量审计报告：`data/cku-public/formal_visual_audit.json`（覆盖 11 个 CKU 来源领域，20 个视觉领域中约 11 个方向覆盖、9 个方向缺失；去重后 300 条独立来源、300 个唯一 prompt）。
- 第二批公开 CKU 视觉候选已生成并审核：`visual_candidates_expansion.jsonl` 200 条（`CVA-101`–`CVA-300`），预审 300 候选、288 `auto_pre_review`、12 curated、0 needs_fix；用户确认全部通过后创建 human full_review batch `BATCH-ae1a145e0812bd2b`（sample_rate=1.0）并晋升为正式资产。
- 缺失视觉方向的外部公开来源已接入：`external_public_sources.py` 从 NASA Images API（S06，公共领域）、Cleveland Museum of Art Open Access（S07，CC0）、OpenAlex（S09，CC0 元数据）抓取 100 条公开元数据，生成 100 条外部候选（`CVE-001`–`CVE-100`，`auto_candidate` / `pending_review`）。预审总计 400 候选、388 `auto_pre_review`、12 curated、0 needs_fix；`visual_expansion_plan.json` 显示正式 300 条、待审核 100 条、流水线 400 条，20 个视觉方向均已近似覆盖（此前缺失的 9 个方向各补 10 条候选）。外部候选尚未人工审核，不能计入正式资产。

- 仓库/分支/main SHA 和最近 Actions 已确认，基线 CI run `52804790999` 成功。
- 当前本地 Python 测试 215/215 通过，审计 JSON 可生成和解析。
- 目录含 20 个领域节点、60 个分类节点、63 条资产记录；审计器将记录、重复名称、状态和来源引用分开统计。
- 已有确定性检索、跨域组合、结构化交付片段、规则冲突检查、轻量本地 UI 与构建 workflow。

## 未满足的关键门禁

- 合格独立资产数 0，远低于 10,000。
- 六大引擎都只有部分实现；数据协议/迁移/关系型数据库、中文全文检索、36 维引擎、完整 Director/Evaluation 等未满足完整目标。
- 无研究来源独立核验、完整断点续跑任务、统一 CLI 和完整可操作 UI。
- Actions run `52809096757`、`52809437474`、`52809779043` 均通过。最终 run artifact 已确认干净且根目录正确；从下载 ZIP 解压后完整 215 tests、SQLite build、audit/search/concept/creative delivery/UI CLI smoke 通过。完整六引擎业务端到端、安全和大规模性能测试未全部执行。
- 最终发行包、数据库/数据包、SHA-256 与完整审计包尚未交付。

下一步依 `MASTER_TASKS.md` 推进；任何功能只有完成对应验收和证据后才可改状态。
