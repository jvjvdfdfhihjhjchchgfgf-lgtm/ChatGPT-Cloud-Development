import unittest
from seed_studio import catalog, compose

class SeedStudioTests(unittest.TestCase):
    def test_compose(self):
        result = compose("CX009", "CX003", "CX012")
        self.assertEqual(len(result["roles"]), 3)
        self.assertIn("光井圣殿", result["prompt"])
        self.assertEqual(result["roles"]["material"]["id"], "CX012")
    def test_repeat_rejected(self):
        with self.assertRaises(ValueError):
            compose("CX001", "CX001", "CX002")
    def test_unknown_rejected(self):
        with self.assertRaises(ValueError):
            compose("CX001", "CX002", "missing")
    def test_determinism(self):
        self.assertEqual(compose("CX009", "CX003", "CX012"), compose("CX009", "CX003", "CX012"))
    def test_catalog(self):
        self.assertEqual(len(catalog()), 20)
