# Typed concept and director delivery

`typed_delivery.py` is an adapter over the existing deterministic creative delivery flow. It turns a brief into strict `Concept`, `DirectorPlan` and `EvaluationResult` records without changing the legacy output.

```bash
cd visual-engine
python3 typed_delivery.py examples/creative-delivery.json --created-at 2026-12-30T19:00:00Z
```

## What is genuine here

- Two-domain role selection and prompt text come from the existing catalog/keyword flow.
- Concepts retain asset IDs, domains, source types, research status, research links and unlinked IDs.
- The 36-dimension brief decomposition is embedded; every dimension keeps `matched`/`unknown`, and unmatched dimensions remain `inferred_value: null`.
- The director plan has a typed shape; unavailable camera/perspective/color-atmosphere-scale information is written as an explicit “未指定” (unspecified) value instead of invented detail.
- Evaluation criteria are deterministic text/structure checks with method and confidence recorded.

## What is not genuine here

- The concepts are not proved globally original or legally clear.
- The prompt is not a preview of a generated image.
- The evaluation is not an aesthetic, factual, semantic or image-quality assessment.
- Current `source_link_coverage` can be zero because not every legacy seed has an enrichment card. That is reported as a candidate limitation, not silently repaired.
- The role map for 36 dimensions is heuristic, not learned or expert-calibrated.

The adapter is intentionally separate from model-specific prompt parameters. It does not claim unavailable parameter support for Midjourney, Stable Diffusion, GPT image models or Doubao.


## Complete asset layer (2026-12-31)

`--layer complete_asset` runs the same deterministic adapter over the 1,063 strict Asset v1 records instead of the legacy catalog:

```bash
python3 typed_delivery.py examples/creative-delivery-complete.json --layer complete_asset --created-at 2026-12-31T09:00:00Z
```

- The brief subject must exist in the chosen layer (`VA-CVA-001` for the complete-layer example).
- Provenance records `asset_layer`, `evidence_level`, `mapping_review_status` and `enrichment_review_status`; enrichment is marked `not_human_reviewed`.
- `six_engine_trial.py` uses this path on `VA-CVA-001` and validates three strict Concept/DirectorPlan/EvaluationResult records. Its 1.0 evaluation scores are deterministic text/structure checks only; 29/36 dimensions remain explicit unknowns and mechanism remains empty.
- This is a structural/traceability trial, not human acceptance, factual verification, aesthetic judgement or image-quality evaluation. The complete layer is 1,063 / 10,000 (PARTIAL; 8,937 remaining).
