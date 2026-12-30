import unittest,tempfile,json
from pathlib import Path
from delivery_bundle import bundle,write_bundle
from atom_engine import cards
class BundleTests(unittest.TestCase):
    def setUp(self):
        self.records=[dict(card_id=c["id"],status="accepted",reviewer="synthetic",date="2026-12-01",scope="test",reference="https://example.org/test",note="synthetic") for c in cards()]
    def test_files(self):
        b=bundle({"subject":"R005","count":2},self.records)
        with tempfile.TemporaryDirectory() as d:
            write_bundle(b,d)
            self.assertEqual(sorted(p.name for p in Path(d).iterdir()),sorted(b))
            self.assertEqual(json.loads((Path(d)/"manifest.json").read_text()),b["manifest.json"])
    def test_deterministic(self):
        a=bundle({"subject":"R005","count":2},self.records)
        b=bundle({"subject":"R005","count":2},self.records)
        self.assertEqual(a,b)
    def test_shortfall(self):
        b=bundle({"subject":"R005"},[r for r in self.records if r["card_id"]=="R005"])
        self.assertFalse(b["quality.json"]["passed"])
    def test_path(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): write_bundle({"../escape":{}},d)
