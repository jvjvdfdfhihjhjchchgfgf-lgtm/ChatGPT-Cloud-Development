# Rounds 75–94
75–79: opt-in provenance eligibility gate. Accepted mode requires declared accepted status; documented mode permits pending but not rejected. Subject must qualify. No automatic fact verification.
80–84: canonical delivery manifest and comparison, prompt and delivery hashes.
85–89: quality policy checks quantity, role coverage, structural integrity and declared provenance.
90–94: deterministic JSON delivery bundle with quality report and manifest, CLI and regression tests.

Run from visual-engine:
```sh
python delivery_bundle.py --request examples/delivery-request.json --provenance examples/provenance.json --output build/gated
```
The empty example provenance intentionally cannot pass the subject gate. Supply genuine review records before using the gate. Synthetic test records are not real reviews. No deployment or paid APIs.
