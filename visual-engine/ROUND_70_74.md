# Rounds 70–74
70: Structured review provenance records (reviewer label, date, scope, reference, status, note).
71: Validate identifiers, duplicate records, dates and HTTPS reference syntax.
72: Audit missing provenance across delivered subject and secondary cards.
73: JSON request CLI for reproducible delivery evidence reports.
74: Unit tests for invalid inputs, missing records and non-mutating audit.

Run from visual-engine:
```sh
python evidence_provenance.py --request examples/delivery-request.json --provenance examples/provenance.json
```
Review provenance is optional and separate from existing review status. This report does not change eligibility or authenticate reviewers, URLs or facts. Example is synthetic. No deployment or paid API.
