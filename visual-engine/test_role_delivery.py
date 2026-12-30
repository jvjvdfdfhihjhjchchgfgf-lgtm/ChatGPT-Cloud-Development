import unittest
from asset_delivery import build
from delivery_eval import evaluate
from path_search import search

class RoleDeliveryTests(unittest.TestCase):
    def test_determinism(self):
        a=build("R005", goals=["光影"])
        b=build("R005", goals=["光影"])
        self.assertEqual(evaluate(a),evaluate(b))
        self.assertTrue(evaluate(a)["structural_pass"])
    def test_normalization(self):
        a=search("R005",role_goals={"lighting":[" Light ","light"]})
        self.assertEqual(a["role_goals"]["lighting"],["light"])
    def test_bad_role(self):
        with self.assertRaises(ValueError): search("R005",role_goals={"bad":["x"]})
    def test_bad_terms(self):
        with self.assertRaises(ValueError): search("R005",role_goals={"space":[""]})
    def test_bad_limits(self):
        for n in [0,11,True,1.5]:
            with self.assertRaises(ValueError): search("R005",max_per_role=n)
    def test_limits(self):
        a=build("R005",count=10,max_per_role=1,max_per_domain=1)
        self.assertTrue(evaluate(a)["structural_pass"])
        self.assertLessEqual(a["produced"],4)
    def test_tamper(self):
        a=build("R005")
        a["templates"][0]["prompt"]=""
        self.assertFalse(evaluate(a)["checks"]["nonempty_prompts"])
    def test_fingerprint(self):
        a=build("R005")
        b=build("R005",goals=["space"])
        self.assertNotEqual(evaluate(a)["sha256"],evaluate(b)["sha256"])
    def test_role_matches(self):
        a=build("R005",role_goals={"lighting":["light"]})
        self.assertTrue(all("role_matches" in t for t in a["templates"]))
    def test_duplicate(self):
        a=build("R005")
        if len(a["templates"])>1:
            a["templates"][1]["secondary_card"]=a["templates"][0]["secondary_card"]
            self.assertFalse(evaluate(a)["checks"]["unique_secondary"])
if __name__=="__main__": unittest.main()
