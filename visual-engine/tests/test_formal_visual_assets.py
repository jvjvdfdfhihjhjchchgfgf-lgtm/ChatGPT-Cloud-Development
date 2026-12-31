import unittest

from formal_visual_assets import audit, load, search, show, stats


class FormalVisualAssetTests(unittest.TestCase):
    def test_loads_400_human_accepted_assets(self):
        rows = load()
        self.assertEqual(len(rows), 400)
        self.assertEqual(len({item["visual_asset_id"] for item in rows}), 400)
        self.assertTrue(all(item["quality_status"] == "researched" for item in rows))
        self.assertTrue(all(item["review_status"] == "human_accepted" for item in rows))
        self.assertTrue(all(item["reviewer"] == "user" for item in rows))

    def test_stats_domains_and_sources(self):
        result = stats()
        self.assertEqual(result["formal_visual_assets"], 400)
        self.assertEqual(result["by_cku_domain"]["BIO"], 87)
        self.assertEqual(result["by_cku_domain"]["MED"], 70)
        self.assertEqual(result["by_cku_domain"]["CHM"], 50)
        self.assertEqual(result["by_cku_domain"]["PSY"], 25)
        self.assertEqual(result["by_cku_domain"]["SOC"], 15)
        self.assertEqual(result["by_external_visual_domain"]["生成艺术"], 10)
        self.assertEqual(result["by_source"]["S06"], 20)
        self.assertEqual(result["by_source"]["S07"], 30)
        self.assertEqual(result["by_source"]["S09"], 50)
        self.assertEqual(result["unique_source_assets"], 400)
        self.assertEqual(result["by_quality_status"], {"researched": 400})
        self.assertEqual(result["by_reviewer"], {"user": 400})

    def test_search_and_show(self):
        result = search("Bacteria", limit=10)
        self.assertGreater(result["count"], 0)
        first = result["items"][0]
        self.assertEqual(show(first["visual_asset_id"])["visual_asset_id"], first["visual_asset_id"])
        filtered = search("", domain="BIO", limit=200)
        self.assertEqual(filtered["count"], 87)
        with self.assertRaises(ValueError):
            show("missing")

    def test_audit_reports_visual_domain_coverage(self):
        result = audit()
        self.assertEqual(result["formal_visual_assets"], 400)
        self.assertEqual(result["duplicate_source_asset_ids"], {})
        self.assertEqual(result["approx_visual_domains_missing"], [])
        self.assertEqual(len(result["approx_visual_domains_covered"]), 20)
        self.assertTrue(result["formal_assets_with_sources"] == 400)
        self.assertTrue(result["formal_assets_with_36_dimension_tags"] == 400)


if __name__ == "__main__":
    unittest.main()
