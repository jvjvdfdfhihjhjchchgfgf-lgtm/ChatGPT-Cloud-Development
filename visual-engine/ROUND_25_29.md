# Rounds 25–29
25. Diversity selection: prefer new domains and roles at equal keyword score.
26. Suppress duplicate secondary cards.
27. Separate caller-supplied review records from research cards; default pending.
28. Evidence-gated production pipeline with structural checks and provenance.
29. Regression tests and artifact demo.

Run from visual-engine:
```sh
python production.py --subject R005 --count 3
python -m unittest discover -s tests -v
```
Review records: JSON array of {card_id, status: pending|accepted|rejected, note}.
--require-accepted requires accepted subject and secondary cards. Status is supplied by caller, not independently verified. Diversity is a deterministic heuristic; no aesthetic scoring, deployment or paid API.
