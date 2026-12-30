# Rounds 45–49
45: full eligible research-card pool search, optional deterministic pool cap.
46: enumerate four role assignments per card; greedy weighted diversity selection with unique secondary cards.
47: explicit tag conflict gate excludes hard errors; warnings retained, missing tags disclosed.
48: per-path diagnostics, provenance, review status, component scores and pool truncation.
49: regression tests and artifact-only workflow.

Run: python path_search.py --subject R005 --goal 材质 --count 5
Optional: --pool-limit 100 --weights '{"goal":4,"diversity":3,"evidence":2}' --tags tags.json --reviews reviews.json --require-accepted
Tags format: {"R005":{"lighting":["hard_shadow"]}}; card IDs map to dimension/tag lists.
Search enumerates source-documented research cards, not the entire seed catalog. Pool cap uses sorted card IDs, not semantic retrieval. Tags and reviews are caller supplied; absent tags do not prove compatibility. Hard errors only cover preset rules. Scores are heuristic, not aesthetic judgments. No automatic repair, deployment or paid API. CI pending.
