import unittest
from research_enrichment import load,enrich
class EnrichmentTests(unittest.TestCase):
    def test_links(self):
        self.assertEqual(len(load()),3)
        out=enrich({"subject":"CX001","structure":"CX003","material":"CX012"})
        self.assertTrue(all(x["cards"] for x in out["research_links"]))
    def test_missing_coverage(self):
        out=enrich({"subject":"CX009","material":"CX012"})
        self.assertEqual(out["research_links"][0]["cards"],[])
    def test_invalid(self):
        with self.assertRaises(ValueError): enrich({"subject":"missing","material":"CX012"})
