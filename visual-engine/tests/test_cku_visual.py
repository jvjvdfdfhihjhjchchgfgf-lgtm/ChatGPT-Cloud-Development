import json
from pathlib import Path
import tempfile
import unittest

from cku_visual import CANDIDATES, load, stats


class CkuVisualTests(unittest.TestCase):
    def test_real_candidates_are_public_creative_candidates(self):
        result = stats()
        self.assertEqual(result["candidates"], 12)
        self.assertEqual(result["formal_assets"], 0)
        self.assertEqual(result["source_ids"], ["S02"])
        items = load()
        self.assertEqual(len({item["mapping_id"] for item in items}), 12)
        self.assertTrue(all(item["not_formal_asset"] for item in items))
        self.assertTrue(all(item["visual_feature_origin"] == "design_derivation" for item in items))

    def test_restricted_or_unknown_dimension_is_rejected(self):
        base = json.loads(CANDIDATES.read_text(encoding="utf-8").splitlines()[0])
        for change, message in (
            ({"source_ids": ["S01"]}, "non-public source"),
            ({"dimension_tags": ["not_a_dimension"]}, "unknown dimensions"),
            ({"not_formal_asset": False}, "must remain a candidate"),
        ):
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "candidate.jsonl"
                item = {**base, **change}
                path.write_text(json.dumps(item, ensure_ascii=False) + "\n", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, message):
                    load(path)

    def test_empty_file_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "empty.jsonl"
            path.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no visual candidates"):
                load(path)


if __name__ == "__main__":
    unittest.main()
