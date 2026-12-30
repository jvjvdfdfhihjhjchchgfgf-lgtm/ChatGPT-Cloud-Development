import unittest
from constrained_composer import compose_reviewed
from director import catalog

class ConstraintTests(unittest.TestCase):
    def setUp(self):
        self.records = catalog()
        self.roles = {"subject": "D01_1", "material": "D12_2"}
    def test_origin(self):
        x = compose_reviewed(self.records, self.roles, {"subject":{"lighting":["hard_shadow"]}, "material":{"lighting":["shadowless"]}})
        f = x["constraint_review"]["findings"][0]
        self.assertEqual(f["origins"]["hard_shadow"], ["subject"])
        self.assertEqual(f["origins"]["shadowless"], ["material"])
        self.assertTrue(x["constraint_review"]["has_errors"])
        self.assertTrue(f["repair_plan"])
    def test_preserves_original(self):
        x = compose_reviewed(self.records, self.roles, {})
        self.assertEqual(x["composition"]["assignments"], self.roles)
        self.assertFalse(x["constraint_review"]["findings"])
    def test_unassigned(self):
        with self.assertRaises(ValueError):
            compose_reviewed(self.records, self.roles, {"space":{}})
    def test_invalid_tags(self):
        with self.assertRaises(ValueError):
            compose_reviewed(self.records, self.roles, {"subject":{"material":"opaque"}})
    def test_same_role_conflict(self):
        x = compose_reviewed(self.records, self.roles, {"subject":{"material":["opaque","transparent"]}})
        self.assertEqual(x["constraint_review"]["findings"][0]["origins"]["opaque"], ["subject"])
        self.assertFalse(x["constraint_review"]["has_errors"])

if __name__ == "__main__":
    unittest.main()
