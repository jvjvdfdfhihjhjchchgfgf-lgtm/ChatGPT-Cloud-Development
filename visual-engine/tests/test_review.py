import unittest
from review import evidence_level, assess
from director import catalog
from role_composer import compose_roles

class ReviewTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(evidence_level([]), "unsubstantiated")
    def test_incomplete(self):
        self.assertEqual(evidence_level([{"url":"x","fact":"y"}]), "unsubstantiated")
    def test_documented_not_verified(self):
        self.assertEqual(evidence_level([{"url":"x","fact":"y","limit":"z"}]), "documented")
    def test_coverage(self):
        records = catalog()
        a = next(x for x in records if x["asset_id"] == "D01_1")
        b = next(x for x in records if x["domain"] != a["domain"] and not x["source_notes"])
        out = assess(compose_roles(records, {"subject":a["asset_id"], "material":b["asset_id"]}))
        self.assertEqual(out["total_roles"], 2)
        self.assertEqual(out["documented_roles"], 1)
        self.assertTrue(out["flags"])
