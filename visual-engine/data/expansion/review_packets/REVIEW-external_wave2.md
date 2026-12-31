# 人工审核抽样清单 · REVIEW-external_wave2

- 状态：**accepted_and_promoted**（human_accepted=400，promoted=true；已由真实人工批次接受并晋升，清单保留抽样/高风险审核快照）
- wave：`external_wave2`
- 候选批次：400 条；manifest_hash：`470bb124230435726f04adb5585d85e88f95247a0e4d54bcffdd786884b6df6b`
- 审核策略：10% batch sampling plus full review of high-risk items
- 10% 抽样：40 条（rate=0.10，确定性 seed `sample-v1`）
- 高风险：1 条；本次需人工查看的并集：**41 条**
- 批次说明：外部 wave2 的视觉域来自公开元数据 primary_domain；规则派生视觉特征不是独立科学验证。原始候选文件保留 pending_review / not_formal_asset 历史标记；是否接受以人工批次记录为准。
- 人工批次：`BATCH-b782f1884794144f` · reviewer `user` (human) · full_review=false · 实际采样率 0.1025 · manifest `470bb124230435726f04adb5585d85e88f95247a0e4d54bcffdd786884b6df6b`
- 人工确认时间：2026-12-31T09:03:37Z
- 人工确认理由：用户于2026-12-31在对话中明确确认：「确认 external_wave2 整批接受」。人工按风险抽样策略接受 external_wave2 全部 400 条候选映射：确定性 10% 样本 40 条 + 高风险项 CVE-106 全量复核，并集 41 条（实际采样率 0.1025，manifest 470bb124230435726f04adb5585d85e88f95247a0e4d54bcffdd786884b6df6b，审核包 REVIEW-external_wave2）；无拒绝项。已接受风险：视觉域来自公开元数据 primary_domain；视觉特征为规则设计推演，不是独立科学验证；人工接受仅覆盖映射字段，升级后的 research/domain/usage 等字段仍为规则派生、未单独人工审核。
- 审核范围：批次映射字段（visual_mapping）；升级为完整资产后的 research/domain/usage 等字段仍为规则派生，未单独人工审核。

## 抽样清单（样本 + 高风险）

| # | mapping_id | 计划视觉域 | 名称 | 来源 | 视觉特征 | 来源事实（截断） | 风险标记 |
|---:|---|---|---|---|---|---|---|
| 1 | CVE-440 | 数学拓扑 | Interval neutrosophic sets and topology | S09 | 曲面/流形结构、拓扑变形与连续曲面、几何网格与空间关系 | Purpose In 2005, Smarandache generalized the Atanassov's intuitionistic fuzzy sets (IFSs) to neutrosophic set… | 抽样 |
| 2 | CVE-133 | 天体物理 | Hubble Spins a Web Into a Giant Red Spider Nebula | S06 | 星云气体与尘埃层次、星体辐射与光谱色、深空尺度与引力结构 | Huge waves are sculpted in this two-lobed nebula called the Red Spider Nebula, located some 3,000 light-years… | 抽样 |
| 3 | CVE-430 | 数学拓扑 | An Introduction to Contact Topology | S09 | 曲面/流形结构、拓扑变形与连续曲面、几何网格与空间关系 | This text on contact topology is a comprehensive introduction to the subject, including recent striking appli… | 抽样 |
| 4 | CVE-152 | 海洋科学 | From satellite altimetry to Argo and operational oceanography: three… | S09 | 海流与水体层理、海床地形与沉积纹理、海洋生物/矿物群落 | The launch of the French/US mission Topex/Poseidon (T/P) (CNES/NASA) in August 1992 was the start of a revolu… | 抽样 |
| 5 | CVE-443 | 数学拓扑 | Topology of Manifolds | S09 | 曲面/流形结构、拓扑变形与连续曲面、几何网格与空间关系 | Elementary concepts characterizations of $\overline E^1$ and $S^1$ Locally connected spaces fundamental prope… | 抽样 |
| 6 | CVE-360 | 未来科幻 | There is no such Thing as Science Fiction | S09 | 未来城市/机械结构、科技光效与界面层次、异星/未来空间叙事 | Taking Tom Godwin’s classic – and controversial – sf short story ‘The Cold Equations’ as its starting point,… | 抽样 |
| 7 | CVE-377 | 未来科幻 | Science in science fiction | S09 | 未来城市/机械结构、科技光效与界面层次、异星/未来空间叙事 | Science fiction, from Star Trek to Star Wars , is hugely popular and pupils will surely have encountered good… | 抽样 |
| 8 | CVE-139 | 天体物理 | The Infrared Helix | S06 | 星云气体与尘埃层次、星体辐射与光谱色、深空尺度与引力结构 | The Helix nebula exhibits complex structure on the smallest visible scales. It is composed of gaseous shells… | 抽样 |
| 9 | CVE-298 | 东方幻想 | Ten Bamboo Studio Painting and Calligraphy Handbook (Shizhuzhai shuhu… | S07 | 山水层叠与留白、祥云/龙纹等东方纹样、水墨与矿物色层次 | Ten Bamboo Studio Painting and Calligraphy Handbook (Shizhuzhai shuhua pu): Bamboo. 1633. ['Southeast China,… | 抽样 |
| 10 | CVE-475 | 生成艺术 | Toward a Pedagogy of Generative Art | S09 | 算法生成的重复单元、参数化网格与秩序、程序化色彩与节奏 | 1. Abstract Abstract: In the Spring of 2011, I developed and taught a course in generative art within the New… | 抽样 |
| 11 | CVE-130 | 天体物理 | Dying Star Shrouded by a Blanket of Hailstones Forms the Bug Nebula | S06 | 星云气体与尘埃层次、星体辐射与光谱色、深空尺度与引力结构 | Release Date: May 3, 2004 A Dying Star Shrouded by a Blanket of Hailstones Forms the Bug Nebula (NGC 6302) Th… | 抽样 |
| 12 | CVE-495 | 生成艺术 | Generative Art and Aesthetics | S09 | 算法生成的重复单元、参数化网格与秩序、程序化色彩与节奏 | As artists who choose mathematical principles as their theme, we are blessed with a never-ending stream of co… | 抽样 |
| 13 | CVE-103 | 天体物理 | The Tarantula Nebula | S06 | 星云气体与尘埃层次、星体辐射与光谱色、深空尺度与引力结构 | NASA Spitzer Space Telescope, formerly known as the Space Infrared Telescope Facility, has captured in stunni… | 抽样 |
| 14 | CVE-478 | 生成艺术 | Software Engineering in Generative Art | S09 | 算法生成的重复单元、参数化网格与秩序、程序化色彩与节奏 | This Special Issue on Software Engineering in Generative Art gathers some of the latest research at the inter… | 抽样 |
| 15 | CVE-201 | 建筑空间 | The Oxford Dictionary of Architecture | S09 | 建筑轮廓与透视、结构层次与空间纵深、材质接缝与光影 | ‘a valuable piece of scholarship, and the definitive reference work on architecture and landscape design’ – H… | 抽样 |
| 16 | CVE-286 | 东方幻想 | Landscape after Guo Zhongshu | S07 | 山水层叠与留白、祥云/龙纹等东方纹样、水墨与矿物色层次 | Landscape after Guo Zhongshu. c. 1680–1705. ['China, Qing dynasty (1644–1911)']. Hanging scroll; ink on paper… | 抽样 |
| 17 | CVE-221 | 高级时装 | The Fundamentals of Fashion Design | S09 | 服装轮廓与剪裁、织物经纬与褶皱、装饰纹样与工艺细节 | The Fundamentals of Fashion Design provides a fully illustrated introduction to the key elements of fashion d… | 抽样 |
| 18 | CVE-110 | 天体物理 | Hubble Images Searchlight Beams from a Preplanetary Nebula | S06 | 星云气体与尘埃层次、星体辐射与光谱色、深空尺度与引力结构 | NASA image release April 27, 2012 The NASA/ESA Hubble Space Telescope has been at the cutting edge of researc… | 抽样 |
| 19 | CVE-435 | 数学拓扑 | Convergence functions and their related topologies | S09 | 曲面/流形结构、拓扑变形与连续曲面、几何网格与空间关系 | A convergence function is a correspondence between the filters on a given set S and the subsets of S which sp… | 抽样 |
| 20 | CVE-211 | 建筑空间 | Architecture and Culture: Architecture's Disciplinarity | S09 | 建筑轮廓与透视、结构层次与空间纵深、材质接缝与光影 | (2013). Architecture and Culture: Architecture's Disciplinarity. Architecture and Culture: Vol. 1, Discipline… | 抽样 |
| 21 | CVE-196 | 建筑空间 | European Identity and Architecture | S09 | 建筑轮廓与透视、结构层次与空间纵深、材质接缝与光影 | Architecture has become an important discourse for new expressions of post-national identity in general and i… | 抽样 |
| 22 | CVE-355 | 未来科幻 | The Routledge Concise History of Science Fiction | S09 | 未来城市/机械结构、科技光效与界面层次、异星/未来空间叙事 | The term ‘science fiction’ has an established common usage, but close examination reveals that writers, fans,… | 抽样 |
| 23 | CVE-265 | 东方幻想 | Paintings after Ancient Masters: A Lohan [after Guanxiu] | S07 | 山水层叠与留白、祥云/龙纹等东方纹样、水墨与矿物色层次 | Paintings after Ancient Masters: A Lohan [after Guanxiu]. 1598–1652. ['China, Ming dynasty (1368–1644)']. alb… | 抽样 |
| 24 | CVE-237 | 高级时装 | Fashion Design Research | S09 | 服装轮廓与剪裁、织物经纬与褶皱、装饰纹样与工艺细节 | Every fashion collection begins with research. But how do you start? How do you use that research? Fashion De… | 抽样 |
| 25 | CVE-432 | 数学拓扑 | Modeling Internet topology | S09 | 曲面/流形结构、拓扑变形与连续曲面、几何网格与空间关系 | The topology of a network, or a group of networks such as the Internet, has a strong bearing on many manageme… | 抽样 |
| 26 | CVE-135 | 天体物理 | NASA Explores the Carina Nebula by Touch | S06 | 星云气体与尘埃层次、星体辐射与光谱色、深空尺度与引力结构 | Release Date March 30, 2010 The raised arcs, lines, dots, and other markings in this 17-by-11-inch Hubble Spa… | 抽样 |
| 27 | CVE-276 | 东方幻想 | Ten Bamboo Studio Collection of Calligraphy and Painting | S07 | 山水层叠与留白、祥云/龙纹等东方纹样、水墨与矿物色层次 | Ten Bamboo Studio Collection of Calligraphy and Painting. 1633. ['Southeast China, Jiangsu Province, Nanjing'… | 抽样 |
| 28 | CVE-142 | 海洋科学 | Regional Oceanography: An Introduction | S09 | 海流与水体层理、海床地形与沉积纹理、海洋生物/矿物群落 | Introduction - what drives the ocean currents? temperature, salinity, density and the oceanic pressure field… | 抽样 |
| 29 | CVE-362 | 未来科幻 | Modernism and Science Fiction | S09 | 未来城市/机械结构、科技光效与界面层次、异星/未来空间叙事 | To what extent can the future-oriented narratives of science fiction, emerging alongside modernism during the… | 抽样 |
| 30 | CVE-102 | 天体物理 | Horsehead Nebula | S06 | 星云气体与尘埃层次、星体辐射与光谱色、深空尺度与引力结构 | Rising from a sea of dust and gas like a giant seahorse, the Horsehead nebula is one of the most photographed… | 抽样 |
| 31 | CVE-459 | 数学拓扑 | Monoidal Topology: A Categorical Approach to Order, Metric, and Topol… | S09 | 曲面/流形结构、拓扑变形与连续曲面、几何网格与空间关系 | Monoidal Topology describes an active research area that, after various past proposals on how to axiomatize '… | 抽样 |
| 32 | CVE-244 | 高级时装 | Construction for Fashion Design | S09 | 服装轮廓与剪裁、织物经纬与褶皱、装饰纹样与工艺细节 | Construction is the foundation of fashion design; it takes passion and great skill to turn a two-dimensional… | 抽样 |
| 33 | CVE-312 | 哲学意识 | Hegel's philosophy of mind | S09 | 意识意象与观念空间、象征性几何与隐喻层次、内省氛围与留白 | As with any highly systematic body of thought, Hegel's philosophy of mind can be reconstructed from many pers… | 抽样 |
| 34 | CVE-159 | 海洋科学 | Oceanography : an illustrated guide | S09 | 海流与水体层理、海床地形与沉积纹理、海洋生物/矿物群落 | Frontispiece - the global ocean how the science of oceanography developed, M.B. Deacon the atmosphere and the… | 抽样 |
| 35 | CVE-452 | 数学拓扑 | The topology of the large-scale structure of the universe | S09 | 曲面/流形结构、拓扑变形与连续曲面、几何网格与空间关系 | It has been suggested recently that the topology of a distribution of galaxies can be characterized by the me… | 抽样 |
| 36 | CVE-207 | 建筑空间 | Spaces of Global Cultures: Architecture, Urbanism, Identity | S09 | 建筑轮廓与透视、结构层次与空间纵深、材质接缝与光影 | This book brings together a series of new and historical case studies to show how different phases of globali… | 抽样 |
| 37 | CVE-222 | 高级时装 | Standard vs. Upcycled Fashion Design and Production | S09 | 服装轮廓与剪裁、织物经纬与褶皱、装饰纹样与工艺细节 | Value streams for collected post-consumer textiles continue to be analyzed within the global challenge to dev… | 抽样 |
| 38 | CVE-471 | 生成艺术 | Generative Art and Media Translations | S09 | 算法生成的重复单元、参数化网格与秩序、程序化色彩与节奏 | The definitions and taxonomies of Margaret Boden and Philip Galanter are used in this study to explore the in… | 抽样 |
| 39 | CVE-483 | 生成艺术 | Use of Musical Systems in Generative Art | S09 | 算法生成的重复单元、参数化网格与秩序、程序化色彩与节奏 | Generative art is an artistic production method that includes an autonomous system that can make decisions on… | 抽样 |
| 40 | CVE-351 | 未来科幻 | The Oxford Handbook of Science Fiction | S09 | 未来城市/机械结构、科技光效与界面层次、异星/未来空间叙事 | The Oxford Handbook of Science Fiction attempts to descry the historical and cultural contours of SF in the w… | 抽样 |
| 41 | CVE-106 | 天体物理 | Nebula? No, It the Cat Eye Crater! | S06 | 星云气体与尘埃层次、星体辐射与光谱色、深空尺度与引力结构 | Nebula? No, It the Cat Eye Crater! | 高风险：sparse_source_fact |

## 高风险规则

- `sparse_source_fact`（1 条）：source_fact 去空白后少于 40 字符，事实锚点过短
- `placeholder_source_fact`（0 条）：source_fact 是占位说明（记录无定义/摘要/描述正文），不是真实事实锚点
- `few_visual_features`（0 条）：visual_features 少于 3 个，视觉推演特征不足
- `few_dimension_tags`（0 条）：dimension_tags 少于 2 个
- `duplicate_source_name`（0 条）：同 wave 内 source_name_en 规范化后重复
- `source_not_accessible_or_missing`（0 条）：source_ids 含缺失或非 accessible 的 Source
- `heuristic_keyword_domain`（0 条）：视觉域由标题关键词规则分配，容易误配（如 Power Plants → 植物形态）

## 人工确认结果

- 该 wave 整批 400 条映射已由人工批次 `BATCH-b782f1884794144f` 接受并晋升。
- 人工审核覆盖并集 41 条（实际采样率 0.1025）；未逐条全量复核，也不将本清单等同于逐条人工审核记录。
- 原始候选文件继续保持 `pending_review` / `not_formal_asset=true` 历史标记；正式映射与完整资产保存在独立层。
- 升级字段（research/domain/usage 等）仍标注 `not_human_reviewed`。
