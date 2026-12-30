import unittest
from path_search import search

class SearchTests(unittest.TestCase):
    def test_pool(self):
        r=search("R005",count=5)
        self.assertGreater(r["eligible_cards"],0)
        self.assertEqual(r["candidate_paths"],r["searched_cards"]*4)
        self.assertEqual(r["produced"],5)
    def test_unique(self):
        r=search("R005",count=8)
        self.assertEqual(len({p["secondary_card"] for p in r["paths"]}),r["produced"])
        self.assertEqual(r["produced"],min(8,r["eligible_cards"]))
        self.assertEqual(r,search("R005",count=8))
    def test_limit(self):
        r=search("R005",count=5,pool_limit=2)
        self.assertTrue(r["pool_truncated"])
        self.assertEqual(r["produced"],2)
    def test_goal(self):
        r=search("R005",goals=["材质"],count=1,weights={"goal":100,"diversity":0,"evidence":0})
        self.assertEqual(r["paths"][0]["role"],"material")
    def test_hard_conflict(self):
        r=search("R005",count=1,tags={"R005":{"lighting":["hard_shadow","shadowless"]}})
        self.assertEqual(r["produced"],0)
        self.assertEqual(r["hard_excluded"],r["candidate_paths"])
    def test_warning(self):
        r=search("R005",count=1,tags={"R005":{"material":["transparent","opaque"]}})
        self.assertEqual(r["produced"],1)
        self.assertTrue(r["paths"][0]["compatibility"]["findings"])
    def test_review_gate(self):
        with self.assertRaises(ValueError): search("R005",require_accepted=True)
        r=search("R005",reviews=[{"card_id":"R005","status":"accepted","note":"test"}],require_accepted=True)
        self.assertEqual(r["produced"],0)
    def test_invalid(self):
        for kw in ({"count":0},{"pool_limit":0},{"tags":{"missing":{}}},{"goals":"light"},{"require_accepted":1}):
            with self.assertRaises(ValueError): search("R005",**kw)
    def test_rejected(self):
        with self.assertRaises(ValueError):
            search("R005",reviews=[{"card_id":"R005","status":"rejected","note":"test"}])
    def test_diagnostics(self):
        r=search("R005",count=2)
        for p in r["paths"]:
            self.assertTrue(p["warnings"])
            self.assertTrue(p["provenance"])
            self.assertTrue(0 <= p["ranking"]["score"] <= 1)
