import unittest
from studio import page

class StudioTests(unittest.TestCase):
    def test_home(self):
        self.assertIn("资产列表", page({}))
        self.assertIn("知识层", page({}))
        self.assertIn("正式视觉资产", page({}))
    def test_filter(self):
        self.assertIn("1 条", page({"domain":["天体物理"]}))
    def test_escape(self):
        self.assertNotIn("<script>", page({"q":["<script>"]}))
    def test_compose(self):
        self.assertIn("生成结果", page({"subject":["CX009"],"structure":["CX003"],"material":["CX012"]}))
    def test_invalid(self):
        self.assertIn("组合失败", page({"subject":["CX001"],"structure":["CX001"],"material":["CX002"]}))
