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
