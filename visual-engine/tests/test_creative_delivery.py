import unittest,tempfile,json
from pathlib import Path
from creative_delivery import deliver,export
class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.brief={"subject":"CX009","goal":"光井圣殿海报","keywords":["珐琅"],"count":3}
    def test_delivery(self):
        out=deliver(self.brief)
        self.assertEqual(len(out["templates"]),3)
        self.assertIn("光井圣殿海报",out["templates"][0]["prompt"])
        self.assertTrue(out["templates"][0]["research_links"])
        self.assertFalse(out["templates"][0]["checks"]["source_links_complete"])
    def test_invalid(self):
        for b in ({},{"subject":"CX001"},{"subject":"CX001","goal":" "},{"subject":"CX001","goal":"x","extra":1}):
            with self.assertRaises(ValueError): deliver(b)
    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            out=export(self.brief,d)
            self.assertEqual(json.loads((Path(d)/"concepts.json").read_text(encoding="utf-8")),out)
            self.assertTrue((Path(d)/"concepts.md").exists())
            with self.assertRaises(ValueError): export(self.brief,d)
