import unittest
from delivery_manifest import digest,manifest,compare
from evidence_gate import deliver
from atom_engine import cards

class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.records=[dict(card_id=c["id"],status="accepted",reviewer="synthetic",date="2026-12-01",scope="test",reference="https://example.org/test",note="synthetic") for c in cards()]
        self.request={"subject":"R005","count":2}
    def test_stable(self):
        a=manifest(deliver(self.request,self.records))
        b=manifest(deliver(self.request,list(reversed(self.records))))
        self.assertEqual(a,b)
        self.assertTrue(compare(a,b)["identical"])
    def test_changed(self):
        a=manifest(deliver(self.request,self.records))
        b=manifest(deliver(dict(self.request,count=1),self.records))
        self.assertIn("requested",compare(a,b)["changed_fields"])
    def test_digest(self):
        self.assertEqual(digest({"a":1,"b":2}),digest({"b":2,"a":1}))
        self.assertNotEqual(digest("a"),digest("b"))
    def test_schema(self):
        with self.assertRaises(ValueError): compare({}, {})
    def test_prompt_hash(self):
        m=manifest(deliver(self.request,self.records))
        self.assertEqual(len(m["templates"][0]["prompt_sha256"]),64)
