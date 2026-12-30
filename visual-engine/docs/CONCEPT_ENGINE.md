# Concept Engine current state

The current engine selects cross-domain assets deterministically from keyword ranking and rotates roles, then compiles structured concept/provenance records.

```bash
python3 concept_search.py --subject CX009 --keyword 珐琅 --count 3
python3 typed_delivery.py examples/creative-delivery.json --created-at 2026-12-30T19:00:00Z
```

Implemented:
- Cross-domain candidate retrieval and role assignment.
- Stable concept IDs derived from a canonical hash of the brief, target market and roles.
- Asset provenance, source types, research status and enrichment links.
- Typed Concept records with 36-dimensional configuration and explicit unknowns.

Not implemented or not proven:
- Separate creative mechanisms beyond keyword/role selection.
- Five semantically differentiated variants with verified distinct visual mechanisms.
- Global originality, copyright clearance or expert design judgement.
- LLM/embedding semantic understanding.

The `concept_search.py` notice and typed delivery output must not be read as an originality certificate.
