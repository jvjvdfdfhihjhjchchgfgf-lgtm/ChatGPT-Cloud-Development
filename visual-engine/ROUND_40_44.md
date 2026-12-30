# Rounds 40–44
40: weighted_decision.py adds configurable goal, diversity and evidence weights (0–100 integers).
41: greedy, deterministic selection reports per-step component scores; diversity is novelty of role and domain.
42: compatibility.py checks explicit role tags against existing conflict rules and reports origins.
43: path_diagnostics.py annotates ranked paths with missing-tag, evidence and structural warnings; no automatic repair.
44: unit tests and workflow demos package the result. CI verification pending.
Limitations: ranking only reorders candidates already selected by the existing pipeline. Scores are heuristic and relative; accepted is caller supplied, not independent verification. No aesthetic model, semantic inference, deployment or paid API.
Run: python weighted_decision.py examples/decision-brief.json --weights '{"goal":4,"diversity":3,"evidence":2}'
Run: python path_diagnostics.py examples/decision-brief.json
