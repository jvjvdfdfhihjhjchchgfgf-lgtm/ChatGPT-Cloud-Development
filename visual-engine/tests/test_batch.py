import unittest,tempfile
from pathlib import Path
from director import catalog
from deep_research import load,validate,search
from repair import propose,apply_plan
from research_bridge import build
from export_bundle import render
from brief_cli import run
from research_audit import audit
class BatchTests(unittest.TestCase):
    def setUp(self):
        self.records=catalog()
        self.roles={"subject":"D01_1","material":"D12_2"}
        self.tags={"subject":{"lighting":["hard_shadow"]},"material":{"lighting":["shadowless"]}}
    def test_cards(self):
        self.assertEqual(len(load()),3)
        self.assertEqual(len(search(domain="天体物理")),2)
    def test_invalid_card(self):
        with self.assertRaises(ValueError): validate([{}])
    def test_duplicate(self):
        c=load()[0]
        with self.assertRaises(ValueError): validate([c,c])
    def test_proposal(self):
        d=propose(self.records,self.roles,self.tags)
        self.assertEqual(len(d["proposals"]),1)
        out=apply_plan(d,["P1"])
        self.assertNotIn("revised_prompt",d)
        self.assertIn("修正约束",out["revised_prompt"])
    def test_approval(self):
        d=propose(self.records,self.roles,self.tags)
        for ids in (["bad"],["P1","P1"],"P1"):
            with self.assertRaises(ValueError): apply_plan(d,ids)
    def test_bridge(self):
        b=build(self.records,self.roles,self.tags,{"subject":["R002"]},["P1"])
        self.assertEqual(b["research"][0]["card"]["id"],"R002")
        self.assertIn("来源：",render(b))
    def test_invalid_bridge(self):
        for refs in ({"space":["R001"]},{"subject":["bad"]},{"subject":["R001","R001"]}):
            with self.assertRaises(ValueError): build(self.records,self.roles,self.tags,refs)
    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            run({"assignments":self.roles,"tags":{},"research_roles":{"material":["R001"]}},d)
            self.assertTrue((Path(d)/"brief.md").exists())
            self.assertTrue((Path(d)/"brief.json").exists())
    def test_invalid_request(self):
        with self.assertRaises(ValueError): run({},"unused")
    def test_audit(self):
        a=audit()
        self.assertEqual(a["research_cards"],3)
        from core import load_assets
        from pathlib import Path
        self.assertEqual(a["seed_assets"],len(load_assets(Path(__file__).resolve().parents[1] / "assets")))
