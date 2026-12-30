import unittest
from retrieval import retrieve
from asset_delivery import build
from path_search import search

class DeliveryTests(unittest.TestCase):
    def test_retrieval(self):
        rows=retrieve("R005",["金粉"])
        self.assertEqual(rows[0]["card_id"],"R008")
        self.assertEqual(rows[0]["matched_goals"],["金粉"])
        self.assertNotIn("R005",[r["card_id"] for r in rows])
    def test_order_limit(self):
        r=build("R005",goals=["金粉"],count=1,pool_limit=1)
        self.assertEqual(r["templates"][0]["secondary_card"],"R008")
        self.assertTrue(r["search_diagnostics"]["pool_truncated"])
    def test_export(self):
        r=build("R005",count=3)
        self.assertEqual(r["produced"],3)
        for t in r["templates"]:
            self.assertTrue(t["provenance"])
            self.assertIn("视觉工程母模板",t["prompt"])
            self.assertTrue(t["warnings"])
    def test_review_gate(self):
        with self.assertRaises(ValueError): build("R005",require_accepted=True)
        r=build("R005",reviews=[{"card_id":"R005","status":"accepted","note":"test"}],require_accepted=True)
        self.assertEqual(r["produced"],0)
    def test_invalid(self):
        for order in [["missing"],["R005","R005"],"R005"]:
            with self.assertRaises(ValueError): search("R005",candidate_order=order)
        with self.assertRaises(ValueError): retrieve("R005",[""])
    def test_conflict(self):
        r=build("R005",tags={"R005":{"lighting":["hard_shadow","shadowless"]}})
        self.assertEqual(r["produced"],0)
        self.assertGreater(r["search_diagnostics"]["hard_excluded"],0)
    def test_new_cards(self):
        ids={r["card_id"] for r in retrieve("R005")}
        self.assertTrue({"R007","R008","R009"} <= ids)
