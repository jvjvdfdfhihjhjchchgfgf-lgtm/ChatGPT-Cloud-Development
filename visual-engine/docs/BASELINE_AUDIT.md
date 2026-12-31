# 基线审计报告

> 历史记录：本文件是 2026-12-30 的早期基线审计快照，其中“0 正式资产 / 差 10,000”等描述仅代表当时状态。当前（2026-12-31）状态为 **PARTIAL**：完整视觉资产 1,000 / 10,000（尚差 9,000；1,000 里程碑已达成），详见 `docs/ACCEPTANCE_REPORT.md` 与 `docs/SIX_ENGINE_LOOP.md`。

- 审计日期：2026-12-30（环境日期）
- 审计仓库：`jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development`
- 分支：`main`
- 审计基线 SHA：`7fb98e93f7715600f59330bd1ef2ba89a3cce1de`
- 最近 CI：Visual engine run [52804790999](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52804790999)，success；测试/构建、研究与 brief demo、交付 smoke、批量 smoke、creative delivery 和打包步骤成功。
- 本地基线测试：`python3 -m unittest discover -s tests -v`，211 项通过。
- 变更后审计工具测试：215 项通过；该次本地结果不代表 GitHub Actions 已验证本次改动。

## 仓库与工程现状

项目采用 Python 标准库，资产主要以 JSON 保存；SQLite 基础代码在 `core.py`，测试在 `tests/`，本地单机 Web 工作台在 `studio.py`。仓库已有角色组合、候选检索、约束、证据声明、交付打包等多个模块，但不少机制是确定性/词汇启发式，不是模型语义理解、事实核验或图像审美评估。最新工作流只针对 `visual-engine/**` 和自身工作流文件触发，权限为 `contents: read`，构建物保留 7 天。

`visual-engine/PROJECT_STATE.md` 在基线不存在；旧交接信息主要累计在 `AGENT_HANDOFF.md`，且根目录 `PROJECT_STATE.md` 主要记其他早期轮次。因此本批次增加领域基线报告和任务台账，并在交接文件补充最新状态。

## 六大引擎审计

| 引擎/支撑 | 状态 | 证据与限制 |
|---|---|---|
| Research Engine | PARTIAL | 有 research cards、source notes、候选/证据门控与 coverage audit；没有来源读取/URL 可用性验证、采集断点任务或独立事实审核。 |
| Asset Engine | PARTIAL | 有 JSON 加载、字段基础验证、目录检索、角色编译和导出；统一领域模型不足，修改/归档、迁移和完整版本协议未形成。 |
| Dimension Engine | PARTIAL | `dimension_engine.py` 以词汇 cues 匹配 6 个维度；不是需求语义拆解，也未覆盖目标要求的 36 个维度。 |
| Concept Engine | PARTIAL | 有关键词候选、确定性跨域方案和变体/提示词输出；原创机制、概念持久化、全球唯一性等未实现或不可证明。 |
| Director Engine | PARTIAL | 有模板 profile、角色组合、交付格式；不是完整商业导演计划或已验证的模型适配器。 |
| Evaluation Engine | PARTIAL | 有显式标签冲突、结构/来源覆盖和规则门禁；没有完整逐项、可解释的视觉/商业质量评估，亦无最终图像评估。 |
| Storage / search | PARTIAL | 有 SQLite 建库及简单 `instr` 搜索；未见迁移系统、FTS/中文检索策略、完整关系表或基准测试。 |
| CLI / local UI | PARTIAL | 多个模块各自提供 CLI；本地工作台可查询/组合但不是完整多页面管理 UI。 |
| Batch / export | PARTIAL | 有批处理、检查、导出和可复现 manifest 能力；不能据此认定研究采集任务支持进程中断后续跑。 |
| CI / packaging | PARTIAL | 当前工作流真实执行测试、示例和 ZIP 上传；缺少独立数据质量、安全、干净解压安装验收工作流。 |

## 数据真实规模

由 `python3 research_audit.py` 从仓库 JSON 重新统计：

- 原始目录记录：63；唯一非空 ID：63。
- 规范化名称：60；检测到 3 组同名概念（引力透镜、莫比乌斯带、硅藻壳），尚未合并，避免破坏历史 ID 引用。
- 领域节点：20；分类节点：60；资产分类映射 63/63。
- 记录显式状态：40 条“待来源核验”、20 条 `creative_seed_unverified`、3 条状态未声明；按本审计规则 verified/approved/accepted 数量为 0。
- 资产行内直接 source refs/source URL：0/63。独立研究文件包含 4 行 source notes、3 条 enrichment cards、3 条 deep-research cards；跨文件 5 个不同 URL。URL 出现在数据中不代表已访问、可用、被独立核查或授权使用。
- source note 关联到 4 个资产 ID（其中两条指向同一莫比乌斯概念）；不可将其当成 4 个独立研究发现。
- 资产记录中 `definition`、`visual_description`、`dimension_tags`、`related_assets`、`source_refs`、`quality_status`、`aliases`、`usage_scenarios` 均为 0 条非空字段。
- 合格正式资产：0；候选/未审核与状态缺失记录不能算入正式合格资产。

完整统计、领域分布和已知限制见 `ASSET_COVERAGE_REPORT.md`。数据以仓库文件为准；没有通过脚本访问外部 URL。

## 缺陷、技术债务与风险

1. 三组重复概念跨文件共享稳定 ID 不同，搜索会重复呈现；当前只有检测，不做危险的自动合并。
2. 来源与资产分离，且“来源链接存在”和“资产已审核”容易被误读；所有报告需继续分开统计。
3. 分类映射完整只是结构完整，不证明二/三级分类覆盖充分或资产领域研究平衡。
4. 维度匹配使用字符串线索，不是语义检索；SQLite `instr` 扫描与 FTS/中文索引性能尚未量测。
5. 证据/审核元数据主要由调用者声明；不能将声明冒充身份认证、事实验证或专家审核。
6. 本地 Web Handler 应继续做请求体/输入长度、错误处理、并发与安全边界检查；当前仅绑定 `127.0.0.1`，不可视为对外部署。
7. 目标 10,000 条经过去重、具备研究证据和质量字段的资产，当前差 10,000 条；不允许用扩写/排列补数。

## 本批次实现与验证

新增 `research_audit.py` 结构化审计输出、旧顶层字段兼容、损坏输入报错；新增 4 个独立测试，覆盖计数、重复、分类/来源范围和坏数据。基线 211 项测试通过；变更后 215 项测试通过。提交 `ca19d69979f28626a706a6aa4b2b33811794b66a` 的 GitHub Actions run [52809096757](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52809096757) 已成功，完整 suite 215 项；7 天 development artifact ID `18265675411`。下载后发现 ZIP 含运行期 `build/` 与 `__pycache__/`；修正 commit `998281e91f5a37da1cd6dec3feeeb7370777aeee` 的 Actions run [52809437474](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52809437474) 已成功，下载 artifact ID `18265506119` 后核实 ZIP 147 entries、SHA-256 `9255d8b91325a850aa5a35b1f90470560f3eff0a24c67c44bfa525091a15f3fc`，无 build/cache/venv/.env，但路径重复嵌套一层。archive root 修正 commit `d405485ee85ddb66bef3a79e4cd36bb12d838663` 的 Actions run [52809779043](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52809779043) 成功。artifact ID `18264238859` 下载后 ZIP SHA-256 `bd0bf9160fbd71127638e66ed1c64630b71d891bea4a56db975d8a6c6df375f5`，146 entries，单层路径且无 build/cache/venv/.env；从下载 artifact 干净解压并运行 215 tests、DB build、audit、search、concept delivery 和 UI CLI help 均成功。Actions 报 Node.js 20 deprecation annotation，但本次 job 成功；这不代表更宽的数据/发行验收通过。

## 后续增量（同日）

追加建立 `domain_schema.py` strict schema v1：Asset、Source、Dimension、Concept、DirectorPlan、EvaluationCriterion/EvaluationResult、Task；包含版本字段、JSON 兼容约束、字段路径错误、enum/分数/时间校验。schema commit `a095a536d7fe07b9c001f2989cf52e2da08dae4d` 的 Actions run `52810619371` 通过 227 tests；后续只读迁移预检 commit `f2205a314eeac20106ccba7aa6b1756aea682fa8` 的 run `52812959922` 通过 232 tests。最新 artifact 下载后 clean-extract，预检/SQLite 对账通过。schema 尚未全面接入旧 CLI/SQLite；没有实际迁移，见 CORE-003。

后续新增 `source_registry.py`、`asset_quality.py` 和正式 `research/sources.json`：只校验 Source IDs、Asset source_refs、声明状态与 evidence level；审核状态只视为 caller-declared，永不自动 promotion。后续研究 batch 录入 6 条来源（5 页面 HTTP 200、Met 1 页面 HTTP 429 failed），10 条研究记录含 12 个可解析 refs；直接 Asset refs 仍 0，正式资产通过数/curator-review-ready/promotion 仍 0。source gate commit `b6328640c3b9547f0249507b40ea8b5f1b122334` 的 Actions run `52814114214` 通过 250 tests；真实研究 batch commit `982b475e6ef0477272a54e5b1c50761827fc053f` 的 Actions run `52815971646` 通过 254 tests，artifact clean-extract/source-reference checks 通过。

后续新增 `dimension_registry.py` 与 `research/dimensions.json`，登记 36 个稳定维度 ID、初始可选值和 lexical cues；`dimension_engine.py` 现在对 36 维返回匹配证据或 unknown，brief parser 不为未命中维度推断值。旧 6 维接口保留，`rhythm` 映射到 `motion`。权重统一 0.5 且未校准；兼容/冲突规则仍主要为说明性文本。Dimension commit `9ec75d65c1ef3af8286a8b70277c70cb2b92d10e` 的 Actions run `52817604350` 通过 258 tests；下载 artifact clean-extract 后 258 tests 与 36-dimension demo 通过。语义解析和可执行冲突规则仍未完成。

typed delivery commit `8ba79440c29800786b431d618dc2685e70862df3` 的 Actions run `52820836794` 通过 264 tests；artifact clean-extract 后 typed/dimension checks 通过。评估仍仅为五项规则，未接入图像或语义模型。

unified CLI/UI/task commit `2f614969a79e58c335347f90788d1e9818b5be9c` 的 Actions run `52822572147` 通过 278 tests；下载 artifact clean-extract 后 CLI status/task create/run/results、UI help 通过。当前只注册只读 audit task handler，未验证多进程并发或 OS kill 自动恢复。

SQLite v2/queue commit `00600f73811499dfc59b049de38982161ab2fb61` 的 Actions run `52823875756` 通过 286 tests；artifact clean-extract 后 v2 索引/研究队列检查通过。队列仅 18 个空分类目标，不增加正式资产。

## 剩余工作与验收差距

完整分阶段任务和验收标准见 `MASTER_TASKS.md`。当前阶段为“基线审计与可复跑数据质量盘点”；V1.0 状态为 **PARTIAL**，不可标记 release complete。最优先工作是收敛统一数据协议和质量门、真正可追溯研究/审核流，再扩充有来源的资产；之后完善数据库、六引擎闭环、CLI/UI/任务恢复、测试和交付包。
