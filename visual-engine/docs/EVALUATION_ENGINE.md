# Evaluation Engine current state

The typed adapter emits `EvaluationResult` records with five deterministic criteria:
- `subject_present`: selected subject label appears in the prompt text;
- `traceable_asset_ids`: all selected IDs remain in concept provenance;
- `source_link_coverage`: whether every selected legacy asset has an enrichment card;
- `unknown_dimensions_preserved`: no unmatched dimension has an inferred value;
- `prompt_present`: non-empty generated text.

Each criterion records score, rationale, issues, evidence, suggestions, method and confidence. The overall score is the arithmetic mean of these checks, not an aesthetic score.

```bash
python3 typed_delivery.py examples/creative-delivery.json --created-at 2026-12-30T19:00:00Z
```

What is deliberately absent:
- No actual generated image is assessed.
- No visual model, embedding model or LLM judge is connected.
- No claim of semantic conflict detection, brand suitability, factual truth or professional aesthetic quality.
- No automatic approval/promotion; scores are for review ordering only.

A score of 100 means all listed structural checks passed for the supplied text; it does not mean the image would look good or the research claim is true.
