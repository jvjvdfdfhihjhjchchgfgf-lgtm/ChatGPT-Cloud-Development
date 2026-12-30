# Rounds 60–64
60: explicit role-goal lexical matching on research-card fields; normalized unique terms.
61: optional per-role and per-domain hard caps in greedy search.
62: delivery API and CLI expose role goals and caps; shortfalls remain visible.
63: deterministic structural audit and canonical JSON SHA256 fingerprint (delivery_eval.py).
64: regression tests for limits, repeatability, invalid inputs and tampering.
No semantic understanding, independent research verification or aesthetic evaluation. Caps may underfill; greedy search does not guarantee a globally optimal solution. No deployment or paid API.
Example: python asset_delivery.py --subject R005 --max-per-role 1 --max-per-domain 1
For audit: python delivery_eval.py --request request.json (JSON object with subject and optional build arguments).
