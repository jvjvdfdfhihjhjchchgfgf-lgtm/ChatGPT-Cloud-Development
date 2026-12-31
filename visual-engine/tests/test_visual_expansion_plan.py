import unittest

from cku_visual_expand import _matches
from visual_expansion_plan import plan


class VisualExpansionPlanTests(unittest.TestCase):
    def test_plan_counts_formal_pending_and_pipeline(self):
        result = plan(output=None)
        self.assertEqual(result["formal_visual_assets"], 1000)
        self.assertEqual(result["pending_candidates"], 0)
        self.assertEqual(result["pipeline_total"], 1000)
        self.assertEqual(result["by_cku_domain"]["PSY"]["formal"], 39)
        self.assertEqual(result["by_cku_domain"]["SOC"]["formal"], 100)
        self.assertEqual(result["by_cku_domain"]["MFG"]["formal"], 75)
        self.assertEqual(result["missing_visual_domains"], [])
        self.assertEqual(result["by_external_visual_domain"]["生成艺术"]["formal"], 50)

    def test_keyword_matching_avoids_substring_false_positives(self):
        self.assertTrue(_matches("a city map", "city"))
        self.assertFalse(_matches("mental capacity", "city"))
        self.assertTrue(_matches("manufacturing seam", "manufactur"))
        self.assertFalse(_matches("delight", "light"))


if __name__ == "__main__":
    unittest.main()
