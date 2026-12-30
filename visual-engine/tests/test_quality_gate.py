import unittest
from quality_gate import run
from atom_engine import cards
class QualityTests(unittest.TestCase):
    def setUp(self):
        self.records=[dict(card_id=c["id"],status="accepted",reviewer="synthetic",date="2026-12-01",scope="test",reference="https://example.org/test",note="synthetic") for c in cards()]
    def test_pass(self):
        self.assertTrue(run({"subject":"R005","count":2},self.records)["passed"])
    def test_shortfall(self):
        r=[x for x in self.records if x["card_id"]=="R005"]
        q=run({"subject":"R005","count":2},r)
        self.assertFalse(q["passed"])
        self.assertIn("quantity",q["failed"])
    def test_role_requirement(self):
        q=run({"subject":"R005","count":1},self.records,min_roles=2)
        self.assertFalse(q["checks"]["role_coverage"])
    def test_invalid(self):
        for n in [-1,5,True]:
            with self.assertRaises(ValueError): run({"subject":"R005"},self.records,min_roles=n)
    def test_allow_shortfall(self):
        r=[x for x in self.records if x["card_id"]=="R005"]
        self.assertTrue(run({"subject":"R005"},r,require_full=False,min_roles=0)["passed"])
