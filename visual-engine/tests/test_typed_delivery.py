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
            "unknown_dimensions_preserved", "prompt_present",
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
