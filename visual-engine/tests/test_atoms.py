import unittest
from atom_engine import cards,extract
from atom_composer import compose,evaluate
class AtomTests(unittest.TestCase):
    def test_catalog(self):
        self.assertGreaterEqual(len(cards()),9)
        self.assertTrue({'R001','R002','R003','R004','R005','R006','R007','R008','R009'} <= {c['id'] for c in cards()})
    def test_provenance(self):
        a=extract(["R004"])[0]
        self.assertTrue(a["source"].startswith("https://"))
        self.assertTrue(a["limit"])
    def test_invalid(self):
        for ids in ([],["bad"],["R001","R001"]):
            with self.assertRaises(ValueError): extract(ids)
    def test_compose(self):
        r=compose({"subject":"R005","material":"R004"})
        self.assertTrue(evaluate(r)["structural_pass"])
        self.assertEqual(len(r["provenance"]),4)
    def test_domains(self):
        with self.assertRaises(ValueError): compose({"subject":"R002","space":"R003"})
    def test_roles(self):
        with self.assertRaises(ValueError): compose({"material":"R001","space":"R004"})
        with self.assertRaises(ValueError): compose({"subject":"R001","space":"R001"})
    def test_profiles(self):
        for profile in ("poster","concept","product"):
            self.assertTrue(evaluate(compose({"subject":"R005","lighting":"R004"},profile))["structural_pass"])
    def test_tampered(self):
        r=compose({"subject":"R005","space":"R004"})
        r["provenance"][0]["source"]=""
        self.assertFalse(evaluate(r)["structural_pass"])
