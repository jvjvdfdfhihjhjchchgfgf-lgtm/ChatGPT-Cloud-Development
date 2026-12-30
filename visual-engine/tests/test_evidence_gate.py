import unittest
from atom_engine import cards
from evidence_gate import gate,deliver
class GateTests(unittest.TestCase):
    def record(self,cid,status="accepted"):
        return dict(card_id=cid,status=status,reviewer="synthetic",date="2026-12-01",scope="test",reference="https://example.org/test",note="synthetic")
    def test_empty(self):
        self.assertFalse(gate()["eligible"])
    def test_pending(self):
        r=[self.record("R005","pending")]
        self.assertNotIn("R005",gate(r)["eligible"])
        self.assertIn("R005",gate(r,"documented")["eligible"])
    def test_rejected(self):
        self.assertNotIn("R005",gate([self.record("R005","rejected")],"documented")["eligible"])
    def test_subject(self):
        with self.assertRaises(ValueError): deliver({"subject":"R005"})
    def test_override(self):
        with self.assertRaises(ValueError): deliver({"subject":"R005","reviews":[]},[self.record("R005")])
    def test_delivery(self):
        records=[self.record(c["id"]) for c in cards()]
        d=deliver({"subject":"R005","count":3},records)
        self.assertTrue(d["audit"]["structural_pass"])
        self.assertEqual(d["evidence"]["missing_review_cards"],[])
        self.assertEqual(d["delivery"]["produced"],3)
    def test_no_secondary(self):
        d=deliver({"subject":"R005","count":2},[self.record("R005")])
        self.assertEqual(d["delivery"]["produced"],0)
        self.assertEqual(d["audit"]["unfilled"],2)
    def test_mode(self):
        with self.assertRaises(ValueError): gate([],"bad")
