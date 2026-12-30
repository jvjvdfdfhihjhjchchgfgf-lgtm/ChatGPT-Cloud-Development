import unittest
from pathlib import Path
from html.parser import HTMLParser
class TestSite(unittest.TestCase):
    def test_page(self):
        page = Path("round3/site/index.html").read_text()
        self.assertIn("Cloud Lab", page)
        self.assertIn("Synthetic static site", page)
        HTMLParser().feed(page)
if __name__ == "__main__":
    unittest.main()
