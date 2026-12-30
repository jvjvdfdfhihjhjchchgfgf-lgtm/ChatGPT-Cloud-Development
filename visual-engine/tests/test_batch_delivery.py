import unittest,tempfile,zipfile
from pathlib import Path
from atom_engine import cards
from batch_delivery import build_batch,write_zip
class BatchTests(unittest.TestCase):
    def setUp(self):
        self.rows=[dict(card_id=c["id"],status="accepted",reviewer="synthetic",date="2026-12-01",
            scope="poster",reference="https://example.org/test",note="synthetic") for c in cards()]
        self.jobs=[{"id":"b","request":{"subject":"R005","count":2}},
                   {"id":"a","request":{"subject":"R005","count":1}}]
    def test_success(self):
        p=build_batch(self.jobs,self.rows,"poster")
        self.assertTrue(p["summary.json"]["passed"])
        self.assertIn("a/result.json",p)
    def test_order(self):
        self.assertEqual(build_batch(self.jobs,self.rows,"poster"),
            build_batch(self.jobs[::-1],self.rows[::-1],"poster"))
    def test_failure(self):
        p=build_batch(self.jobs,self.rows,"other")
        self.assertFalse(p["summary.json"]["passed"])
        self.assertIn("a/diagnostic.json",p)
    def test_zip(self):
        p=build_batch(self.jobs,self.rows,"poster")
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/"a.zip"; b=Path(d)/"b.zip"
            self.assertEqual(write_zip(p,a),write_zip(p,b))
            with zipfile.ZipFile(a) as z: self.assertIsNone(z.testzip())
    def test_duplicate(self):
        with self.assertRaises(ValueError): build_batch(self.jobs+self.jobs,self.rows,"poster")
    def test_path(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): write_zip({"../x":{}},Path(d)/"x.zip")
    def test_invalid_request(self):
        p=build_batch([{"id":"a","request":{"subject":"R005","count":-1}}],self.rows,"poster")
        self.assertFalse(p["summary.json"]["passed"])
