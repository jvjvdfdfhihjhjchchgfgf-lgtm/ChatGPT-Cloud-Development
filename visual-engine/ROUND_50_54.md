# Rounds 50–54
50: Add three source-documented research cards R007–R009 (structural colour, lacquer decoration, diffraction grating). Sources are linked; not independently expert-reviewed.
51: Deterministic lexical retrieval over research cards; matching goal phrases prioritize pool order before cap. No embeddings or semantic inference.
52: Role search accepts explicit candidate ordering; rejects unknown and duplicate IDs. Existing default unchanged.
53: asset_delivery.py exports copy-ready templates with provenance, review status, compatibility and ranking diagnostics; JSON or text.
54: Regression tests cover retrieval, cap, review gates, conflicts and export. CI verification pending.

Run: python asset_delivery.py --subject R005 --goal 金粉 --count 3 --format text
JSON output is default. Only research cards are searched. Text output omits diagnostics; use JSON for review. No deployment or paid APIs.
