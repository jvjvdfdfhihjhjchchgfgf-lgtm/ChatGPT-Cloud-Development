import json
from pathlib import Path
import tempfile
import unittest

from external_public_sources import load_assets
from external_visual_factory import build


class ExternalPublicSourceTests(unittest.TestCase):
    def test_fetched_assets_are_public_and_unique(self):
        assets = load_assets()
        self.assertEqual(len(assets), 100)
        self.assertEqual(len({item["asset_id"] for item in assets}), 100)
        domains = {item["primary_domain"] for item in assets}
        for domain in ("天体物理", "量子物理", "数学拓扑", "海洋科学", "建筑空间", "高级时装", "东方幻想", "生成艺术", "未来科幻"):
            self.assertIn(domain, domains)
        self.assertTrue(all(item["source_ids"] and item["source_url"] for item in assets))
        self.assertTrue(all(item["source_licenses"][0].split(":")[0] in {"S06", "S07", "S09"} for item in assets))

    def test_factory_outputs_pending_external_candidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "external.jsonl"
            result = build(output=output)
            self.assertEqual(result["candidates"], 100)
            self.assertEqual(result["formal_assets"], 0)
            rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines() if line.strip()]
            self.assertEqual(rows[0]["mapping_id"], "CVE-001")
            self.assertTrue(all(row["validation_status"] == "auto_candidate" for row in rows))
            self.assertTrue(all(row["review_status"] == "pending_review" for row in rows))
            self.assertTrue(all(row["not_formal_asset"] is True for row in rows))


if __name__ == "__main__":
    unittest.main()
