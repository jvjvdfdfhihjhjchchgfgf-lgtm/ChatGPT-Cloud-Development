# 接续指南
项目：全域视觉资产研究与生成引擎 V1.0。
仅在当前仓库开发；公开仓库禁止密钥、密码、私人资料。无付费 API，不部署网站。
先读根目录 PROJECT_STATE.md、本文件、README.md 和最近提交及 Actions 结果。
Round 1：Python 标准库、JSON 资产规范、SQLite 构建与检索、单元测试和构建工作流。种子仅 3 条，非完整资产库。
下一步：确认 Visual engine 工作流成功；若失败先修复。然后 Round 2 建立 20 领域分类树与首批经验证资产。不得把机械排列冒充研究资产。
后续：扩充资产、跨域组合、概念生成、导演编译、质量评估、本地界面、集成测试。
构建产物为限时 Actions Artifact；源码和原始数据以 Git 提交为准。每轮更新本文件和根目录状态。

Round 2 initial batch: 20 domain registry, 40 unverified research seeds, research standard and taxonomy tests. This is a flat registry, not yet a full taxonomy tree or verified research. Next: verify CI, add hierarchical categories and sourced records before scaling.

Hierarchy added: research/taxonomy.json contains 60 category nodes. Next verify CI, assign seeds to categories and add source-backed research. Round 2 is incomplete until reviewed assets are available.

Source notes added for D01_1 and D12_2, with source, fact, creative translation and limits. Next: expand source-backed records and map all seeds to categories; verify CI before scaling.

Latest CI 52781221469 passed 6 tests; artifact 18252484330 inspected. Next: map 43 seeds to categories, expand sourced research; 2 source notes only. No 1,000-record milestone yet.

Round 3: all 43 assets mapped to primary categories; source notes now cover 3 distinct concepts (4 asset references, including duplicate Möbius seed). CI 52781919337 passed 8 tests; artifact 18253717546 downloaded and inspected. Next: expand sourced concepts, integrate category/source lookup and cross-domain composition with provenance; test before scaling.

Round 4: director.py provides catalog lookup and deterministic cross-domain sketches with provenance. Run python director.py --help. CI 52782652715 passed 12 tests; artifact 18253543518 inspected. Documentation CI 52782729376 passed. Next: richer composition rules, visual language compiler, quality evaluation and source-backed research. Source notes do not imply review; sketches are not finished prompts.

Round 5: compiler.py compiles two different-domain assets into a structured visual prompt, with poster/concept/product profiles and provenance. Structural checks are not aesthetic evaluation. CI run 52783193694 pending verification. Next: inspect CI and artifact, then add richer role-aware composition and source-backed research.

Round 5 verification: CI 52783193694 completed successfully, 16 tests passed. Artifact 18253488644 downloaded and both ZIP integrity checks passed; outer SHA256 d9bcf8a624532f8f49172f30c8ffcb18af158ecb6bc5dc114d85e79ac7680884. Expires 2027-01-06 15:41:12 UTC. Next: role-aware composition, source-backed research and deeper evaluation. No deployment.

Round 6: role_composer.py supports explicit role assignments and provenance checks; see README. Seven new tests; CI pending. Next verify CI and artifact, then expand source-backed research and evaluate creative quality separately from structural validity.

Round 6 verification: CI 52784350705 succeeded; 23 tests passed. Artifact 18253929320 downloaded; outer and inner ZIP integrity passed. Outer SHA256 d2f332725eeab1e354b166804982744d730467874f83d84f389565b9758a0bde matches GitHub digest. Expires 2027-01-06 15:47:39 UTC. No deployment. Next: source-backed research and creative-quality evaluation; role composition is deterministic and not aesthetic validation.

Round 7: review.py reports evidence coverage by role, without claiming aesthetic quality. CI pending. Next verify artifact, then expand source-backed research and creative conflict rules.

Round 7 verification: CI 52785362283 succeeded; 27 tests passed. Artifact 18255955637 downloaded; outer and inner ZIP integrity passed, SHA256 eee1f48af9b97ca7fb964bb6c1fabe56a3b68f466c9ce3a4e004c7306a6a1f69 matches GitHub digest. Expires 2027-01-06 15:53:19 UTC. Next: source-backed research and conflict detection. No deployment.

Round 8: conflicts.py checks explicit dimension tags; six rules, seven tests. CI pending. No aesthetic validation or automatic inference. Next verify CI and artifact; expand source-backed research.

Round 8 verification: CI run 52785747849 build, tests, package and upload succeeded; 34 tests passed. Artifact 18255266670 downloaded; outer and inner ZIP integrity passed, outer SHA256 a3b719fbe754f2090c102ce659536b4e0c23e655723813310a43e6f8192a3d53 matches GitHub digest. Expires 2027-01-06 15:55:26 UTC. Next: integrate explicit conflict review into role composition and expand source-backed research; no deployment.

Round 9: constrained_composer.py integrates explicit role tags, conflict origins and non-destructive repair plans; five tests, CI pending. No automatic semantic inference or prompt rewriting. Next verify CI and artifact, expand sourced research.

Round 9 verification: CI 52786866802 test/build and packaging succeeded; 39 tests passed. Artifact 18255839008 downloaded; outer and inner ZIP integrity passed, SHA256 c0e23cccbc4ffb624e4135454f662c761a7ceea3f104e6cdc7cddbcd8f5872fc matches GitHub digest. Expires 2027-01-06 16:01:41 UTC. Next: source-backed research and executable repair proposals with explicit approval; no deployment.

## Rounds 10–14 batch (CI pending)
10: three source-documented research cards (two related lensing concepts and cloisonné); independent from seed assets, not human-verified.
11: non-destructive repair proposals with explicit approval; appends constraints, does not prove resolution.
12: research references attached to roles with provenance.
13: Markdown and JSON brief export and JSON request CLI.
14: research coverage audit and end-to-end tests and artifact workflow. Verify CI and artifact before declaring success. No deployment or paid APIs.

Rounds 10–14 verification: CI 52787999196 test/build, demo, packaging and upload succeeded; 49 tests passed. Artifact 18255444252 downloaded; outer and inner ZIP integrity passed, SHA256 8e93123eac054e0a6cbab10339be23947f5209ff0f9764aac43732ac5d3ec9af matches GitHub digest. Expires 2027-01-06 16:08:10 UTC. Research cards are source-documented, not independently reviewed; no deployment. Next batch: deepen research, role-aware generation and evaluation.

Rounds 15–19: see ROUND_15_19.md. Three additional research cards, atomic extraction, role composition, profiles and structural evaluation. CI pending; no independent source verification or aesthetic scoring.

Rounds 15–19 verification: run 52788517765; 57 tests passed; artifact 18254799268 downloaded, outer and inner ZIP integrity passed; SHA256 a4f1881685c45cddbdfbf836cfd924bcc6a37ed7e72f24a0c12b74bde526ba49 matches GitHub digest. Expires 2027-01-06 16:10:41 UTC. No deployment. Research links are not independently verified.

Rounds 20–24: see ROUND_20_24.md. Candidate selection is keyword-based, role rotation deterministic, template output retains provenance. CI pending. Next verify CI and artifact; then improve diversity and source review. No deployment or paid API.

Rounds 20–24 verification: CI 52789564199; 65 tests passed. Artifact 18257011263 downloaded; outer and inner ZIP integrity passed; SHA256 fd9b3b0d7e3e2d13d8352ef42bcced4130ba37769f2706e44c208b6d1c686166 matches GitHub digest. No deployment or paid API. Next: diversity-aware selection and research review.

Rounds 25–29: diversity selection, duplicate suppression, review metadata and evidence-gated production pipeline. See visual-engine/ROUND_25_29.md. CI pending; no deployment or paid API.

Rounds 25–29 verification: CI 52790129253 test/build and artifact upload succeeded; 74 tests passed. Artifact 18257426505 downloaded; outer and inner ZIP integrity passed; SHA256 84312acba0dd057b801f5957227ccbacb24b2e683bdac51addeca7a8990384b2 matches GitHub digest. Follow-up rejects explicitly rejected subjects; CI pending for this fix. No deployment or paid API.

Rounds 30–34: structured intent pipeline, constraints and end-to-end tests; see visual-engine/ROUND_30_34.md. CI pending. No deployment.

Rounds 35–39: goal-role mapping, decision ordering, diversity, exact constraint collision check and regression tests. See visual-engine/ROUND_35_39.md. CI pending.

## Rounds 40–44 verification
- Implementation commit 6d04b14f948dbe1503731d2fb86ded74e6324b35; CI 52792473797 success, 99 tests passed.
- Artifact 18256204934 downloaded; outer and inner ZIP integrity passed. SHA256 9f56555d54de114542a15017146509ebe09effb143f6c5753ae1b6786b226102 matches GitHub digest. Expires 2027-01-06 16:32:16 UTC.
- Weighted ranking, explicit-tag compatibility and path diagnostics are heuristic; no semantic or aesthetic validation. Ranking only reorders already selected candidates. No deployment or paid API.
- Next batch 45–49: broaden candidate pool, improve path diversity, compatibility-aware selection, quality diagnostics and regression tests.

## Rounds 45–49 verification
- Full research-card pool role search, explicit compatibility gate, weighted diversity and diagnostics implemented. See visual-engine/ROUND_45_49.md.
- First CI 52793882741 failed 2 of 109 tests due to incorrect pool-size assumptions. Fixed tests in 07e59cd63f30b2bd847cb71880abb1742d12316e; CI 52794005306 succeeded, 109 tests passed.
- Artifact 18257424909 downloaded; outer and inner ZIP integrity passed. SHA256 fa6258e9f262adfc9ae8347a2f101933505283aeb198f18cec66a7e8c669483b matches GitHub digest. Expires 2027-01-06 16:40:48 UTC.
- R005 has 5 eligible cross-domain cards; search covers research cards, not entire seed catalog. No semantic or aesthetic validation, deployment or paid API.
- Next batch 50–54: expand source-documented research coverage, improve role diversity and retrieval, integrate diagnostics into deliverable templates and regression.

## Rounds 50–54 verification
- Implementation 677865e1f42157811f91527e131dcb707c73522d; initial CI 52794714021 failed 1/116 tests (fixed catalog count assertion in a428f57925f95d50d44062d6ccbf0b52af701982).
- CI 52794814216 succeeded; artifact 18258889236 downloaded, outer and inner ZIP integrity passed. SHA256 499c444da2cb54b84b6d2ca0fa2364cd954d88beb64708124cde577064113b90 matches GitHub digest. Expires 2027-01-06 16:45:40 UTC.
- Research cards R007–R009 source-documented, not expert-reviewed. Retrieval is lexical, not semantic; diagnostics and ranking heuristic. No deployment or paid APIs.
- Next batch 55–59: improve retrieval eligibility and goal matching, role diversity, structured delivery and regression tests.

## Rounds 55–59 verification
- Implementation 6bab22022001a0e2e25e84f5565a16ebd7fe64e7; CI 52795786942 success, 121 tests passed.
- Artifact 18259761027 downloaded; outer and inner ZIP integrity passed. SHA256 918672b490eb15082aadda08980c3b31739d3822c1966cbebd7de0eebc40aec7 matches GitHub digest. Expires 2027-01-06 16:51:02 UTC.
- Eligibility filtering precedes lexical retrieval and cap; normalized goals deduplicated, matched fields and role/domain coverage reported. Coverage is descriptive, not semantic or aesthetic validation. No deployment or paid APIs.
- Next: improve role-aware goal matching, explicit diversity controls and reproducible delivery evaluation.

## Rounds 60–64
Implementation 544acb1c0279fc501c6ea9b8c4b82fddf80db954: role-goal lexical matching, optional role/domain caps, delivery audit and fingerprint. Follow-up 04a055c610fccd2abcae4b174508845c7246feef moves tests into discovery directory and adds CLI demo. CI 52798291506 queued at last check; verify before declaring success. Earlier run 52798164651 passed 121 tests but new tests were outside discovery; do not count as validated. See visual-engine/ROUND_60_64.md. No deployment or paid APIs. Next: verify CI and artifact, then improve role assignment and research quality.

## Rounds 65–69 verified
Commit 317197b18ee014c8f3f41f4e76d606af4302bdd4 adds role_policy lexical require/exclude gates, diagnostics, CLI and tests. CI 52798862714: test/build and demo steps passed, 137 tests; artifact 18261122685 SHA256 e2f9bc448de943c942a2c4d6ec718d1340a20233a96fbfd5e8ad683323dddd7f; outer and inner ZIP integrity checked. Prior round 64 CI 52798291506 passed 131 tests. No deployment or paid API. Next: richer evidence provenance and delivery evaluation; lexical rules are not semantic verification.

## Rounds 70–74 verification
- Structured review provenance and delivery audit implemented in 49d16e156bed5a1eeb16bdb48d4f76dd41e31344; initial CI 52799359552 failed in demo due to wrong request schema. Fixed in 4f17b76e57832fd71d8d8148740171dd8fd01b1e.
- CI 52799419870 success, 143 tests passed. Artifact 18260043134 downloaded; outer and inner ZIP integrity passed; SHA256 db1a31cfecb56141dcf71606ee2f1346c0359c37615653ca33899512e1d736a6 matches GitHub digest.
- Provenance is caller-declared; no authentication or factual verification. No deployment or paid APIs. Next: integrate evidence provenance into optional eligibility and delivery quality gates, with regression tests.

## Rounds 75–94: 20-round delivery cadence
- User requests one delivery per 20 rounds, no intermediate approval. Continue in batches of 20 when asked; no deployment, paid APIs or secrets.
- 75–79 provenance eligibility gate; 80–84 deterministic manifests and comparison; 85–89 quality policy; 90–94 JSON delivery bundle and CI smoke tests. See visual-engine/ROUND_75_94.md.
- Commits c7a2fc9442e844772630841667308f25c68df251, f75701c62842f86b4dd1f12637cca6a68aaeeef4, 521a48d4fc0daf4fe44b729a87001f5f97f3458c, 438cc714b9ed829923079e7418f6381980a14c5d. CI runs 52800013230, 52800092075, 52800156432, 52800236617 succeeded. Final CI 165 tests passed plus 4 smoke tests.
- Artifact 18259524682 visual-engine-round94 downloaded, outer and inner ZIP integrity passed; SHA256 8e9a09188afbb508a1d39a7d61858e2d38af3539d67866a8103cfdf949676de5 matches GitHub. Artifact is temporary; Git is durable source.
- Gate relies on caller-declared review records; no authentication or independent factual verification. Empty provenance cannot pass subject gate. Next: improve evidence provenance scope, gate diagnostics and reproducible batch delivery; continue 95–114.

## Rounds 95–114 verified
- Commits 4039c931e377214089f05462a275030cbacb02f7, c43f55fcc82b225e0a8bfa246902a1480a135ed5, e7050d6a11622aba93fbfd3aeb598de7e085cee3. CI 52800809043 and 52800968710 succeeded. Final: 179 tests passed, scoped batch smoke passed.
- Artifact 18260273655 downloaded; outer and inner ZIP integrity passed; SHA256 73166118ab4c83bd6d4f395ad6ced30791e7d1950a289da31e71c533b4f7966d matches GitHub.
- Scope matching is exact and caller-declared, not authentication or factual verification. Batch ZIPs use fixed metadata; empty example provenance intentionally fails. No deployment or paid APIs.
- Next batch 115–134: improve batch validation, failure reporting and reproducible delivery verification. Continue 20 rounds per user request.

## Core asset expansion and local studio
- Added 20 original design seeds CX001–CX020 across 20 domains, taxonomy mapping and seed_studio.py three-domain composition; studio.py local browser interface. These are creative seeds, not independently verified research.
- Initial CI failed due to missing taxonomy mappings; corrected in 74d63b475db329f30dd9764116cb71b1924c8cc7. Next CI 52802662587 failed one stale count assertion (43 vs 63); corrected in ccba9f5f485d9c07eb79c61512586ed8adf549ff; CI 52802766876 succeeded.
- Studio commit 14f251ea92c19f7bbad139fc9d2cba21e130f08e; CI 52802857039 queued at last check. Verify before release.
- V1.0 is NOT complete: 63 catalog assets, not 10,000 researched assets. Source verification, richer creative generation and evaluation, and full acceptance remain pending. No deployment or paid API. Do not label seed assets verified.

## Unified creative delivery (development, not V1.0 release)
- Added asset_engine.py unified catalog search and role compilation; concept_search.py cross-domain candidate ranking; research_enrichment.py links three sourced research cards to creative seeds; creative_delivery.py brief-to-Markdown/JSON export with coverage gaps.
- Run: python creative_delivery.py examples/creative-delivery.json --output build/delivery
- Initial CI 52804413401 failed due to literal newline escaping in JSON export; fixed in 5cbbacf247e65f4ea5cced134f8c7718f34af25e, CI 52804459776 pending at handoff. Verify latest run.
- Remaining: research breadth and independent review, scalable asset acquisition, meaningful dimension-aware generation and evaluation, end-to-end release acceptance. Current catalog 63 assets, not 10,000; only three new enrichment cards. No paid APIs or deployment.

## Continued development: dimension-guided delivery
- Unified catalog, cross-domain search, research enrichment, brief export, and dimension matching/delivery implemented. See ASSET_ENGINE.md, CONCEPT_SEARCH.md, RESEARCH_ENRICHMENT.md, CREATIVE_DELIVERY.md, DIMENSION_ENGINE.md and DIMENSION_DELIVERY.md.
- CI 52804127340, 52804212287, 52804310478, 52804459776, 52804556368, 52804654489 succeeded. CI 52804413401 failed export escaping; fixed. Latest dimension delivery commit 42225f77fee7400b62b529e07549f82eba1402e0; CI 52804725845 queued at last check.
- V1.0 not complete: 63 assets, 3 new enrichment cards; source coverage, independent verification, scalable research ingestion, richer concept generation and evaluation, final release acceptance remain. Lexical dimension matching is not semantic or aesthetic validation. No paid APIs or public deployment.

## Latest takeover and baseline audit (2026-12-30)
- Confirmed repo `https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development`, `main`, baseline HEAD `7fb98e93f7715600f59330bd1ef2ba89a3cce1de`. No existing local clone was present; cloned into a new workspace folder, did not touch the separate CCIE project.
- Latest baseline Visual engine Actions: run `52804790999`, completed success. Local pre-change suite 211/211 passed.
- Added structured, backwards-compatible `research_audit.py` and 4 tests (`tests/test_research_audit.py`). Current local suite: 215 passed; `compileall` and JSON parse check passed. The first run exposed an existing test contract requiring legacy top-level keys; these keys were restored and suite rerun green.
- New reports: `docs/BASELINE_AUDIT.md`, `MASTER_TASKS.md`, `ASSET_COVERAGE_REPORT.md`, `TEST_REPORT.md`, `ACCEPTANCE_REPORT.md`, `AUDIT_PACKAGE.md` (explicitly in progress).
- Baseline counts: 63 legacy rows/IDs, 60 normalized names, 3 same-name groups, 20 taxonomy domains/60 category nodes, 0 approved/verified, 0 direct legacy-asset source refs, 4 source notes/3 enrichment/3 deep research cards. The offline baseline audit originally saw 5 URLs; latest direct research batch now records 6 distinct URLs (5 HTTP 200, 1 HTTP 429), with details in `docs/RESEARCH_BATCH_001.md`.
- Overall remains PARTIAL. The 10k qualifying-data target and full V1.0 functional requirements remain unmet; audit and queue are explicit in `docs/MASTER_TASKS.md`.
- Workflow-equivalent local checks pass: 215 tests, compileall, all current CI demo/smoke commands, JSON parsing, and SQLite build (63 rows). Secret-pattern scan found no matches in changed files; `git diff --check` is clean.
- Commit `ca19d69979f28626a706a6aa4b2b33811794b66a` Actions run `52809096757` passed 215 tests; its artifact contained generated files, which was documented rather than hidden.
- Earlier packaging iterations `ca19d69` and `998281e` exposed generated files and then a duplicated archive root; both defects are recorded in TEST_REPORT. Final packaging commit `d405485ee85ddb66bef3a79e4cd36bb12d838663` run `52809779043` succeeded (215 tests).
- Artifact `18264238859` downloaded, SHA-256 `bd0bf9160fbd71127638e66ed1c64630b71d891bea4a56db975d8a6c6df375f5`, 146 entries, correct single root and no build/cache/venv/.env. Clean extraction passed 215 tests, SQLite build, audit, search, concept/creative delivery and UI CLI help. CI-002 is done.
- Schema batch commit `a095a536d7fe07b9c001f2989cf52e2da08dae4d` pushed; Actions run `52810619371` passed 227 tests. Downloaded artifact `18263554904` hash `49ae88963d0beebafffe14cdde0c96826d259f68e16263039c561439229125cf`; clean extraction and 227 tests + SQLite build/audit/search/concept/creative delivery/UI CLI checks passed.
- `domain_schema.py` defines strict, versioned Asset/Source/Dimension/Concept/DirectorPlan/EvaluationCriterion/EvaluationResult/Task records; see `docs/DATA_MODEL.md`. CORE-001 schema models done; full CLI/SQLite/engine integration and actual legacy migration remain CORE-003 and downstream work.
- Migration-preflight commit `f2205a314eeac20106ccba7aa6b1756aea682fa8` pushed; Actions run `52812959922` passed 232 tests. Artifact `18265598159` clean-extracted; preflight/SQLite checks passed. Report: 63 require manual enrichment, 0 formal-v1-valid, 3 duplicate-name groups, 4 source-note-linked IDs; no migration performed.
- Source/evidence gate commit `b6328640c3b9547f0249507b40ea8b5f1b122334` pushed; Actions run `52814114214` passed 250 tests. Artifact `18268125152`, SHA-256 `0f133fb1d51d733e5b258821835a88486b75200bd15ab40a8395b26906787d4e`, clean extraction/SQLite/source-quality smoke passed.
- Research batch 001 commit `982b475e6ef0477272a54e5b1c50761827fc053f` pushed; Actions run `52815971646` passed 254 tests. Artifact `18266913854`, SHA-256 `67b0d1f9d97c86630a910db1c4f490a437477e06f0a88999691008203692588e`, clean-extract and source-link checks passed.
- Batch records 6 Sources (5 accessible, 1 Met HTTP 429 with no claim), 10 research rows and 12 resolvable IDs; direct Asset refs remain 0. R003 NASA Roman URL explicitly not accessed. Status claims are not authenticated or independently fact checked; formal asset promotion remains zero.
- Dimension commit `9ec75d65c1ef3af8286a8b70277c70cb2b92d10e` pushed; Actions run `52817604350` passed 258 tests. Artifact `18267499288`, SHA-256 `952e01632006c57b45b9a33107515a7c70a7e1f577f3b2d2f986f86c9fa937f9`, clean-extract/36-dimension smoke passed.
- Registry has 36 stable IDs; brief parser returns matched/unknown without values for unmatched dimensions. Weight is uncalibrated and compatibility/conflict prose is not fully executable. V1.0 remains PARTIAL.
- Typed-delivery commit `8ba79440c29800786b431d618dc2685e70862df3` pushed; Actions run `52820836794` passed 264 tests. Artifact `18270950064`, SHA-256 `eceb7e7e6700ac596a3d25002271391e7d36ac29c8505ac7182fab7cfc0060a8`; clean extraction passed 264 tests and typed/dimension smoke.
- Adapter emits strict Concept/DirectorPlan/Evaluation, all-36 role mapping and five deterministic criteria. No image, semantic, aesthetic, originality or factual verification.
- CLI/UI/task commit `2f614969a79e58c335347f90788d1e9818b5be9c` pushed; Actions run `52822572147` passed 278 tests. Artifact `18271002157`, SHA-256 `828b5064162fa641c35fe05143bffc4b38b3c7d5eed81566624fc441d86d6bc7`; clean extraction, CLI task run/results and UI help passed.
- `task_store.py` saves per-item results/checkpoints and resumes after failure; CLI registers only read-only asset auditing. Multi-process concurrency, real OS-kill recovery and import/export remain open.
- SQLite v2/queue commit `00600f73811499dfc59b049de38982161ab2fb61` pushed; Actions run `52823875756` passed 286 tests. Artifact `18271865064`, SHA-256 `3236b3011824fdcbd197f959702291c6ccc9903717b5ae7d11b1517b771e8b1c`; clean extraction and DB/queue smoke passed.
- `database_v2.py` multi-table index has 63 legacy rows (`is_formal=0`), 6 Sources, 36 dimensions; FTS5 trigram with 1–2 char fallback/backup verified. `research_queue.py` lists 18 empty-category targets only; never count them as assets.
- Delivery commit `557bcfff2feb5fc87533d7104f547ebfe2fb28b6`; Actions run `52825959007` passed 288 tests and uploaded artifact `18271384993` (expires `2027-01-06T19:42:36Z`). Downloaded all ZIPs and verified no `/dist/`, `/build/`, `__pycache__`; data ZIP has 49 entries.
- Committed `dist/` PARTIAL packages match `SHA256SUMS.txt`: source `aba0b48b...`, data `11b6af0c...`, DB `29207ad9...`; full hashes in `docs/RELEASE_NOTES.md`.
- Final delivery commit `921331dda9c0b49116ea7e7abd20fb578b39ed14`; run `52827737478` passed 288 tests, artifact `18271343651` expires `2027-01-06T19:53:23Z`. The committed `dist/` package was built at `557bcff...`; both clean-extraction/CI evidence sets are recorded.
- CKU integration is in the current working tree: `cku_import.py`, `data/cku-public/` (7,232 assets/1,090 relations/12 domains, S02-S05 only), docs and tests. Private full DB `工作2区/cku-private/cku-private.sqlite` has 36,779 assets/32 visual mappings and stays outside the public repo. Local suite 294 tests; rebuild without original ZIP works. Actions run `52838086999` passed, artifact `18276253256`.
- User explicitly confirmed all 100 candidates passed human review. Human batch `BATCH-d451ef2162f7791a` (`reviewer=user`, `reviewer_kind=human`, `full_review=true`, `sample_rate=1.0`) promoted 100 formal visual assets; `data/cku-public/visual_assets.jsonl` and `build/visual-assets.sqlite`; `quality_status=researched`, `review_status=human_accepted`.
- Local suite 307 tests; Actions run `52857930271` passed 307 tests/artifact `18283649138`. Formal visual assets 100, still 9,900 short of 10,000; visual features are design derivations, not independent scientific verification.
- Knowledge assets and candidates do not count toward the 10,000 visual-asset gate. Do not call this final V1.0: 0 formal visual assets vs 10k, partial engines, no image evaluation/complete import-export/browser E2E. `ACCEPTANCE_REPORT.md` remains PARTIAL; data gate BLOCKED.

## 历史状态（2026-12-31，400 条阶段）：完整资产层 v1 + 六引擎闭环 + 扩量准备

- **状态保持 PARTIAL**：完整视觉资产 **400 / 10,000**，尚差 9,600；1,000 里程碑尚差 600。不得称为最终 V1.0，不得把候选/知识/映射/legacy 计入 10,000。
- **完整资产层 v1**：`complete_assets.py` 以 `data/complete-assets/mapping_baseline.json`（ID `MAPBASE-569245aa52b19285`）冻结 400 条人工接受映射、4 个候选文件、3 个批次、外部资产、公开知识层、12 条 Source、taxonomy 与 36 维输入的 SHA-256；`build` 生成 `data/complete-assets/visual_assets_v1.jsonl` 400 条严格 `Asset` v1（schema 400/400，`evidence_level=derived`，`quality_status=researched`，20/20 视觉域）。
- **审核边界**：400 条 `review` 仅声明映射层人工接受（`review_scope="visual_mapping"`，3 个 human full_review 批次 manifest 逐一校验）；升级字段 `enrichment_review_status="not_human_reviewed"`，人工审核 0 条。
- **Research 字段**：`fact` 400/400（378 公开定义 + 22 仅标识无定义）；`mechanism` 全部留空并标注 `not_documented_in_selected_public_metadata`（0 条编造）；`visual_atoms`/`creative_translation`/`limits` 400/400；视觉特征全部 `design_derivation`。视觉域：外部 100 条 `external_source_domain`；CKU 300 条 `cku_visual_domain_rule`（9 exact_title、63 keyword、228 source_default）。
- **Source registry**：12 条（11 accessible、1 access_failed）；研究引用 12 个，0 悬空。
- **统一目录与入口**：`asset_catalog.py` 四层 `complete_asset=400 / legacy_seed=63 / research_atom=12 / visual_mapping=400`；`asset_engine.py`、`director.py`、`concept_search.py`、`creative_delivery.py`、`typed_delivery.py` 支持完整资产层；`visual_cli.py` status/target/`search/show --layer`/`validate --require-formal`；`database_v2.py` 新增 `complete_assets` 表与 FTS（`--complete-search`/`--complete-domain`）；`studio.py` 新增“完整视觉资产 v1”区块并将映射区改标为“映射层 · 人工接受视觉映射”；`release_package.py` 与 `research_audit.py` 按层报告。
- **六引擎试验**：`six_engine_trial.py` 在 `VA-CVA-001`（Biomineralization，仿生学）+ 星云关键词上跑通 Research→Asset→Dimension→Concept→Director→Evaluation，3 个严格 Concept/DirectorPlan/EvaluationResult，13 项结构检查通过（`data/complete-assets/six_engine_trial.json`）；29/36 维显式 unknown；评估 1.0 仅为五项确定性文本/结构规则，不是人工/事实/审美/图像验收。
- **扩量准备**：外部 wave2 400 条（`CVE-101`–`CVE-500`，`data/public-external/assets_wave2.jsonl` 与候选文件）+ 公开 CKU wave3 200 条（`CVA-301`–`CVA-500`，`data/cku-public/visual_candidates_expansion_wave3.jsonl`，配额 28=85、49=55、26=25、10=15、27=14、18=4、43=2）全部 `auto_candidate`/`pending_review`/`not_formal_asset=true`；`candidate_pipeline.py` 生成 `data/expansion/pipeline_report.json` 与两个 pending 人工审核请求（`REVIEW-external_wave2`、`REVIEW-cku_wave3`，`human_accepted=0`、`promoted=false`）。无人工接受批次、未晋升；流水线合计 1,000 但仅 400 计入目标；即使全部通过仍有 6 个领域 <50（仿生学、地质矿物、植物形态、珠宝金工、世界神话、电影摄影）。
- **本地验证**：`python3 -m unittest discover -s tests` → **334 tests OK**；本地 CI 等价 smoke（完整资产层、SQLite v2、CKU、creative delivery、package）全部通过；`release_package.py --out build/dist-test --include-untracked` 验证 PARTIAL/400/12/9600 与 data 包含 complete-assets/pending 文件。
- **GitHub Actions**：`.github/workflows/visual-engine.yml` 已更新（新增 CLI status 生成、complete smoke、candidate pipeline、完整层 typed delivery、打包断言），但本次改动尚未提交/推送，远端 CI 未验证；不得引用旧 run 作为当前通过的证据。
- **下一步**：提交推送并核验新 CI run/artifact；对 600 条待审候选（及后续补源批次）做真实人工抽样/全量审核后再考虑版本化基线刷新与扩量；不得自动晋升或把 AI 预审写成人工接受。
- **已验证（2026-12-31）**：commit `8f7c56d03d277224bd79cdade4698d4a503eadc2` 已推送 `main`；Actions run `52930191591` `completed/success`（job `163870847277`，334 tests，全部 smoke/package 步骤成功）；artifact `18314348484`（9,157,289 bytes，到期 `2027-01-07T08:19:24Z`）下载校验 SHA256SUMS OK、source/data ZIP 无 build/cache/dist/private、clean-extract（仓库外）334 tests OK 且 baseline/audit/pipeline/SQLite 通过。
- `dist/` 已按 commit `8f7c56d...` / run `52930191591` 重建并提交：source `f92cf7e9dcc553185d1f74fe9dc14799043819255ccce050d53b0963e3e27054`、data `fd025f1c7cb79b8c4fa52eed8262b5efcdae892951a06e8ecc890a9d3bdb1307`、sqlite `a2a1364568db3214f0ba4f6db1064c81c2065797e4b8d94d96eaf06a65cdbcbb`；CI artifact 内重新构建的 ZIP 哈希为 `ac150b00...`/`feee48c9...`，计数一致。
- 注意：clean-extract 测试必须在仓库外目录运行；若解压到本仓库内，`test_release_package` 的 `git ls-files` 受外层仓库影响会误报 no tracked files（非包缺陷）。文档/dist 提交后还会触发新的 CI run，应确认最终 HEAD 的最新 run 状态。

## 历史增量（400 条阶段）：待审候选抽样清单（2026-12-31，工作树）

- 新增 `candidate_review_packet.py`：为 `REVIEW-external_wave2`、`REVIEW-cku_wave3` 生成确定性 10% 样本 + 高风险全量清单，写入 `data/expansion/review_packets/index.json`、两个 `.md` 与两个 `.json`。所有决定字段仍为 null，`status=pending_human_review`、`human_accepted=0`、`promoted=false`；不是人工接受记录。
- 外部 wave2：候选 400，10% 抽样 40，高风险 1（`CVE-106` sparse fact）→ 并集 41（实际采样率 0.1025）；manifest `470bb124230435726f04adb5585d85e88f95247a0e4d54bcffdd786884b6df6b`。
- 公开 CKU wave3：候选 200，10% 抽样 20，高风险 42（15 few visual features、8 keyword domain、1 sparse fact、19 placeholder source_fact；`CVA-441` 同时命中 keyword+placeholder；`CVA-434`、`CVA-491`、`CVA-450` 同时入样）→ 并集 59（实际采样率 0.295）；manifest `ef85845a6406fcc2cc77198833d31351b0125a9987d495e9f593076eefe8d2ca`。CKU 域均为规则近似（source_default 192 + keyword 8），且 19 条 S04 材料的 source_fact 仅为“无定义正文”的占位说明；清单已显著提示，确认前需用户明确接受该抽样风险或要求全量复核/拒绝。
- 若用户确认接受整批：`mapping_ids` 为整批 400/200，`sampled_ids` 为清单 `union_review_ids` 41/59；不得把清单本身写成人工决定。
- 本地测试 **339 tests OK**（新增 5 项 packet 测试）；workflow 已加入 `candidate_review_packet.py` compile/smoke 与 data ZIP 清单断言。
- 已提交推送 `fdf644edc59a29f3763e6ff0f8dc1d7aa15c0d65`；Actions run `52933227997` `completed/success`（job `163880921868`，339 tests，含 packet smoke 与 data ZIP 清单断言）；artifact `18315274845`（9,273,303 bytes，到期 `2027-01-07T08:41:34Z`）。下载校验 `SHA256SUMS.txt` 全部 OK，source ZIP `393e2dfb...e796a`（255 entries）、data ZIP `344dbb48...6c3c`（87 entries）；仓库外 clean-extract 后 339 tests OK 且 packet smoke 41/42 pending 通过。
- `dist/` 已按 commit `fdf644e...` / run `52933227997` 重建：source `34da10328de512037c76d6d77a51a333bf36a4121360bb95b10f1c611c5d40cf`、data `c07c5a52e7f2ae589b4b4a1165870ae5d9f5033e40b731c7184b8602b659f24b`、sqlite `5e1b9e7d105dce8a4654572876033dbe4fca613d7f51deabe02d12ce05a6e19b`；包内含抽样清单脚本/测试与 5 个 review packet 文件。

- 最终清单修订（2026-12-31）：发现公开 CKU wave3 有 19 条 S04 材料（`CVA-441`–`CVA-459`）的 `source_fact` 只是占位说明「no definition text is present in this row」，新增 `placeholder_source_fact` 高风险规则；CKU 高风险 24→42、并集 42→59（实际采样率 0.295），external 仍 41。已提交 `cbe82b3514760cc84c17f4229c484e243a9d353d`；Actions run `52933993146` success（339 tests），artifact `18315758756`（9,283,120 bytes，到期 `2027-01-07T08:47:15Z`）；下载校验、仓库外 clean-extract 339 tests 与 41/59 packet smoke 通过。`dist/` 已按该 commit/run 重建：source `64e2737f4500ee5ae761a490eac516b33eb481bcf6dd8e0c766ec9717aef59b2`、data `0b4266a6220231980c518d6a472505117e5bd9344eb41a4d15a9f027a1a0fcc4`、sqlite `3dd683568af61a64da8b20a5391f2eaf5a969f8417a82e720b519a9a88a86783`。待用户确认，未记录任何人工接受或晋升。


## 最新状态（2026-12-31）：1,000 完整资产达成，wave2/wave3 已接受并晋升

- **状态保持 PARTIAL**：完整视觉资产 **1,000 / 10,000**，尚差 9,000；1,000 里程碑已达成。不得称为最终 V1.0，不得把候选/知识/映射/legacy 计入 10,000。
- **真实人工批次（5 个，共 1,000 条映射）**：
  - 历史三批 human full_review：`BATCH-d451ef2162f7791a` 100、`BATCH-ae1a145e0812bd2b` 200、`BATCH-134af71b2e420565` 100。
  - 用户于 2026-12-31 对话中确认「确认 external_wave2 整批接受；cku_wave3 整批接受（接受规则近似域与占位事实风险）」：`BATCH-b782f1884794144f` external_wave2 400 条（抽样并集 41 = 40 抽样 + 1 高风险 `CVE-106`，实际采样率 0.1025，manifest `470bb124230435726f04adb5585d85e88f95247a0e4d54bcffdd786884b6df6b`）与 `BATCH-5089a71f248e3190` cku_wave3 200 条（抽样并集 59 = 20 抽样 + 42 高风险含 19 条占位 source_fact，实际采样率 0.295，manifest `ef85845a6406fcc2cc77198833d31351b0125a9987d495e9f593076eefe8d2ca`）。全部 reviewer=user、reviewer_kind=human、full_review=false；无拒绝项；两个批次均于 2026-12-31T09:03:54Z 标记 promoted=true。
- **晋升与数据层**：`data/cku-public/visual_assets.jsonl` 现有 1,000 条映射；`build/visual-assets.sqlite` 重建/晋升 1,000 条（0 rejected，promotion log 1,000）；`complete_assets.py` 基线刷新为 `MAPBASE-47b94910be6a7389`（version 2，取代 `MAPBASE-569245aa52b19285`，冻结 1,000 映射/1,000 候选/6 个候选文件/500 外部资产/5 批次/12 Source）；`data/complete-assets/visual_assets_v1.jsonl` 重建为 1,000 条严格 `Asset` v1（schema 1,000/1,000，20/20 领域）。原始 400 条映射 JSONL 行在再导出后逐行一致；新 600 条带新批次 ID。
- **审核边界**：映射层人工接受 1,000 条（400 full_review + 600 抽样风险接受）；升级字段 `enrichment_review_status="not_human_reviewed"`，人工审核 0 条；`mechanism` 0 条；用户明确接受 CKU wave3 规则近似域与 19 条占位事实风险。
- **Research/领域**：`fact` 1,000/1,000（959 公开定义 + 41 仅标识无定义）；来源 S02 392、S03 67、S04 42、S06 60、S07 70、S09 370；领域分配外部 500 `external_source_domain`、CKU 500 `cku_visual_domain_rule`（9 exact_title、71 keyword、420 source_default）。
- **领域缺口**：晋升后仍有 6 个视觉域低于每域 50：仿生学 9、地质矿物 27、植物形态 14、珠宝金工 9、世界神话 9、电影摄影 10；需新的许可兼容公开来源。
- **流水线与清单**：`candidate_pipeline.py` 报告 1,000 原始候选全部晋升、0 待审、`all_checks_passed=true`；原始 wave2/wave3 文件保持历史 `pending_review` / `not_formal_asset=true` 标记；`candidate_review_packet.py` 清单解析为 `status=accepted_and_promoted`、`human_accepted` 400/200（总 600）、`promoted=true`，逐项 decision/reason 保持 null（批次级决定）。
- **入口与产物**：`cku_visual.py load_all()` 载入 1,000 候选（`pending_review=0`、`promoted_mappings=1000`）；`asset_catalog.py` 四层 `complete_asset=1,000 / legacy_seed=63 / research_atom=12 / visual_mapping=1,000`；`visual_cli.py status` 1,000 / 10,000 / 9,000 / PARTIAL；SQLite v2 `complete_assets=1,000`、`formal_visual_assets=1,000`；`visual_review_report.json`、`formal_visual_audit.json`、`visual_expansion_plan.json`、`six_engine_trial.json`（13 项检查通过）、`pipeline_report.json` 均已按 1,000 条重新生成。
- **本地验证**：`python3 -m unittest discover -s tests` → **339 tests OK**；workflow 断言已更新为 1,000 / 9,000 / 0 待审 / 批次解析状态。
- **待办**：提交推送并核验新 CI run/artifact（含仓库外 clean-extract）；按最终 commit/run 重建 `dist/` 为 PARTIAL（1,000 完整 / 1,000 映射 / 12 Source / 剩余 9,000）并记录真实哈希；后续为 6 个缺口领域补充许可兼容公开来源，再走真实人工审核与版本化基线刷新。


## 已完成验证（2026-12-31，commit eddb602）：CI、artifact、clean-extract 与 dist 重建

- 提交 `eddb602523744f4324ef01796f4f076baff8b98f` 已推送 `origin/main`；首次 push 遇 HTTP 408，设置 `http.postBuffer` 后重试成功（`e8def47..eddb602`）。
- Actions run [52938458083](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52938458083) **success**（339 tests + 所有 smoke + package）；artifact `18317938103`（到期 `2027-01-07T09:19:59Z`）。
- 下载 artifact：`SHA256SUMS.txt` 全部 OK；source ZIP `dd22e98d2953ad44bcc523f57d8d2cce631a111b09883af0bdf91bf44329392c`（255 entries，无 build/dist/cache）、data ZIP `9b050188ed54924d5cbb0da9317812d916c5705c031eea4ff6b82e19cb82e7c2`（87 entries，含 1,000 完整资产/1,000 映射/5 批次/review packets，无 private/S01）、SQLite `1c08bb55cacfd594d1292e6cb7b903551262c252d03fb5df737f2f9803c2f74e`；RELEASE_INFO：PARTIAL、commit `eddb602...`、ci_run `52938458083`、counts 1,000/1,000/12/9,000。
- 仓库外 clean-extract（source ZIP）：`python3 -m unittest discover -s tests` → **339 tests OK**；`complete_assets.py verify-baseline`（`MAPBASE-47b94910be6a7389` v2）、`audit`（1,000/1,000、20/20、PARTIAL、9,000、mapping accepted 1,000 / enrichment 0）、`candidate_pipeline.py`（1,000 完整、0 待审、all_checks_passed）、`candidate_review_packet.py`（accepted_and_promoted、human_accepted 600、批次 `BATCH-b782f1884794144f`/`BATCH-5089a71f248e3190`、union 41/59）、`database_v2.py --stats`（complete 1,000 / mapping 1,000 / legacy formal 0 / sources 12 / dimensions 36）、`visual_cli.py validate --require-formal`（valid=true）全部通过。
- `visual-engine/dist/` 已按 commit `eddb602...` / run `52938458083` / artifact `18317938103` 重建（PARTIAL，1,000 完整 / 1,000 映射 / 12 Source / 剩余 9,000）：source ZIP `e5d4d6ec57faac1f03099ac9fcded9b91154bfbe700795786af5e6c17290f7bb`、data ZIP `d4141f32fd4fc98fc8b5ae7373965941fa502823c6b162ec81deadea924708c9`、SQLite `13c96c04aae1578013f5a19ac0f9b715036b38225517003045d13de1f36f2449`、`DATA_MANIFEST.json` `87bf61ef40a3c106455d07976141604619dfd67998a6830f7ecf801ad85aab77`、`RELEASE_INFO.json` `78817cea7bad62786b0b0608e7e3158e90635542b8ba74a4d1d57c6663f8d333`；`SHA256SUMS.txt` 全部 OK，两个 ZIP 255/87 entries，无泄漏。
- 文档（RELEASE_NOTES/TEST_REPORT/ACCEPTANCE_REPORT/AUDIT_PACKAGE/PROJECT_OVERVIEW/MASTER_TASKS）已记录上述真实证据；dist 更新随文档提交推送。
- 下一步：为仿生学（9）、地质矿物（27）、植物形态（14）、珠宝金工（9）、世界神话（9）、电影摄影（10）6 个低于 50 条的视觉域补充许可兼容公开来源，再走真实人工批次审核、版本化基线刷新与晋升；升级字段人工审核 0、机制 0，10,000 目标尚差 9,000，状态保持 PARTIAL。


## M1–M4 功能补强与最终验证（2026-12-31，commit cb25238）

- **状态保持 PARTIAL**：完整视觉资产 **1,063 / 10,000**（1,000 映射升级 + 63 legacy 迁移；尚差 8,937）；1,000 里程碑已达成。不新增任何视觉资产。
- **M1 地基**：SQLite v2 schema 迁移历史、完整性/外键检查、备份恢复（损坏库拒绝恢复）；任务队列多进程并发、OS 强杀断点恢复、损坏库检测；安全回归（SQL 注入参数化、UI HTML 转义、Source URL 协议白名单、任务 payload 上限）。
- **M2 迁移与队列**：`legacy_migration.py` 幂等迁移 63 条 legacy 种子（保 ID/特征/来源声明，规则派生、`quality_status=candidate`、未人工审核），完整资产 1,000 → 1,063；`research_importer.py` 断点/幂等研究记录导入；`alias_migration.py` 3 组同名概念可评审别名清单（禁自动合并/删除）。
- **M3 引擎深化**：维度兼容/冲突规则可执行（`research/dimension-rules.json` + `dimension_engine.check_conflicts`），权重校准方法文档化；概念变体带机制说明与差异轴；导演方案完整/短版/高阶三档 + 变量表；评估 20 项确定性结构检查并明确拒绝图像评估。
- **M4 产品化**：CLI `export`/`import`（只读导出 + 仅暂存导入）；合成 10k/100k 性能基准（`performance_benchmark.py`，明确 synthetic）；文档/工作流按 1,063/8,937 刷新。
- **验证**：本地 `python3 -m unittest discover -s tests` → **371 tests OK**；commit `cb25238...` / Actions run [52950289908](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52950289908) success（371 tests + 全部 smoke + package）；artifact 下载校验 `SHA256SUMS.txt` 全部 OK；仓库外 clean-extract 后 371 tests OK，verify-baseline（`MAPBASE-47b94910be6a7389` v2）/ audit（1,063/1,063、20/20、PARTIAL、8,937、mapping accepted 1,000 / legacy 63 / enrichment 0）/ candidate_pipeline（1,063 完整、0 待审）/ alias_migration（3 组同名、3 未决）/ visual_cli validate 全部通过。
- **`dist/` 重建**：按 commit `cb25238...` / run `52950289908` 重建为 PARTIAL（1,063 完整 / 1,000 映射 / 12 Source / 剩余 8,937）：source ZIP `47718146...699e25`、data ZIP `d953bb6d...0ab269`、SQLite `183fb946...186ee`、`DATA_MANIFEST.json` `4da2fa9a...af281f`、`RELEASE_INFO.json` `f5b03a6f...12dc1`，`SHA256SUMS.txt` 全部 OK。
- **下一步**：为仿生学（9）、地质矿物（27）、植物形态（14）、珠宝金工（9）、世界神话（9）、电影摄影（10）6 个低于 50 条的领域补充许可兼容公开来源（需新增资产，超出本次“不新增资产”范围）；升级字段人工审核 0、机制 0，10,000 目标保持 PARTIAL。
