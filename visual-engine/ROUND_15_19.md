# Rounds 15–19
15. Add three source-linked research cards (thin-film interference, rib vault, dragonfly wing venation). Links are references, not independently verified claims.
16. Extract atomic visual features with card ID, source and limits (atom_engine.py).
17. Compose distinct-domain research cards by explicit role (atom_composer.py).
18. Compile role-aware prompt in poster, concept and product profiles; retain provenance.
19. Evaluate structural integrity and test invalid inputs; no aesthetic score.
Run from visual-engine:
```sh
python -m unittest discover -s tests -v
python atom_composer.py --role subject=R005 --role material=R004 --profile poster
```
Research cards are not independently reviewed; no paid API, deployment or image generation. Existing seed assets remain separate.
