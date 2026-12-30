import unittest
from dimension_delivery import deliver
class DimensionDeliveryTests(unittest.TestCase):
    def test_output(self):
        out=deliver("CX009","form",count=3)
        self.assertEqual(out["produced"],3)
        for v in out["variants"]:
            self.assertTrue(v["match"]["supported"])
            self.assertTrue(v["concept"]["checks"]["cross_domain"])
            self.assertIn("structure",v["concept"]["roles"])
    def test_invalid(self):
        with self.assertRaises(ValueError): deliver("CX001","unknown")
        with self.assertRaises(ValueError): deliver("missing","form")
    def test_deterministic(self):
        self.assertEqual(deliver("CX001","light"),deliver("CX001","light"))
