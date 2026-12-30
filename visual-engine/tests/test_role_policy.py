import unittest
from role_policy import normalize,assess
from asset_delivery import build
from atom_engine import cards
class PolicyTests(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize({"space":{"require":[" A ","a"]}})["space"]["require"],["a"])
    def test_invalid(self):
        for p in [{"bad":{}},{"space":{"require":[""]}},{"space":{"require":["x"],"exclude":["X"]}}]:
            with self.assertRaises(ValueError): normalize(p)
    def test_missing(self):
        c=cards()[0]
        self.assertFalse(assess(c,"space",normalize({"space":{"require":["unlikely_token_zz"]}}))["eligible"])
    def test_exclude(self):
        c=cards()[0]
        self.assertFalse(assess(c,"space",normalize({"space":{"exclude":[c["name"]]}}))["eligible"])
    def test_gate(self):
        d=build("R005",role_policy={r:{"require":["unlikely_token_zz"]} for r in ("material","structure","lighting","space")})
        self.assertEqual(d["produced"],0)
        self.assertGreater(d["search_diagnostics"]["policy_excluded_paths"],0)
    def test_default(self):
        d=build("R005")
        self.assertGreater(d["produced"],0)
        self.assertTrue(all(t["role_policy"]["eligible"] for t in d["templates"]))
