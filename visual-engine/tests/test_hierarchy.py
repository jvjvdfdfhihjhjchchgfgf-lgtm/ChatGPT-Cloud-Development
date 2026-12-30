import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class HierarchyTests(unittest.TestCase):
    def test_hierarchy(self):
        domains = json.loads((ROOT / "research/domains.json").read_text(encoding="utf-8"))
        taxonomy = json.loads((ROOT / "research/taxonomy.json").read_text(encoding="utf-8"))
        self.assertEqual({d["domain"] for d in domains}, {d["domain"] for d in taxonomy})
        ids = set()
        for d in taxonomy:
            self.assertGreaterEqual(len(d["categories"]), 3)
            for c in d["categories"]:
                self.assertTrue(c["name"])
                self.assertNotIn(c["category_id"], ids)
                ids.add(c["category_id"])
        self.assertEqual(len(ids), 60)
