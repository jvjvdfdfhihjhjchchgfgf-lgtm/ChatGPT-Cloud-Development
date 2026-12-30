import unittest
from atom_engine import cards
from scoped_delivery import scoped_records,run,diagnose

class ScopedTests(unittest.TestCase):
    def setUp(self):
        self.rows=[dict(card_id=c["id"],status="accepted",reviewer="synthetic",
            date="2026-12-01",scope="poster",reference="https://example.org/test",
            note="synthetic") for c in cards()]
        self.req={"subject":"R005","count":2}
    def test_exact(self):
        a,b=scoped_records(self.rows,"poster")
        self.assertEqual(len(a),len(self.rows))
        self.assertEqual(b,[])
        a,b=scoped_records(self.rows,"Poster")
        self.assertEqual(a,[])
        self.assertIn("R005",b)
    def test_scope_failure(self):
        self.assertEqual(diagnose(self.req,self.rows,"other")["reason"],"scope_mismatch")
        with self.assertRaises(ValueError): run(self.req,self.rows,"other")
    def test_success(self):
        a=run(self.req,self.rows,"poster")
        self.assertTrue(a["quality"]["passed"])
        self.assertEqual(a,run(self.req,list(reversed(self.rows)),"poster"))
    def test_missing(self):
        self.assertEqual(diagnose(self.req,[],"poster")["reason"],"missing_or_ineligible_review")
    def test_invalid(self):
        for scope in ("",None," "):
            with self.assertRaises(ValueError): scoped_records(self.rows,scope)
    def test_pending(self):
        self.rows[0]["status"]="pending"
        self.assertNotIn(self.rows[0]["card_id"],diagnose(self.req,self.rows,"poster")["gate"]["eligible"])
    def test_invalid_record(self):
        self.rows[0]["scope"]=""
        with self.assertRaises(ValueError): scoped_records(self.rows,"poster")
