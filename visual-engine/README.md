# 全域视觉资产研究与生成引擎 V1.0

Round 1: 资产规范与 SQLite 底座。仅使用 Python 3 标准库。

运行：`cd visual-engine && python -m unittest discover -s tests -v`
构建：`python build.py`，生成 build/assets.sqlite。
数据：assets/*.json；原始数据为唯一事实来源。首批样本用于验证，不代表已完成万条资产。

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

This produces source/data ZIPs, SQLite v2, `DATA_MANIFEST.json`, `RELEASE_INFO.json` and `SHA256SUMS.txt`. The package is explicitly `PARTIAL`; it excludes build/cache/venv and refuses secret-like content. The `dist/` package and Actions run `52825959007` (commit `557bcfff2feb5fc87533d7104f547ebfe2fb28b6`) passed 288 tests and clean ZIP checks; see `docs/RELEASE_NOTES.md`, `docs/TEST_REPORT.md` and `docs/KNOWN_LIMITATIONS.md`.

## SQLite v2 index and research queue

```bash
python database_v2.py --build --output build/visual-v2.sqlite
python database_v2.py --output build/visual-v2.sqlite --search 引力透镜 --limit 5
python database_v2.py --output build/visual-v2.sqlite --stats
python research_queue.py
```

The v2 index stores 63 legacy assets as `is_formal=0`, 6 Sources, 36 dimensions and 20/60 taxonomy nodes. It uses FTS5 trigram when available and falls back to substring search for short Chinese queries; it is not semantic search. The research queue reports 18 uncovered taxonomy categories as queued targets, not assets. Actions run `52823875756` passed 286 tests and clean-artifact verification. See `docs/DATABASE.md` and `docs/RESEARCH_QUEUE.md`.

## CKU knowledge layer (public/private split)

The project now imports CKU as a separate **knowledge layer**. The public dataset is self-contained at `data/cku-public/`:

```bash
python cku_import.py build-public --dataset data/cku-public --out-sqlite build/cku-public.sqlite
python visual_cli.py knowledge stats
python visual_cli.py knowledge search Bacteria --limit 5
```

It contains 7,232 source-linked knowledge assets and 1,090 relations from public/CC sources, covering 12 CKU domains. It contains **zero S01 TermOnline rows** and **zero visual mappings**. The full 36,779-record CKU index with S01 must remain in a private workspace (`工作2区/cku-private/`), never in this public repo. Knowledge assets are not counted as visual assets.

The public subset is self-contained and can rebuild its SQLite without the 94 MB original ZIP. The 100-candidate visual queue (12 curated + 88 auto) was explicitly reviewed by human reviewer `user` in batch `BATCH-d451ef2162f7791a` and promoted to 100 formal visual assets in `data/cku-public/visual_assets.jsonl` (`quality_status=researched`, `review_status=human_accepted`). Original candidate files retain their candidate/non-formal markers.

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

`research/sources.json` is the formal Source registry; it contains five directly accessed sources and one access-failed record. The current research batch links 12 references across research cards/notes; this does not add formal Asset `source_refs`. `source_registry.py` checks schema/IDs/reference integrity and `asset_quality.py` checks evidence/status consistency. They do not authenticate reviewers or independently verify facts. Details: [`docs/RESEARCH_WORKFLOW.md`](docs/RESEARCH_WORKFLOW.md). The gate passed 250 tests in Actions run `52814114214`; research batch 001 passed 254 tests in Actions run `52815971646`, and its artifact passed clean extraction/source-link checks.
