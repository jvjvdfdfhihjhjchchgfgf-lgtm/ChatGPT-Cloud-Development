import unittest
from retrieval import retrieve
from asset_delivery import build

class RetrievalEligibilityTests(unittest.TestCase):
    def test_rejected_excluded_before_cap(self):
        reviews=[{"card_id":"R008","status":"rejected","note":"test"}]
        self.assertNotIn("R008",[r["card_id"] for r in retrieve("R005",["金粉"],reviews)])
        r=build("R005",goals=["金粉"],reviews=reviews,pool_limit=1)
        self.assertNotEqual(r["templates"][0]["secondary_card"],"R008")
    def test_accepted_gate(self):
        reviews=[{"card_id":i,"status":"accepted","note":"test"} for i in ["R005","R008"]]
        r=build("R005",goals=["金粉"],reviews=reviews,require_accepted=True)
        self.assertEqual([x["card_id"] for x in r["retrieval"]],["R008"])
        self.assertEqual(r["produced"],1)
        self.assertEqual(r["coverage"]["unfilled"],4)
    def test_multi_goal(self):
        rows=retrieve("R005",["金粉","漆黑"," 金粉 "])
        self.assertEqual(rows[0]["card_id"],"R008")
        self.assertEqual(rows[0]["score"],2)
        self.assertIn("atoms",rows[0]["match_fields"]["金粉"])
    def test_coverage(self):
        r=build("R005",count=3)
        self.assertEqual(r["coverage"]["unique_secondary_cards"],r["produced"])
        self.assertEqual(r["coverage"]["unfilled"],0)
    def test_subject_gate(self):
        with self.assertRaises(ValueError): retrieve("R005",require_accepted=True)
        with self.assertRaises(ValueError): retrieve("R005",require_accepted=1)
