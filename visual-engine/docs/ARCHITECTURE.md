# 架构

## 数据流

```text
legacy assets JSON (63) ──> core.load_assets ──> asset_catalog(legacy_seed)
                                      │
research/*.json (12) ──> source_registry / research_audit / asset_catalog(research_atom)
                                      │
CKU public knowledge (7,232) ──> cku_import / knowledge index            [知识层，不计视觉资产]
                                      │
human-accepted visual mappings (1,000, 5 batches: 3 full_review + 2 sampled risk-based)
        │  mapping_baseline.json (SHA-256 freeze, MAPBASE-47b94910be6a7389 v2)
        ▼
complete_assets.py build ──> complete Asset v1 (1,000, strict domain_schema.Asset)
        │                         │
        │                         ├─> asset_catalog(complete_asset)
        │                         ├─> asset_engine/director/concept_search
        │                         ├─> dimension_engine ──> typed_delivery (Concept/DirectorPlan/Evaluation)
        │                         ├─> database_v2 complete_assets + FTS
        │                         └─> six_engine_trial.py
        │
raw wave candidates (external wave2 400 + CKU wave3 200, historical pending_review markers)
        └─> candidate_pipeline.py (verified human batches -> accepted_and_promoted; 0 pending)
              └─> candidate_review_packet.py (sample + high-risk sheets with batch resolution)

local entries: visual_cli.py / studio.py / release_package.py
```

## 模块边界

- `domain_schema.py`：严格 schema v1；`Asset` 新增可选 `research`/`review` 子对象，仍是唯一核心资产模型。
- `complete_assets.py`：基线冻结、映射升级、完整资产层构建/审计/校验；只写 `data/complete-assets/`，不修改原始映射层。
- `asset_catalog.py`：只读统一目录，适配 `complete_asset` / `legacy_seed` / `research_atom` / `visual_mapping`；保留各自证据语义与分层计数。
- `asset_engine.py`、`director.py`、`concept_search.py`、`creative_delivery.py`、`typed_delivery.py`：确定性检索、角色组合与严格 typed 记录；支持 `layer="complete_asset"`。
- `dimension_engine.py`、`dimension_registry.py`：36 维词汇拆解、显式 unknown、资产特征证据。
- `research_audit.py`、`source_registry.py`、`asset_quality.py`：来源引用与 legacy 迁移门；完整资产层单独审计。
- `database_v2.py`：多表 SQLite 索引；含 legacy `assets`、映射层 `formal_visual_assets` 与 `complete_assets` + FTS，计数分开。
- `candidate_pipeline.py`：对原始 wave2/wave3 候选做结构/来源/历史标记校验，依据已验证人工批次解析审核请求与晋升状态（当前 0 待审）；不自行创建人工决定或晋升。
- `candidate_review_packet.py`：对两个 wave 生成确定性 10% 抽样 + 高风险全量清单（Markdown/JSON），并从已验证批次派生解析状态；不自行写入接受或晋升。
- `six_engine_trial.py`：在完整资产层上运行 Research→Asset→Dimension→Concept→Director→Evaluation 结构试验。
- `visual_cli.py`、`studio.py`：统一 CLI 与 loopback 只读工作台，按层检索/展示。
- `release_package.py`：生成明确标注 PARTIAL 的源码/数据包、SQLite、manifest 与 SHA-256；排除 build/cache/dist。

## 非目标/边界

没有微服务、云依赖、付费模型 API 或公网部署。语义理解、原创性、审美、事实审核和人工接受都必须有具体证据；词汇匹配、规则派生、候选流水线与结构试验不能替代真实人工审核。10,000 完整视觉资产目标未达成，发布状态保持 PARTIAL。
