import unittest
from director import catalog, lookup, compose


class DirectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = catalog()

    def test_lookup(self):
        hits = lookup(self.records, "引力透镜")
        self.assertEqual({x["asset_id"] for x in hits}, {"ASTRO_0001", "D01_1"})
        self.assertTrue(all(x["category_id"] for x in hits))
        self.assertEqual(lookup(self.records, "not-a-real-term"), [])

    def test_source_filter(self):
        hits = lookup(self.records, sourced=True)
        self.assertEqual(len(hits), 4)
        self.assertTrue(all(x["source_notes"] for x in hits))
        self.assertEqual(lookup(self.records, domain="未来科幻", sourced=True), [])

    def test_composition(self):
        result = compose(self.records, "D01_1", "D12_2")
        self.assertEqual(result["type"], "creative_sketch")
        self.assertEqual([x["asset_id"] for x in result["inputs"]], ["D01_1", "D12_2"])
        self.assertTrue(all(x["source_notes"] for x in result["inputs"]))
        self.assertEqual(result, compose(self.records, "D01_1", "D12_2"))

    def test_invalid_composition(self):
        with self.assertRaises(ValueError):
            compose(self.records, "D01_1", "ASTRO_0001")
        with self.assertRaises(ValueError):
            compose(self.records, "missing", "D12_2")
