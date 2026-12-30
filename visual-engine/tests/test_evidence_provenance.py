import unittest
from atom_engine import cards
from asset_delivery import build
from evidence_provenance import audit_provenance,delivery_evidence

class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.cid=cards()[0]["id"]
        self.r=dict(card_id=self.cid,reviewer="synthetic reviewer",date="2026-12-01",scope="claim",reference="https://example.org/review",status="pending",note="synthetic")
    def test_empty(self):
        self.assertIn(self.cid,audit_provenance()["missing"])
    def test_valid(self):
        a=audit_provenance([self.r])
        self.assertNotIn(self.cid,a["missing"])
        self.assertEqual(a["records"][0]["status"],"pending")
    def test_duplicate(self):
        with self.assertRaises(ValueError): audit_provenance([self.r,self.r])
    def test_invalid(self):
        for k,v in [("date","2026-02-30"),("reference","http://example.org"),("status","verified"),("reviewer",""),("card_id","missing")]:
            with self.subTest(k=k), self.assertRaises(ValueError): audit_provenance([dict(self.r,**{k:v})])
    def test_delivery(self):
        d=build("R005",count=2)
        report=delivery_evidence(d)
        self.assertEqual(len(report["templates"]),d["produced"])
        self.assertIn("R005",report["missing_review_cards"])
    def test_no_mutation(self):
        d=build("R005",count=1)
        import copy
        original=copy.deepcopy(d)
        delivery_evidence(d,[self.r])
        self.assertEqual(d,original)
