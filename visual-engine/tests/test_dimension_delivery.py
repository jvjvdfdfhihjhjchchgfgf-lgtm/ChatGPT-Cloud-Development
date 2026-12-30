import unittest
from dimension_delivery import deliver, ROLE_BY_DIMENSION
from dimension_engine import CANONICAL_DIMENSIONS
class DimensionDeliveryTests(unittest.TestCase):
    def test_output(self):
        out=deliver("CX009","form",count=3)
        self.assertEqual(out["produced"],3)
        for v in out["variants"]:
            self.assertTrue(v["match"]["supported"])
            self.assertTrue(v["concept"]["checks"]["cross_domain"])
            self.assertIn("structure",v["concept"]["roles"])
    def test_role_map_covers_all_36_dimensions(self):
        self.assertEqual(set(ROLE_BY_DIMENSION), set(CANONICAL_DIMENSIONS))
        result = deliver("CX001", "novelty", count=2)
        self.assertEqual(result["dimension"], "novelty")

    def test_invalid(self):
        with self.assertRaises(ValueError): deliver("CX001","unknown")
        with self.assertRaises(ValueError): deliver("missing","form")
    def test_deterministic(self):
        self.assertEqual(deliver("CX001","light"),deliver("CX001","light"))
