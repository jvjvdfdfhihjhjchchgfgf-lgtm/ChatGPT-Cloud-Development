# 全域视觉资产研究与生成引擎 V1.0

Round 1: 资产规范与 SQLite 底座。仅使用 Python 3 标准库。

运行：`cd visual-engine && python -m unittest discover -s tests -v`
构建：`python build.py`，生成 build/assets.sqlite。
数据：assets/*.json；原始数据为唯一事实来源。首批样本用于验证，不代表已完成万条资产。

## 当前状态（2026-12-31）：PARTIAL

**完整视觉资产 1,063 / 10,000，尚差 8,937 条；1,000 里程碑已达成（含 63 条 legacy 迁移）。** 发布状态保持 `PARTIAL`，不得称为最终 V1.0。以下数量以 `python3 visual_cli.py status`、`python3 complete_assets.py audit`、`python3 candidate_pipeline.py` 为准。

| 层 | 数量 | 计入 10,000？ | 说明 |
|---|---:|---|---|
| 完整视觉资产 `complete_asset` | 1,063 | 是 | 1,000 条映射升级 + 63 条 legacy 迁移，严格 `Asset` v1，schema 1,063/1,063，20/20 视觉域 |
| 映射层 `visual_mapping` | 1,000 | 否 | 5 个人工审核批次共 1,000 条（400 full_review + 600 抽样风险接受）；`data/cku-public/visual_assets.jsonl` |
| legacy 迁移层 `legacy_migrated` | 63 | 否 | `data/legacy-migration/legacy_assets_v1.jsonl`，规则派生、`quality_status=candidate`、未人工审核 |
| legacy 种子 `legacy_seed` | 63 | 否 | `is_formal=0`，未迁移 |
| 研究卡 `research_atom` | 12 | 否 | 来源研究记录 |
| CKU 公开知识资产 | 7,232 | 否 | 知识层，0 条 S01 |
| 待审自动候选 | 0 | 否 | 原 600 条 wave2/wave3 已由真实人工批次接受并晋升；原始候选文件保留 `pending_review` / `not_formal_asset=true` 历史标记 |

- **人工审核边界**：1,000 条完整资产仅声明映射层字段有人工接受记录（`review_scope="visual_mapping"`，5 个批次 manifest 校验通过）；升级字段（research/domain/usage/combination 等）为规则派生，`enrichment_review_status="not_human_reviewed"`，人工审核 0 条。新增两批为抽样风险接受：`BATCH-b782f1884794144f`（external_wave2 400 条，抽样并集 41，采样率 0.1025）与 `BATCH-5089a71f248e3190`（cku_wave3 200 条，抽样并集 59，采样率 0.295）；用户明确接受 CKU wave3 规则近似域与 19 条占位 source_fact 风险，无拒绝项。
- **Research 字段**：1,000 条均有 `fact`（959 条公开定义 + 41 条仅有标识无定义）；`mechanism` 全部留空并标注 `not_documented_in_selected_public_metadata`（0 条编造）；视觉特征全部标注 `design_derivation`。
- **Research 来源**：`research/sources.json` 共 12 条 Source（11 accessible、1 access_failed），0 悬空引用。
- **六引擎闭环**：`six_engine_trial.py` 在 1,063 条完整资产上跑通 Research → Asset → Dimension → Concept → Director → Evaluation 结构试验，全部检查通过（`data/complete-assets/six_engine_trial.json`）；维度兼容/冲突规则可执行、概念机制有解释、导演方案有完整/短版/高阶三档与变量表、评估为 20 项确定性结构检查（拒绝图像评估）；这是结构/可追溯性检查，不是人工、事实或审美验收。
- **扩量流水线**：`candidate_pipeline.py` 报告 1,063 条完整资产（1,000 映射升级 + 63 legacy 迁移）、0 条待审候选；原 wave2/wave3 两个审核请求均为 `accepted_and_promoted`。晋升后仍有仿生学（9）、地质矿物（27）、植物形态（14）、珠宝金工（9）、世界神话（9）、电影摄影（10）6 个视觉域低于每域 50 条，需要新的许可兼容公开来源；10,000 目标尚差 8,937 条。
- 详细说明见 [`docs/SIX_ENGINE_LOOP.md`](docs/SIX_ENGINE_LOOP.md)、[`docs/ACCEPTANCE_REPORT.md`](docs/ACCEPTANCE_REPORT.md)、[`docs/ASSET_COVERAGE_REPORT.md`](docs/ASSET_COVERAGE_REPORT.md)、[`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md)。

## Round 4: catalog and director sketches
From visual-engine/:
```bash
python director.py --query 引力透镜
python director.py --domain 珠宝金工 --sourced
python director.py --compose D01_1 D12_2
```
Lookup is case-insensitive substring matching, not an embedding model. The sourced filter means a note exists, not that an asset has passed review. Composition requires two different domains and returns a deterministic sketch with input provenance, not a finished prompt or verified scientific result. Review the source notes and boundaries before use.

## Round 5: prompt compiler
```bash
python compiler.py D01_1 D12_2 --profile poster
python compiler.py D01_1 D12_2 --profile concept
python compiler.py D01_1 D12_2 --profile product
```
Outputs JSON with prompt, sections, provenance and structural checks. Profiles are deterministic templates, not a model or aesthetic scoring system. Different domains are required. Source notes do not imply review.

## Round 6: role-aware composition
```bash
python role_composer.py --role subject=D01_1 --role material=D12_2
```
Roles: subject, structure, material, space, lighting. Subject and at least one other role are required; use distinct assets spanning at least two domains. Output includes role provenance and structural checks. Missing source notes are reported, not silently treated as verified. No aesthetic score or image generation is performed.

## Round 7: evidence review
```bash
python review.py --role subject=D01_1 --role material=D12_2
```
Reports per-role documentation coverage, not scientific verification or aesthetic quality. Missing notes are flagged. Manual review remains necessary for visual conflicts and originality.

## Schema v1 models (new, additive)

Strict formal models for assets, sources, dimensions, concepts, director plans, evaluation results and tasks are defined in `domain_schema.py`; field definitions and compatibility limits are in [`docs/DATA_MODEL.md`](docs/DATA_MODEL.md). These models do not silently promote legacy seed JSON: incomplete legacy records remain in their current format until an explicit reviewed migration is built.

```python
from domain_schema import Asset
formal_asset = Asset.from_dict(asset_payload)
json_object = formal_asset.to_dict()
```

Validate with `python -m unittest discover -s tests -p 'test_domain_schema.py' -v`. The schemas are additive; existing engines and SQLite have not all migrated to them yet.

## Legacy migration preflight (read-only)

```bash
python migration_preflight.py
python migration_preflight.py --output docs/MIGRATION_PREFLIGHT.json
```

The report identifies safe draft mappings, missing formal fields, duplicate-name candidates and source-note links. It does not modify source records or database. `--strict` exits with code 2 while any record fails formal Asset v1 validation. See [`docs/MIGRATION_PREFLIGHT.md`](docs/MIGRATION_PREFLIGHT.md) and the per-record JSON report.

## 36-dimension engine (deterministic lexical matching)

`research/dimensions.json` defines 36 stable dimensions. `python dimension_registry.py` lists the registry; `python dimension_engine.py --brief "..."` reports literal cue matches and unknown dimensions without filling values; `--subject ... --dimension ...` compares asset feature strings. `python dimension_delivery.py --subject CX009 --dimension form --count 3` passes lexical candidates into existing role compilation. Its role map is heuristic. This is deterministic lexical matching, not semantic understanding. See [`docs/DIMENSION_ENGINE.md`](docs/DIMENSION_ENGINE.md).

## Typed concept, director and evaluation adapter

`typed_delivery.py` converts the existing deterministic creative brief flow into strict `Concept`, `DirectorPlan` and `EvaluationResult` records:

```bash
python typed_delivery.py examples/creative-delivery.json --created-at 2026-12-30T19:00:00Z
```

Concept IDs are derived from the canonical brief/role hash, selected asset IDs and research links remain in provenance, and all 36 dimensions preserve explicit unknowns. Evaluation is limited to five deterministic text/structure checks; it is not aesthetic or image-quality scoring. Actions run `52820836794` passed 264 tests; its artifact clean-extraction checks also passed. See [`docs/TYPED_DELIVERY.md`](docs/TYPED_DELIVERY.md), [`docs/CONCEPT_ENGINE.md`](docs/CONCEPT_ENGINE.md), [`docs/DIRECTOR_ENGINE.md`](docs/DIRECTOR_ENGINE.md), [`docs/EVALUATION_ENGINE.md`](docs/EVALUATION_ENGINE.md).

## Unified CLI, local UI and resumable tasks

```bash
python visual_cli.py init
python visual_cli.py status
python visual_cli.py search --query 珐琅 --limit 5
python visual_cli.py dimensions
python visual_cli.py task create --asset-id CX001 --db build/tasks.sqlite
python visual_cli.py task list --db build/tasks.sqlite
python studio.py --port 8765
```

`task_store.py` persists tasks and per-item checkpoints in SQLite; `run`/`resume` continue from the last committed item after a process interruption. It does not start a daemon. The current CLI task handler is read-only asset auditing. The local UI is loopback-only and currently exposes status, search/detail, brief decomposition and deterministic composition, not a full editor or public deployment.

Actions run `52822572147` passed 278 tests; its downloaded artifact clean-extraction/CLI/task/UI smokes also passed. See `docs/CLI_GUIDE.md`, `docs/BATCH_TASKS.md`, `docs/WEB_UI_GUIDE.md`.

## Pre-release packaging

```bash
python release_package.py --out dist
```

This produces source/data ZIPs, SQLite v2, `DATA_MANIFEST.json`, `RELEASE_INFO.json` and `SHA256SUMS.txt`. The package is explicitly `PARTIAL`; it excludes build/cache/venv and refuses secret-like content. `RELEASE_INFO.json` / `DATA_MANIFEST.json` report complete/mapping layer counts, 12 sources and remaining 9,000. The committed `dist/` artifacts were rebuilt at commit `eddb602...` / Actions run `52938458083` and verified (`SHA256SUMS.txt` OK, repo-external clean-extract 339 tests OK); hashes and artifact evidence are recorded in `docs/RELEASE_NOTES.md` and `docs/TEST_REPORT.md`. See also `docs/KNOWN_LIMITATIONS.md`.

## SQLite v2 index and research queue

```bash
python database_v2.py --build --output build/visual-v2.sqlite
python database_v2.py --output build/visual-v2.sqlite --search 引力透镜 --limit 5
python database_v2.py --output build/visual-v2.sqlite --stats
python research_queue.py
```

The v2 index stores 63 legacy assets as `is_formal=0`, 12 Sources, 36 dimensions, 20/60 taxonomy nodes, 1,000 mapping-layer `formal_visual_assets` and 1,000 `complete_assets` with FTS. It uses FTS5 trigram when available and falls back to substring search for short Chinese queries; it is not semantic search. The research queue reports 18 uncovered taxonomy categories as queued targets, not assets. See `docs/DATABASE.md` and `docs/RESEARCH_QUEUE.md`.

## CKU knowledge layer (public/private split)

The project now imports CKU as a separate **knowledge layer**. The public dataset is self-contained at `data/cku-public/`:

```bash
python cku_import.py build-public --dataset data/cku-public --out-sqlite build/cku-public.sqlite
python visual_cli.py knowledge stats
python visual_cli.py knowledge search Bacteria --limit 5
```

It contains 7,232 source-linked knowledge assets and 1,090 relations from public/CC sources, covering 12 CKU domains. It contains **zero S01 TermOnline rows** and **zero visual mappings**. The full 36,779-record CKU index with S01 must remain in a private workspace (`工作2区/cku-private/`), never in this public repo. Knowledge assets are not counted as visual assets.

The public subset is self-contained and can rebuild its SQLite without the 94 MB original ZIP. Five human batches promoted 1,000 visual mappings (500 CKU public + 500 external public) in `data/cku-public/visual_assets.jsonl` (`quality_status=researched`, `review_status=human_accepted`): three full_review batches (`BATCH-d451ef2162f7791a` 100, `BATCH-ae1a145e0812bd2b` 200, `BATCH-134af71b2e420565` 100) plus two accepted-risk sampled batches (`BATCH-b782f1884794144f` external_wave2 400, 41 sampled; `BATCH-5089a71f248e3190` cku_wave3 200, 59 sampled). Those 1,000 mappings are upgraded to the 1,000 complete Asset v1 records in `data/complete-assets/visual_assets_v1.jsonl`; mapping-level acceptance covers batch manifest fields only, not enrichment fields. Original candidate files retain their candidate/non-formal markers (`pending_review` / `not_formal_asset=true`) as historical source records. The CKU wave3 batch's rule-approximate visual domains and 19 S04 placeholder source facts were explicitly accepted as risks by the human reviewer.

```bash
python cku_visual.py stats
python cku_visual.py validate --db build/cku-public.sqlite
python cku_visual_review.py audit --db build/cku-public.sqlite --output data/cku-public/visual_review_report.json
python cku_visual_review.py promotable
python cku_visual_batch.py list
python cku_visual_promote.py run --db build/cku-public.sqlite --out build/visual-assets.sqlite --dry-run
```

Auto candidates remain pending review; `promotable` only lists explicit human `accept` decisions. No candidate is auto-promoted to a formal asset.

Actions run `52846592152` passed 298 tests/artifact `18281025370` for the 100-candidate review queue. See `docs/CKU_INTEGRATION.md` and `docs/CKU_VISUAL_REVIEW.md`.

## Source registry and asset evidence gate

`research/sources.json` is the formal Source registry; it contains 12 records (11 accessible, 1 access_failed: Met HTTP 429). `source_registry.py` checks schema/IDs/reference integrity, `asset_quality.py` checks evidence/status consistency, and `research_audit.py` audits the complete-asset layer (1,000/1,000 source refs resolvable, 0 unknown dimension tags, mechanism 0). They do not authenticate reviewers or independently verify facts. Details: [`docs/RESEARCH_WORKFLOW.md`](docs/RESEARCH_WORKFLOW.md).

## Complete asset layer and six-engine loop

```bash
python complete_assets.py verify-baseline
python complete_assets.py audit
python asset_catalog.py stats
python asset_catalog.py search Biomineralization --layer complete_asset
python six_engine_trial.py
python candidate_pipeline.py
python candidate_review_packet.py
python visual_cli.py status
python visual_cli.py validate --require-formal
python visual_cli.py search --query Biomineralization --layer complete_asset --limit 5
python visual_cli.py show VA-CVA-001 --layer complete_asset
```

- `complete_assets.py` freezes mapping inputs by SHA-256 (`data/complete-assets/mapping_baseline.json`, ID `MAPBASE-47b94910be6a7389`, version 2 superseding `MAPBASE-569245aa52b19285`), upgrades 1,000 human-accepted mappings into strict `Asset` v1 records, and audits the result. `domain_schema.Asset` remains the single core model with optional validated `research`/`review` objects.
- `asset_catalog.py` exposes four separate layers: `complete_asset` (1,063), `legacy_seed` (63), `research_atom` (12), `visual_mapping` (1,000). Only `complete_asset` counts toward 10,000.
- `six_engine_trial.py` runs the closed loop on `VA-CVA-001` (`Biomineralization`) with 3 concepts; 10 structural checks pass, 29/36 dimensions stay explicitly unknown, mechanism stays empty. Score 1.0 means deterministic text/structure checks only.
- `candidate_pipeline.py` reports 1,000 raw candidate records (600 wave2/wave3 plus the original 400) all promoted, 0 pending; both review requests resolve to `accepted_and_promoted` from verified human batches. `candidate_review_packet.py` keeps deterministic 10% sample + high-risk review sheets and resolution metadata in `data/expansion/review_packets/` (external union 41, CKU union 59; human_accepted 400/200). Details: [`docs/SIX_ENGINE_LOOP.md`](docs/SIX_ENGINE_LOOP.md), [`docs/CKU_EXPANSION.md`](docs/CKU_EXPANSION.md).
