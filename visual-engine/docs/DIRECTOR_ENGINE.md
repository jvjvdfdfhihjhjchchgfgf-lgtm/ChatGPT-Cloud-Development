# Director Engine current state

`typed_delivery.py` produces a typed `DirectorPlan` for each concept. It covers:
- subject, composition and output aspect from the existing profile;
- material features from the selected material/structure asset;
- explicit brief-derived color, atmosphere, scale and motion evidence;
- style and negative constraints;
- a generic natural-language adaptation marker with no invented model parameters.

```bash
python3 typed_delivery.py examples/creative-delivery.json --created-at 2026-12-30T19:00:00Z
```

The plan currently reports camera, perspective and several atmosphere/color values as “未指定” when the source brief does not supply them. That is deliberate: a director template with empty fields is not replaced by fabricated focal lengths or lighting facts.

Not implemented:
- Full high-end prompt variants (short/full/premium).
- Verified model-specific adapters.
- Commercial campaign scheduling, brand guideline ingestion or final image generation.
- Image quality review.
