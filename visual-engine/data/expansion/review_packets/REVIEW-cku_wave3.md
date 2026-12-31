# 人工审核抽样清单 · REVIEW-cku_wave3

- 状态：**accepted_and_promoted**（human_accepted=200，promoted=true；已由真实人工批次接受并晋升，清单保留抽样/高风险审核快照）
- wave：`cku_wave3`
- 候选批次：200 条；manifest_hash：`ef85845a6406fcc2cc77198833d31351b0125a9987d495e9f593076eefe8d2ca`
- 审核策略：10% batch sampling plus full review of high-risk items
- 10% 抽样：20 条（rate=0.10，确定性 seed `sample-v1`）
- 高风险：42 条；本次需人工查看的并集：**59 条**
- 批次说明：公开 CKU wave3 的视觉域全部由 cku_visual_domain_rule 近似分配（source_default 192 条、keyword 8 条）；这是检索辅助，不是专家分类；另有 19 条 S04 材料的 source_fact 只是占位说明「无定义正文」，均已列为高风险。审核策略为 10% 抽样 + 高风险全量；人工批次若接受，需显式接受规则近似域与占位事实风险。原始候选文件保留 pending_review / not_formal_asset 历史标记；是否接受以人工批次记录为准。
- 人工批次：`BATCH-5089a71f248e3190` · reviewer `user` (human) · full_review=false · 实际采样率 0.2950 · manifest `ef85845a6406fcc2cc77198833d31351b0125a9987d495e9f593076eefe8d2ca`
- 人工确认时间：2026-12-31T09:03:37Z
- 人工确认理由：用户于2026-12-31在对话中明确确认：「cku_wave3 整批接受（接受规则近似域与占位事实风险）」。人工按风险抽样策略接受 cku_wave3 全部 200 条候选映射：确定性 10% 样本 20 条 + 高风险项 42 条（15 few_visual_features、8 heuristic_keyword_domain、1 sparse_source_fact、19 placeholder_source_fact，去重重叠后并集 59 条，实际采样率 0.295，manifest ef85845a6406fcc2cc77198833d31351b0125a9987d495e9f593076eefe8d2ca，审核包 REVIEW-cku_wave3）；无拒绝项。已明确接受风险：全部 200 条视觉域为 cku_visual_domain_rule 近似分配（source_default 192、keyword 8），是检索辅助而非专家分类；19 条 S04 占位来源事实（CVA-441–CVA-459，无定义正文）作为占位事实风险接受，原始候选文件保留占位文本与历史 pending 标记；视觉特征为设计推演，不是独立科学验证；人工接受仅覆盖映射字段，升级后的 research/domain/usage 等字段仍为规则派生、未单独人工审核。
- 审核范围：批次映射字段（visual_mapping）；升级为完整资产后的 research/domain/usage 等字段仍为规则派生，未单独人工审核。

## 抽样清单（样本 + 高风险）

| # | mapping_id | 计划视觉域 | 名称 | 来源 | 视觉特征 | 来源事实（截断） | 风险标记 |
|---:|---|---|---|---|---|---|---|
| 1 | CVA-384 | 艺术史 | Team Sports | S02 | 文化符号、仪式性构图、社会叙事层次 | Organized recreational activities involving individuals. | 抽样 |
| 2 | CVA-491 | 哲学意识 | Regression, Psychology | S02 | 重复纹样与排列、行为轨迹与重复节奏 | A return to earlier, especially to infantile, patterns of thought or behavior, or stage of functioning, e.g.,… | 抽样+高风险：few_visual_features |
| 3 | CVA-450 | 地质矿物 | strontium titanate | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 抽样+高风险：placeholder_source_fact |
| 4 | CVA-330 | 艺术史 | Mainstreaming, Education | S02 | 文化符号、仪式性构图、社会叙事层次 | Most frequently refers to the integration of a physically or mentally disabled child into the regular class o… | 抽样 |
| 5 | CVA-320 | 艺术史 | Education, Nursing, Graduate | S02 | 文化符号、仪式性构图、社会叙事层次 | Those educational activities engaged in by holders of a bachelor's degree in nursing, which are primarily des… | 抽样 |
| 6 | CVA-317 | 艺术史 | Animal Technicians | S02 | 文化符号、仪式性构图、社会叙事层次 | Assistants to a veterinarian, biological or biomedical researcher, or other scientist who are engaged in the… | 抽样 |
| 7 | CVA-378 | 艺术史 | Law Enforcement | S02 | 文化符号、仪式性构图、社会叙事层次 | Organized efforts to insure obedience to the laws of a community. | 抽样 |
| 8 | CVA-306 | 艺术史 | Education, Special | S02 | 情绪色彩与心理张力、文化符号、仪式性构图、社会叙事层次 | Education of the individual who markedly deviates intellectually, physically, socially, or emotionally from t… | 抽样 |
| 9 | CVA-391 | 工业设计 | Book Industry | S02 | 制造结构、接缝与表面、制造接缝、结构层次、材料表面 | The aggregate enterprise of manufacturing and technically producing books. (From Random House Unabridged Dict… | 抽样 |
| 10 | CVA-381 | 艺术史 | Food Assistance | S02 | 文化符号、仪式性构图、社会叙事层次 | Food or financial assistance for food given to those in need. | 抽样 |
| 11 | CVA-420 | 工业设计 | Motion Pictures | S02 | 制造接缝、结构层次、材料表面 | The art, technique, or business of producing motion pictures for entertainment, propaganda, or instruction. | 抽样 |
| 12 | CVA-376 | 艺术史 | Youth Sports | S02 | 文化符号、仪式性构图、社会叙事层次 | SPORTS activities designed and/or organized for CHILDREN or YOUTH. | 抽样 |
| 13 | CVA-301 | 艺术史 | Criminal Law | S02 | 分叉结构、文化符号、仪式性构图、社会叙事层次 | A branch of law that defines criminal offenses, regulates the apprehension, charging and trial of suspected p… | 抽样 |
| 14 | CVA-480 | 哲学意识 | Philosophy, Dental | S02 | 抽象概念与观念空间、抽象概念、象征性几何、观念空间 | The underlying rationale or theoretical basis for the principles of DENTISTRY. | 抽样 |
| 15 | CVA-329 | 艺术史 | United States Food and Drug Administration | S02 | 文化符号、仪式性构图、社会叙事层次 | An agency of the PUBLIC HEALTH SERVICE concerned with the overall planning, promoting, and administering of p… | 抽样 |
| 16 | CVA-481 | 哲学意识 | Philosophy, Medical | S02 | 抽象概念与观念空间、抽象概念、象征性几何、观念空间 | The underlying rationale or theoretical basis for the principles of MEDICINE. | 抽样 |
| 17 | CVA-470 | 哲学意识 | Ethics, Medical | S02 | 伦理张力与象征性构图、抽象概念、象征性几何、观念空间 | The principles of professional conduct concerning the rights and duties of the physician, relations with pati… | 抽样 |
| 18 | CVA-434 | 植物形态 | Power Plants | S02 | 制造接缝、结构层次、材料表面 | Units that convert some other form of energy into electrical energy. | 抽样+高风险：heuristic_keyword_domain |
| 19 | CVA-483 | 哲学意识 | Ethics, Institutional | S02 | 伦理张力与象征性构图、抽象概念、象征性几何、观念空间 | The moral and ethical obligations or responsibilities of institutions. | 抽样 |
| 20 | CVA-346 | 艺术史 | Teacher Training | S02 | 文化符号、仪式性构图、社会叙事层次 | A curriculum-centered process of equipping individuals with professional knowledge and skills required to bec… | 抽样 |
| 21 | CVA-313 | 世界神话 | Freedom of Religion | S02 | 观念符号与信仰空间、文化符号、仪式性构图、社会叙事层次 | The right to practice, worship, observe, and teach one's beliefs without external constraints. | 高风险：heuristic_keyword_domain |
| 22 | CVA-379 | 植物形态 | Power Plant Operators | S02 | 文化符号、仪式性构图、社会叙事层次 | Operators of industrial equipment to generate electrical power. | 高风险：heuristic_keyword_domain |
| 23 | CVA-387 | 植物形态 | Edible Films | S02 | 包装结构、折痕与接缝、制造接缝、结构层次、材料表面 | Packaging materials that can be directly consumed. They provide barrier and protection, while enhancing quali… | 高风险：heuristic_keyword_domain |
| 24 | CVA-394 | 工业设计 | Food Dispensers, Automatic | S02 | 机械结构、接缝与金属高光、制造接缝、结构层次、材料表面 | Mechanical food dispensing machines. | 高风险：sparse_source_fact |
| 25 | CVA-399 | 植物形态 | Plant Breeding | S02 | 制造接缝、结构层次、材料表面 | The purposeful manipulation of plant species with the goal of creating desired genotypes and phenotypes, usin… | 高风险：heuristic_keyword_domain |
| 26 | CVA-433 | 材料科学 | Multifunctional Nanoparticles | S02 | 制造接缝、结构层次、材料表面 | Nanoparticles that are engineered to have two or more physical properties. | 高风险：heuristic_keyword_domain |
| 27 | CVA-441 | 地质矿物 | iron oxide | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact, heuristic_keyword_domain |
| 28 | CVA-442 | 地质矿物 | kaolinite | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 29 | CVA-443 | 地质矿物 | lead | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 30 | CVA-444 | 地质矿物 | lithium carbonate | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 31 | CVA-445 | 地质矿物 | mica | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 32 | CVA-446 | 地质矿物 | molybdenum | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 33 | CVA-447 | 地质矿物 | nickel | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 34 | CVA-448 | 地质矿物 | rhodium | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 35 | CVA-449 | 地质矿物 | silicon | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 36 | CVA-451 | 地质矿物 | talc | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 37 | CVA-452 | 地质矿物 | tin | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 38 | CVA-453 | 地质矿物 | titanium | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 39 | CVA-454 | 地质矿物 | zinc | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 40 | CVA-455 | 地质矿物 | zinc oxide | S04 | 材料截面、层叠结构、表面反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 41 | CVA-456 | 珠宝金工 | pyrite | S04 | 切面高光、镶嵌边界、金属反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 42 | CVA-457 | 珠宝金工 | spinel | S04 | 切面高光、镶嵌边界、金属反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 43 | CVA-458 | 珠宝金工 | topaz | S04 | 切面高光、镶嵌边界、金属反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 44 | CVA-459 | 珠宝金工 | tourmaline | S04 | 切面高光、镶嵌边界、金属反射 | Public CKU record identifies this material/compound; no definition text is present in this row. | 高风险：placeholder_source_fact |
| 45 | CVA-460 | 地质矿物 | Quebec | S02 | 地理地貌与空间层次、河道曲线与流域层次 | A province of eastern Canada. Its capital is Quebec. The region belonged to France from 1627 to 1763 when it… | 高风险：few_visual_features |
| 46 | CVA-484 | 世界神话 | Religion and Sex | S02 | 观念符号与信仰空间、抽象概念、象征性几何、观念空间 | The interrelationship of religion and sexual practices and beliefs. | 高风险：heuristic_keyword_domain |
| 47 | CVA-487 | 哲学意识 | Identification, Psychological | S02 | 重复纹样与排列、行为轨迹与重复节奏 | A process by which an individual unconsciously endeavors to pattern himself after another. This process is al… | 高风险：few_visual_features |
| 48 | CVA-488 | 哲学意识 | Vision Disparity | S02 | 光学透镜与膜层、层状感光界面 | The difference between two images on the retina when looking at a visual stimulus. This occurs since the two… | 高风险：few_visual_features |
| 49 | CVA-489 | 哲学意识 | Psychology, Developmental | S02 | 情绪色彩与心理张力、行为轨迹与重复节奏 | Field of study concerned with age-related changes in BEHAVIOR that occur in human beings over the course of l… | 高风险：few_visual_features |
| 50 | CVA-490 | 哲学意识 | Dissociative Identity Disorder | S02 | 重复纹样与排列、行为轨迹与重复节奏 | A dissociative disorder in which the individual adopts two or more distinct personalities. Each personality i… | 高风险：few_visual_features |
| 51 | CVA-492 | 哲学意识 | Homing Behavior | S02 | 重复纹样与排列、行为轨迹与重复节奏 | Instinctual patterns of activity related to a specific area including ability of certain animals to return to… | 高风险：few_visual_features |
| 52 | CVA-493 | 哲学意识 | Psychology, Medical | S02 | 分叉结构、行为轨迹与重复节奏 | A branch of psychology in which there is collaboration between psychologists and physicians in the management… | 高风险：few_visual_features |
| 53 | CVA-494 | 哲学意识 | Child Behavior Disorders | S02 | 重复纹样与排列、行为轨迹与重复节奏 | Disturbances considered to be pathological based on age and stage appropriateness, e.g., conduct disturbances… | 高风险：few_visual_features |
| 54 | CVA-495 | 哲学意识 | Handling, Psychological | S02 | 行为轨迹与重复节奏、张力线与压迫空间 | Physical manipulation of animals and humans to induce a behavioral or other psychological reaction. In experi… | 高风险：few_visual_features |
| 55 | CVA-496 | 哲学意识 | Dialectical Behavior Therapy | S02 | 行为轨迹与重复节奏、意识空间与内省氛围 | A flexible, stage-based therapy that combines principles of behavior therapy, cognitive behavior therapy, and… | 高风险：few_visual_features |
| 56 | CVA-497 | 哲学意识 | Histrionic Personality Disorder | S02 | 情绪色彩与心理张力、行为轨迹与重复节奏 | A personality disorder characterized by overly reactive and intensely expressed or overly dramatic behavior,… | 高风险：few_visual_features |
| 57 | CVA-498 | 哲学意识 | Taste Perception | S02 | 晶粒与粉末表面、感知界面与注意力焦点 | The process by which the nature and meaning of gustatory stimuli are recognized and interpreted by the brain.… | 高风险：few_visual_features |
| 58 | CVA-499 | 哲学意识 | Health Risk Behaviors | S02 | 重复纹样与排列、行为轨迹与重复节奏 | Pattern of behavior which predisposes certain individuals to increased risk for contracting disease or sustai… | 高风险：few_visual_features |
| 59 | CVA-500 | 哲学意识 | Appetitive Behavior | S02 | 重复纹样与排列、行为轨迹与重复节奏 | Animal searching behavior. The variable introductory phase of an instinctive behavior pattern or sequence, e.… | 高风险：few_visual_features |

## 高风险规则

- `sparse_source_fact`（1 条）：source_fact 去空白后少于 40 字符，事实锚点过短
- `placeholder_source_fact`（19 条）：source_fact 是占位说明（记录无定义/摘要/描述正文），不是真实事实锚点
- `few_visual_features`（15 条）：visual_features 少于 3 个，视觉推演特征不足
- `few_dimension_tags`（0 条）：dimension_tags 少于 2 个
- `duplicate_source_name`（0 条）：同 wave 内 source_name_en 规范化后重复
- `source_not_accessible_or_missing`（0 条）：source_ids 含缺失或非 accessible 的 Source
- `heuristic_keyword_domain`（8 条）：视觉域由标题关键词规则分配，容易误配（如 Power Plants → 植物形态）

## 人工确认结果

- 该 wave 整批 200 条映射已由人工批次 `BATCH-5089a71f248e3190` 接受并晋升。
- 人工审核覆盖并集 59 条（实际采样率 0.2950）；未逐条全量复核，也不将本清单等同于逐条人工审核记录。
- 原始候选文件继续保持 `pending_review` / `not_formal_asset=true` 历史标记；正式映射与完整资产保存在独立层。
- 升级字段（research/domain/usage 等）仍标注 `not_human_reviewed`。
