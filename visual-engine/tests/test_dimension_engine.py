import unittest
from dimension_engine import compare,candidates,dimensions,decompose_brief
from dimension_registry import load_dimensions
from asset_engine import search
class DimensionTests(unittest.TestCase):
    def test_compare(self):
        r=compare("CX003","CX009","space")
        self.assertEqual(r["dimension"],"space")
        self.assertIn("subject_evidence",r)
    def test_candidates(self):
        out=candidates("CX009","form",5)
        self.assertTrue(out)
        self.assertTrue(all(r["supported"] for r in out))
        self.assertEqual(out,candidates("CX009","form",5))
    def test_invalid(self):
        for args in [("CX001","CX001","form"),("missing","CX001","form"),("CX001","CX002","bad")]:
            with self.assertRaises(ValueError): compare(*args)
    def test_unknown_features(self):
        self.assertTrue(all(not v for v in dimensions({"visual_features":["xyz"]}).values()))

    def test_registry_has_36_typed_dimensions(self):
        items = load_dimensions()
        self.assertEqual(len(items), 36)
        self.assertEqual(len({item.dimension_id for item in items}), 36)
        self.assertTrue(all(item.lexical_cues for item in items))

    def test_brief_decomposition_marks_unknowns_without_inference(self):
        result = decompose_brief("月白色角色，旋转光束，浅景深，广角镜头")
        self.assertIn("identity", result["matched_dimension_ids"])
        self.assertIn("color", result["matched_dimension_ids"])
        self.assertIn("lens", result["matched_dimension_ids"])
        self.assertTrue(result["unknown_dimension_ids"])
        self.assertIsNone(result["dimensions"]["material"]["inferred_value"])
        self.assertEqual(result["dimensions"]["material"]["status"], "unknown")

    def test_legacy_rhythm_alias_resolves_to_motion(self):
        result = compare("CX003", "CX009", "rhythm")
        self.assertEqual(result["dimension"], "motion")
        self.assertEqual(result["requested_dimension"], "rhythm")

    def test_invalid_brief_and_features_fail(self):
        with self.assertRaises(ValueError):
            decompose_brief("")
        with self.assertRaises(ValueError):
            dimensions({"visual_features": "not a list"})


class DimensionRulesTests(unittest.TestCase):
    def test_declared_conflict_is_detected(self):
        from dimension_engine import check_conflicts
        result = check_conflicts(["hard_shadow"], ["shadowless"])
        self.assertEqual(len(result["conflicts"]), 1)
        self.assertEqual(result["conflicts"][0]["dimensions"], ["light", "shadow"])
        self.assertEqual(result["compatible"], [])

    def test_declared_compatibility_is_detected(self):
        from dimension_engine import check_conflicts
        result = check_conflicts(["hard_shadow"], ["soft_shadow"])
        self.assertEqual(len(result["compatible"]), 1)
        self.assertEqual(result["conflicts"], [])

    def test_undeclared_combinations_are_not_inferred(self):
        from dimension_engine import check_conflicts
        result = check_conflicts(["monochrome"], ["long_exposure"])
        self.assertEqual(result["conflicts"], [])
        self.assertEqual(result["compatible"], [])
        self.assertEqual(result["undeclared_combinations"], "neither_compatible_nor_conflict")

    def test_brief_marks_unevaluated_unknowns(self):
        result = decompose_brief("月白色角色，旋转光束，浅景深，广角镜头")
        self.assertEqual(result["dimensions"]["material"]["evaluated"], False)
        self.assertEqual(result["dimensions"]["color"]["evaluated"], True)
        self.assertEqual(result["dimensions"]["material"]["inferred_value"], None)
        self.assertIn("weights_calibrated", result)
