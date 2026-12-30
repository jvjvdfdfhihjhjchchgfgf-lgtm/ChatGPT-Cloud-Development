# Rounds 20–24
20. Deterministic cross-domain candidate selection by keyword and stable ID.
21. Role rotation and explicit strategy metadata; not semantic reasoning.
22. Distinct candidate variants with provenance and reproducibility.
23. Copy-ready master template export in JSON or text.
24. Structural checks and regression tests; not aesthetic evaluation.

Run from visual-engine:
```sh
python creative_planner.py --subject R005 --keyword 珐琅 --count 3
python master_template.py --subject R005 --profile poster --count 3 --format text
python -m unittest discover -s tests -v
```
Research sources remain unreviewed. No deployment or paid API.
