# 资产覆盖与质量报告

- 统计时间：2026-12-30（环境日期）
- 统计基线：`7fb98e93f7715600f59330bd1ef2ba89a3cce1de` 加本地可复跑审计工具；最终交付提交 `921331dda9c0b49116ea7e7abd20fb578b39ed14`，Actions run `52827737478` 通过 288 tests，artifact `18271343651`。
- 重算命令：`cd visual-engine && python3 research_audit.py`
- 机器可读结果：命令输出 JSON；字段定义见 `research_audit.py`。

## 外部知识层（CKU，非视觉资产）

- 公开子集 `data/cku-public/`：7,232 条知识资产、1,090 条关系、4 个公开/CC 来源、12 个 CKU 领域；0 条 S01、0 条视觉映射。
- 私有全量 `工作2区/cku-private/cku-private.sqlite`：36,779 条、6,135 条关系、32 条视觉映射，含 29,547 条 S01 受限记录，不进入公开仓库。
- 知识资产与视觉资产是两个计数器；CKU 知识资产不直接计入视觉资产。
- 公开视觉候选 100 条（12 curated + 88 auto）已由用户 `user` 以 full_review 人工 batch 晋升为 100 条正式视觉资产：`data/cku-public/visual_assets.jsonl`，`quality_status=researched`、`review_status=human_accepted`。
- 正式视觉资产为 100 条，但距离 10,000 条仍差 9,900 条；其中 88 条自动候选的视觉特征仍是设计推演，不是独立科学核验。

## 总量

| 指标 | 实际值 | 解释 |
|---|---:|---|
| JSON 原始资产记录 | 63 | 来自 3 个 assets JSON |
| 唯一 ID | 63 | 不存在重复 ID；ID 唯一不代表概念唯一 |
| 规范化名称 | 60 | 仅规范化名称去空白/标点后的组数 |
| 重复概念名称组 | 3 | 引力透镜、莫比乌斯带、硅藻壳；保留原始记录和 ID |
| 20 领域分类节点 | 20 | 有分类节点不代表专业知识覆盖完成 |
| 二级类别节点 | 60 | taxonomy 中的分类节点数量 |
| 成功分类映射 | 63 / 63 | 仅映射存在性，不表示分类语义审核 |
| legacy 合格正式资产 | 0 | 63 条 legacy 记录无正式审核/来源字段；另有 CKU 视觉正式资产 100 条 |
| 状态未声明 | 3 | 历史 seed 文件无审核状态字段 |

## 状态与来源

- 正式 Source registry `research/sources.json`：6 条记录（5 accessible、1 access_failed）。研究 notes/cards 共 10 条记录、12 个可解析 source refs、0 个悬空来源 ID；当前研究文件共 6 个不同 URL（其中 1 个直接访问失败）。
- 63 条 legacy 资产记录均没有 formal `source_refs`；research card refs 不等于资产表 refs。
- deterministic formal asset quality gate：schema-valid 0、ready-for-curator-review 0、promotion 0。该 gate 只查 schema/link/status 一致性，不做事实判断。
- `待来源核验`：40 条。
- `creative_seed_unverified`：20 条原创设计种子，明示为未核验。
- status 未声明：3 条。
- 本审计识别的 verified/approved/accepted：0 条。
- 资产记录自身包含 `source_refs` / `source_url` / `url`：0 条。
- 外置 source notes：4 行，链接到 4 个资产 ID；其中 D03_1 和 TOPO_0001 为同一莫比乌斯概念的重复引用，不能算独立发现。
- enrichment cards：3 条；deep-research cards：3 条；跨上述研究文件共有 5 个不同 URL。
- 是否联网检查 URL、阅读全文、独立核验结论或人工审核：均未执行/无法从当前数据证明。

## 领域记录数量

| 领域 | 记录 | 领域 | 记录 |
|---|---:|---|---:|
| 天体物理 | 4 | 数学拓扑 | 4 |
| 微观生物 | 4 | 量子物理 | 3 |
| 仿生学 | 3 | 地质矿物 | 3 |
| 海洋科学 | 3 | 植物形态 | 3 |
| 建筑空间 | 3 | 工业设计 | 3 |
| 高级时装 | 3 | 珠宝金工 | 3 |
| 世界神话 | 3 | 哲学意识 | 3 |
| 东方幻想 | 3 | 电影摄影 | 3 |
| 艺术史 | 3 | 生成艺术 | 3 |
| 材料科学 | 3 | 未来科幻 | 3 |

说明：此分布反映当前记录数量，不等于每域研究深度或来源质量均衡。

## 完整字段覆盖

另有 36 条 dimension definitions 在 `research/dimensions.json`，这是系统维度目录，不是已有资产的标签覆盖。63 条旧资产的 `dimension_tags` 实际非空数仍为 0。

63 条记录中以下字段非空数均为 0：`definition`、`visual_description`、`dimension_tags`、`related_assets`、`source_refs`、`quality_status`、`aliases`、`usage_scenarios`。已有的 `visual_features` 字段在旧 schema 中存在，但其内容不等价于完整定义、审核来源或 36 维结构。

## 去重和质量规则

当前脚本按 casefold 后去除空格/标点的名称做碰撞提示，并保留全部记录。它不判断定义、结构、来源或视觉特征的语义等价，不执行 merge/delete。未来合并必须保留稳定 ID 的 alias/redirect 与引用迁移记录，并由独立测试证明数据库和交付结果不丢失。

此报告不得用于宣传“63 条正式研究资产”或“已覆盖 20 个完整领域”。V1.0 10,000 条合格独立资产目标未达成；不能用同义改写、排列组合、重复编号或文件数量填补差额。
