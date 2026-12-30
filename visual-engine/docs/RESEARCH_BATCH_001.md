# 真实来源研究小批次 001

- 访问日期：2026-12-30 UTC
- 范围：对仓库已有的脉冲星、引力透镜、莫比乌斯带、掐丝珐琅卡片做来源读取/关联修正；没有新增或升级 formal Asset。
- 机器记录：`research/sources.json`；相关卡片和 source notes 中添加稳定 `source_refs`。
- 访问方式：对候选公共网页做直接 HTTP GET，并阅读与具体声明相关的页面片段。未复制长篇原文、图片或媒体。

## 来源与读取结果

| Source ID | 来源 | HTTP / 状态 | 本批次记录的相关声明（中文转述） |
|---|---|---|---|
| `SRC-NASA-PULSARS-001` | [NASA Science — Pulsars](https://science.nasa.gov/mission/hubble/science/science-behind-the-discoveries/hubble-pulsars/) | 200 / accessible | 页面说明脉冲星是快速自转、强磁场中子星；辐射束扫过观测视线时出现周期脉冲。 |
| `SRC-NASA-LENSING-001` | [NASA Science — Hubble Watches Cosmic Light Bend](https://science.nasa.gov/missions/hubble/hubble-watches-cosmic-light-bend/) | 200 / accessible | 页面说明质量会使光偏折，并将 Abell 2813 图像中的弧状光认作被透镜化的背景星系光，而非本身弯曲的星系。 |
| `SRC-MATHWORLD-MOBIUS-001` | [Wolfram MathWorld — Möbius Strip](https://mathworld.wolfram.com/MoebiusStrip.html) | 200 / accessible | 条目说明莫比乌斯带由带面半扭转后首尾接合得到，属于单侧、不可定向曲面。 |
| `SRC-UIUC-TOPOLOGY-001` | [University of Illinois — Surface Classification notes](https://jeffe.cs.illinois.edu/teaching/comptop/2020/notes/20-surface-classification.html) | 200 / accessible | 课程讲义用 Möbius band 讨论曲面可定向性。此来源作为第二个数学来源，不代表全球唯一性证明。 |
| `SRC-ASHMOLEAN-CLOISONNE-001` | [Ashmolean Museum — Eastern Art Online collection resource](https://jameelcentre.ashmolean.org/collection/6/659/666) | 200 / accessible | 页面描述粉末玻璃釉熔附于铜或其他金属胎、金属条分隔图案，并经多次烧制和抛光形成平滑表面。 |
| `SRC-MET-CLOISONNE-001` | [The Met — Chinese Cloisonné](https://www.metmuseum.org/essays/chinese-cloisonne) | 429 / access_failed | 本次直接请求被限流；`relevant_claims` 留空，不以搜索片段冒充已阅读全文。掐丝工艺的本批次技术说明改由已直接访问的 Ashmolean 页面支持。 |

## 关联情况

- 已建立 6 条 Source 记录：5 条页面本次可直接访问，1 条访问失败。
- 4 条 source notes、3 条 enrichment cards 全部已关联来源 ID；deep-research cards 中 R001、R002 已关联，R003 的 NASA Roman URL 本批次没有直接访问，明确标记 `source_url_not_accessed_in_current_batch`。
- 总计 10 条研究记录中 9 条带来源引用，12 个来源引用关系，未发现悬空 Source ID。
- 旧 63 条资产记录依然没有 strict formal Asset `source_refs`，因此 formal Asset quality gate 仍为 0 条通过、0 promotion。研究卡的 Source link 不等于旧资产已迁移或获批。

## 证据和设计边界

`accessible` 仅表示该 URL 在本次响应成功且相关片段被读取；它不认证机构身份、研究结论、版权许可或审核者资格。声明是对页面内容的短摘要/转述，尚未由第二位研究者独立核查。创意视觉转译仍是设计推演，不是原来源的客观事实。所有状态保存在 Source registry；Met 的 429 明确保留为失败记录。
