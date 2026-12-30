import unittest
from conflicts import review

class ConflictTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(review({})["findings"], [])
    def test_error(self):
        result = review({"lighting": ["hard_shadow", "shadowless"]})
        self.assertTrue(result["has_errors"])
    def test_warning(self):
        result = review({"material": ["transparent", "opaque"]})
        self.assertFalse(result["has_errors"])
        self.assertEqual(len(result["findings"]), 1)
    def test_dimensions_isolated(self):
        self.assertFalse(review({"material": ["transparent"], "space": ["opaque"]})["findings"])
    def test_invalid(self):
        for value in ([], {"lighting": "hard_shadow"}, {"space": [1]}):
            with self.assertRaises(ValueError):
                review(value)
    def test_multiple(self):
        self.assertEqual(len(review({"structure": ["rigid", "fluid"], "function": ["minimal", "ornament_dense"]})["findings"]), 2)
    def test_duplicates(self):
        self.assertEqual(len(review({"lighting": ["hard_shadow", "shadowless", "shadowless"]})["findings"]), 1)

if __name__ == "__main__":
    unittest.main()
