import unittest
from concept_search import generate

class ConceptSearchTests(unittest.TestCase):
    def test_variants(self):
        out=generate("CX009",keywords=["珐琅"],count=3)
        self.assertEqual(out["produced"],3)
        self.assertEqual(out["variants"][0]["secondary_id"],"CX012")
        self.assertEqual(out,generate("CX009",keywords=["珐琅"],count=3))
    def test_invalid(self):
        for args in [("missing",),("CX001","poster",[],0),("CX001","poster",[""])]:
            with self.assertRaises(ValueError): generate(*args)
    def test_domains(self):
        out=generate("CX001",count=20)
        for v in out["variants"]:
            self.assertNotEqual(v["concept"]["provenance"][0]["domain"],
                                v["concept"]["provenance"][1]["domain"])


class MechanismTests(unittest.TestCase):
    def test_variants_carry_explained_mechanism_and_distinct_axes(self):
        out = generate("CX009", keywords=["珐琅"], count=4)
        axes = [v["variation_axis"] for v in out["variants"]]
        self.assertEqual(len(set(axes)), 4)
        for v in out["variants"]:
            self.assertIn("mechanism", v)
            self.assertTrue(v["mechanism"]["explanation"])
            self.assertTrue(v["mechanism"]["derivation_boundary"])
            self.assertIn("supported_by", v["mechanism"])
