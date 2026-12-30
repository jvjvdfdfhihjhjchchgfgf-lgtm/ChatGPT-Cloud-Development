import unittest
from creative_planner import plan
from diversity import select
from evidence_review import audit
from production import produce

class ProductionTests(unittest.TestCase):
    def test_pending_default(self):
        self.assertTrue(all(r["status"] == "pending" for r in audit()))
    def test_bad_reviews(self):
        for r in [[{"card_id":"bad","status":"accepted","note":"x"}],
                  [{"card_id":"R001","status":"accepted","note":""}]]:
            with self.assertRaises(ValueError): audit(r)
    def test_duplicate(self):
        r={"card_id":"R001","status":"accepted","note":"manual"}
        with self.assertRaises(ValueError): audit([r,r])
    def test_selection(self):
        v=plan("R005",count=10)["variants"]
        self.assertEqual(len(select(v+v, 10)),len(v))
        self.assertEqual(select(v,3),select(v,3))
    def test_gate(self):
        with self.assertRaises(ValueError): produce("R005",require_accepted=True)
    def test_rejection(self):
        r=[{"card_id":"R001","status":"rejected","note":"test"}]
        result=produce("R005",count=10,reviews=r)
        self.assertNotIn("R001",[t["secondary_card"] for t in result["templates"]])
    def test_acceptance(self):
        r=[{"card_id":i,"status":"accepted","note":"test"} for i in ("R005","R001")]
        result=produce("R005",count=3,reviews=r,require_accepted=True)
        self.assertEqual(result["produced"],1)
        self.assertEqual(result["templates"][0]["secondary_card"],"R001")
    def test_pipeline(self):
        result=produce("R005",count=3)
        self.assertEqual(result["produced"],3)
        self.assertTrue(all(t["structural_pass"] for t in result["templates"]))
    def test_count(self):
        with self.assertRaises(ValueError): produce("R005",count=0)
    def test_rejected_subject(self):
        with self.assertRaises(ValueError):
            produce("R005", reviews=[{"card_id":"R005","status":"rejected","note":"test"}])
