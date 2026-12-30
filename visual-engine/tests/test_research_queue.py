import json
from pathlib import Path
import tempfile
import unittest

from research_queue import build_queue


class ResearchQueueTests(unittest.TestCase):
    def test_repository_queue_contains_only_uncovered_categories(self):
        result = build_queue()
        self.assertEqual(result["empty_category_count"], 18)
        self.assertEqual(len(result["queue"]), 18)
        self.assertTrue(all(item["current_asset_count"] == 0 for item in result["queue"]))
        self.assertTrue(all(item["counts_as_asset"] is False for item in result["queue"]))
        self.assertTrue(all(item["status"] == "queued" for item in result["queue"]))

    def test_covered_category_is_not_queued(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "research").mkdir()
            (root / "research" / "taxonomy.json").write_text(json.dumps([
                {"domain_id": "D1", "domain": "dom", "categories": [
                    {"category_id": "C1", "name": "covered"},
                    {"category_id": "C2", "name": "empty"},
                ]}
            ]), encoding="utf-8")
            (root / "research" / "asset-categories.json").write_text(json.dumps({"A1": "C1"}), encoding="utf-8")
            result = build_queue(root)
        self.assertEqual([item["category_id"] for item in result["queue"]], ["C2"])

    def test_invalid_input_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises((OSError, ValueError, json.JSONDecodeError)):
                build_queue(Path(tmp))


if __name__ == "__main__":
    unittest.main()
