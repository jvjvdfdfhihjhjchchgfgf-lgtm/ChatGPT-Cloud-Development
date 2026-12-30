import unittest
from director import catalog
from role_composer import compose_roles, evaluate

class RoleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = catalog()
        cls.a = cls.records[0]
        cls.b = next(x for x in cls.records if x["domain"] != cls.a["domain"])
        cls.c = next(x for x in cls.records if x["domain"] not in (cls.a["domain"], cls.b["domain"]))

    def test_roles_and_provenance(self):
        a = {"subject": self.a["asset_id"], "material": self.b["asset_id"], "space": self.c["asset_id"]}
        out = compose_roles(self.records, a)
        self.assertTrue(out["evaluation"]["structural_pass"])
        self.assertEqual(len(out["provenance"]), 3)
        self.assertEqual(out, compose_roles(self.records, a))

    def test_missing_subject(self):
        with self.assertRaises(ValueError):
            compose_roles(self.records, {"material": self.a["asset_id"], "space": self.b["asset_id"]})

    def test_duplicate_asset(self):
        with self.assertRaises(ValueError):
            compose_roles(self.records, {"subject": self.a["asset_id"], "material": self.a["asset_id"]})

    def test_unknown_role_and_id(self):
        for key, val in [("invalid", self.b["asset_id"]), ("material", "missing")]:
            with self.assertRaises(ValueError):
                compose_roles(self.records, {"subject": self.a["asset_id"], key: val})

    def test_same_domain(self):
        b = next(x for x in self.records if x["domain"] == self.a["domain"] and x["asset_id"] != self.a["asset_id"])
        with self.assertRaises(ValueError):
            compose_roles(self.records, {"subject": self.a["asset_id"], "material": b["asset_id"]})

    def test_tampered_provenance(self):
        out = compose_roles(self.records, {"subject": self.a["asset_id"], "lighting": self.b["asset_id"]})
        out["provenance"][0]["asset_id"] = "wrong"
        self.assertFalse(evaluate(out)["structural_pass"])

    def test_missing_features(self):
        a = dict(self.a, visual_features=[])
        with self.assertRaises(ValueError):
            compose_roles([a, self.b], {"subject": a["asset_id"], "material": self.b["asset_id"]})
