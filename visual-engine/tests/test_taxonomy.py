import json
import unittest
from pathlib import Path
from core import load_assets

ROOT = Path(__file__).resolve().parents[1]

class TaxonomyTests(unittest.TestCase):
    def test_domains(self):
        domains = json.loads((ROOT / "research/domains.json").read_text(encoding="utf-8"))
        self.assertEqual(len(domains), 20)
        names = {d["domain"] for d in domains}
        self.assertEqual(len(names), 20)
        assets = load_assets(ROOT / "assets")
        seeds = [a for a in assets if a["source_type"] == "research_seed"]
        self.assertEqual(len(seeds), 40)
        self.assertEqual({a["domain"] for a in seeds}, names)
        for name in names:
            self.assertEqual(sum(a["domain"] == name for a in seeds), 2)
