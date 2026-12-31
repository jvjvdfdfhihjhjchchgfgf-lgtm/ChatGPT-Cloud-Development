import json
import unittest

from domain_schema import Concept, DirectorPlan, EvaluationResult
from typed_delivery import deliver


CREATED = "2026-12-30T19:00:00Z"


def brief(**changes):
    value = {
        "subject": "CX009",
        "profile": "poster",
        "keywords": ["珐琅"],
        "count": 3,
        "goal": "设计以光井圣殿为主体的高端幻想概念海报",
    }
    value.update(changes)
    return value


class TypedDeliveryTests(unittest.TestCase):
    def test_items_validate_against_typed_models(self):
        result = deliver(brief(), created_at=CREATED)
        self.assertEqual(len(result["items"]), 3)
        for item in result["items"]:
            Concept.from_dict(item["concept"])
            DirectorPlan.from_dict(item["director_plan"])
            EvaluationResult.from_dict(item["evaluation_result"])
        self.assertEqual(len({item["concept"]["concept_id"] for item in result["items"]}), 3)

    def test_unknown_dimensions_remain_unknown_and_not_scored_as_truth(self):
        result = deliver(brief(), created_at=CREATED)
        dimensions = result["items"][0]["concept"]["dimension_configuration"]
        self.assertEqual(len(dimensions), 36)
        self.assertIsNone(dimensions["lens"]["inferred_value"])
        self.assertEqual(dimensions["lens"]["status"], "unknown")
        criteria = result["items"][0]["evaluation_result"]["criteria"]
        self.assertEqual(set(criteria), {
            "subject_present", "traceable_asset_ids", "source_link_coverage",
            "unknown_dimensions_preserved", "prompt_present", "cross_domain_composition",
            "negative_constraints_present", "visual_signature_present", "originality_notes_present",
            "dimension_configuration_complete", "provenance_covers_all_assets",
            "source_refs_resolvable", "aspect_ratio_present", "style_constraints_present",
            "visual_hierarchy_present", "prompt_length_sufficient", "brief_goal_present",
            "roles_complete", "target_market_recorded", "cross_domain_logic_explained",
        })
        self.assertNotIn("aesthetic", json.dumps(result["items"][0]["evaluation_result"], ensure_ascii=False).casefold())

    def test_deterministic_ids_with_fixed_created_at(self):
        first = deliver(brief(), created_at=CREATED)
        second = deliver(brief(), created_at=CREATED)
        self.assertEqual(first, second)

    def test_target_market_is_typed_and_validated(self):
        result = deliver(brief(target_market="高端幻想海报"), created_at=CREATED)
        self.assertEqual(result["target_market"], "高端幻想海报")
        self.assertEqual(result["items"][0]["concept"]["target_market"], "高端幻想海报")
        with self.assertRaises(ValueError):
            deliver(brief(target_market=""), created_at=CREATED)

    def test_invalid_brief_and_profile_fail(self):
        with self.assertRaises(ValueError):
            deliver([], created_at=CREATED)
        with self.assertRaises(ValueError):
            deliver(brief(profile="unknown"), created_at=CREATED)


if __name__ == "__main__":
    unittest.main()


class DirectorTierTests(unittest.TestCase):
    def test_short_and_high_plans_plus_variable_table(self):
        result = deliver(brief(), created_at=CREATED)
        item = result["items"][0]
        self.assertIn("director_plan_short", item)
        self.assertIn("director_plan_high", item)
        self.assertIn("variable_table", item)
        self.assertEqual(item["variable_table"]["aspect_ratio"], item["director_plan"]["output_format"])
        self.assertEqual(len(item["evaluation_result"]["criteria"]), 20)
        DirectorPlan.from_dict(item["director_plan_short"])
        DirectorPlan.from_dict(item["director_plan_high"])

    def test_all_tiers_keep_unspecified_fields_honest(self):
        result = deliver(brief(), created_at=CREATED)
        for key in ("director_plan", "director_plan_short", "director_plan_high"):
            plan = result["items"][0][key]
            self.assertIn("未指定", plan["camera"] + plan["perspective"])
