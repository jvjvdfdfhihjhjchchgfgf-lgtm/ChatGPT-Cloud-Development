import unittest
from compatibility import analyze
from path_diagnostics import diagnose

class DiagnosticTests(unittest.TestCase):
    def test_origins(self):
        r=analyze({"subject":{"lighting":["hard_shadow"]},"material":{"lighting":["shadowless"]}})
        self.assertTrue(r["has_errors"])
        self.assertEqual(r["findings"][0]["origins"]["hard_shadow"], ["subject"])
    def test_warning(self):
        r=analyze({"subject":{"material":["transparent","opaque"]}})
        self.assertFalse(r["has_errors"])
        self.assertEqual(len(r["findings"]),1)
    def test_invalid(self):
        for x in ([], {"subject":{"lighting":"hard_shadow"}}):
            with self.assertRaises(ValueError): analyze(x)
    def test_unknown_coverage(self):
        r=diagnose({"subject":"R005","count":2})
        self.assertTrue(all(t["compatibility"]["coverage"]=="not_provided" for t in r["templates"]))
    def test_tags(self):
        b={"subject":"R005","count":2}
        card=diagnose(b)["templates"][0]["secondary_card"]
        r=diagnose(b,tags={card:{"subject":{"lighting":["hard_shadow","shadowless"]}}})
        self.assertTrue(r["templates"][0]["compatibility"]["has_errors"])
        self.assertIn("需人工", " ".join(r["templates"][0]["diagnostics"]))
    def test_unknown_card(self):
        with self.assertRaises(ValueError): diagnose({"subject":"R005"},tags={"missing":{}})
