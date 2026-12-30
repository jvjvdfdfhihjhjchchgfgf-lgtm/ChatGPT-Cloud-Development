import unittest
from director import catalog
from compiler import compile_prompt, evaluate, PROFILES

class CompilerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = catalog()

    def test_profiles(self):
        for profile, settings in PROFILES.items():
            with self.subTest(profile=profile):
                result = compile_prompt(self.records, "D01_1", "D12_2", profile)
                self.assertEqual(result["aspect"], settings[0])
                self.assertTrue(evaluate(result)["structural_pass"])

    def test_provenance(self):
        result = compile_prompt(self.records, "D01_1", "D12_2")
        self.assertEqual([p["asset_id"] for p in result["provenance"]], result["inputs"])
        self.assertTrue(all(p["source_notes"] for p in result["provenance"]))
        self.assertEqual(result, compile_prompt(self.records, "D01_1", "D12_2"))

    def test_reject_invalid(self):
        for a,b,p in [("D01_1","ASTRO_0001","poster"),("missing","D12_2","poster"),("D01_1","D12_2","bad")]:
            with self.subTest(a=a,b=b,p=p), self.assertRaises(ValueError):
                compile_prompt(self.records,a,b,p)

    def test_incomplete(self):
        result = compile_prompt(self.records,"D01_1","D12_2")
        del result["sections"]["光影"]
        self.assertFalse(evaluate(result)["structural_pass"])
