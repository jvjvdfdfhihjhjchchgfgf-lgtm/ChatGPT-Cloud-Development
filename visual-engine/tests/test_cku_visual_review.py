from pathlib import Path
import tempfile
import unittest

from cku_visual_review import promotable, read_decisions, record_decision


class CkuVisualReviewTests(unittest.TestCase):
    def test_human_accept_is_promotable_but_ai_is_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decisions.jsonl"
            ai = record_decision("CVA-001", "accept", "auto-editor", "looks complete", "ai_assisted", path)
            self.assertFalse(ai["promoted"])
            self.assertEqual(promotable(path), [])
            human = record_decision("CVA-001", "accept", "curator-a", "checked source and prompt", "human", path)
            self.assertTrue(human["decision_id"].startswith("DEC-CVA-001-"))
            self.assertEqual(len(read_decisions(path)), 2)
            self.assertEqual(len(promotable(path)), 1)
            self.assertEqual(promotable(path)[0]["reviewer"], "curator-a")

    def test_reject_is_not_promotable(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decisions.jsonl"
            record_decision("CVA-001", "reject", "curator-a", "not visually specific", "human", path)
            self.assertEqual(promotable(path), [])

    def test_invalid_decision_inputs_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decisions.jsonl"
            with self.assertRaises(ValueError):
                record_decision("missing", "accept", "curator", "reason", "human", path)
            with self.assertRaises(ValueError):
                record_decision("CVA-001", "maybe", "curator", "reason", "human", path)
            with self.assertRaises(ValueError):
                record_decision("CVA-001", "accept", "", "reason", "human", path)
            with self.assertRaises(ValueError):
                record_decision("CVA-001", "accept", "curator", "reason", "robot", path)


if __name__ == "__main__":
    unittest.main()
