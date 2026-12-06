import unittest
from pathlib import Path


SKILL_PATH = Path(__file__).resolve().parents[1] / "SKILL.md"


class KeywordRouteContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = SKILL_PATH.read_text(encoding="utf-8")

    def test_sellersprite_confirmation_and_conditional_trends_rule_are_explicit(self):
        self.assertIn("SellerSprite MCP → 已登录 Chrome 卖家精灵", self.text)
        self.assertIn("KEYWORD_SELECTION_8_15_V1", self.text)
        self.assertIn("SIF is discovery-only", self.text)
        self.assertIn("high-selling", self.text)
        self.assertIn("source ASIN", self.text)
        self.assertIn("Google Trends", self.text)
        self.assertIn("keyword_evidence", self.text)
        self.assertNotIn("KEYWORD_SELECTION_10_V1", self.text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
