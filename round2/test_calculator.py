import unittest
from calculator import summarize

class TestSummary(unittest.TestCase):
    def test_values(self):
        self.assertEqual(summarize([1, 2, 3]), {"count": 3, "sum": 6, "mean": 2})
    def test_negative(self):
        self.assertEqual(summarize([-2, 2])["mean"], 0)
    def test_empty(self):
        with self.assertRaises(ValueError):
            summarize([])

if __name__ == "__main__":
    unittest.main()
