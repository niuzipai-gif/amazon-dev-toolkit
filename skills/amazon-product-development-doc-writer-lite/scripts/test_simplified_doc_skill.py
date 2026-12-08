import re
import unittest
from pathlib import Path


SKILL_PATH = Path(__file__).resolve().parents[1] / "SKILL.md"


class SimplifiedDevelopmentSkillContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = SKILL_PATH.read_text(encoding="utf-8") if SKILL_PATH.exists() else ""

    def test_trigger_and_independence_are_explicit(self):
        self.assertRegex(self.text, r"(?m)^name:\s*amazon-product-development-doc-writer-lite\s*$")
        self.assertRegex(self.text, r"(?m)^description:\s*Use when")
        self.assertIn("独立", self.text)
        self.assertIn("amazon-product-development-doc-writer", self.text)

    def test_five_sections_opening_naming_and_keyword_display_are_explicit(self):
        for heading in (
            "一、竞品说明与分析",
            "二、我们怎么做",
            "三、利润分析",
            "四、关键词与类目",
            "五、供应商链接",
        ):
            self.assertIn(heading, self.text)
        self.assertIn("这个产品就是：", self.text)
        self.assertIn("FIRST_SCREEN_TEMPLATE_V2", self.text)
        self.assertIn("<简短产品名>-开发文档", self.text)
        self.assertIn("<同一简短产品名>-上架文档", self.text)
        self.assertIn("English（中文翻译）", self.text)
        self.assertIn("中文关键词行只写中文", self.text)
        self.assertIn("英文关键词行只写英文", self.text)
        self.assertIn("不加结论卡", self.text)
        self.assertIn("简单易懂", self.text)

    def test_first_screen_and_required_keyword_route_are_explicit(self):
        for phrase in (
            "FIRST_SCREEN_TEMPLATE_V2",
            "竞品主图｜竞品与页面事实｜看到什么｜我们怎么用 / 边界",
            "SellerSprite MCP → SIF → 已登录 Chrome 卖家精灵",
            "高销量源 ASIN",
            "不得以 `待流量验证` 交付关键词章节",
        ):
            self.assertIn(phrase, self.text)

    def test_evidence_visuals_and_feishu_readback_are_explicit(self):
        for phrase in (
            "SellerSprite",
            "ASIN",
            "待验证",
            "不填充",
            "图片",
            "lark-doc",
            "读回",
            "不覆盖原文",
        ):
            self.assertIn(phrase, self.text)

    def test_every_competitor_row_requires_its_image_and_direct_asin_below(self):
        for phrase in (
            "每一个 ASIN 行",
            "Amazon 官方主图 → 紧接下一行居中的可点击",
            "图和链接必须在同一单元格",
            "不能留空",
            "不能只把链接写到“竞品与页面事实”列",
        ):
            self.assertIn(phrase, self.text)

    def test_minimal_profit_and_tidy_supplier_sections_are_explicit(self):
        for phrase in (
            "PROFIT_SECTION_MINIMAL_V3",
            "利润率：<X%>　定价：$<价格>　采购价：¥<金额>",
            ".calculator-main",
            "35%–45%",
            "旧口径（空运/铁路双利润表",
            "SUPPLIER_SECTION_TIDY_V3",
            "单独一行可点击链接",
        ):
            self.assertIn(phrase, self.text)
        for retired in ("测款运输方式：空运", "两张独立利润表", "两个数字都保留"):
            self.assertNotIn(retired, self.text)
    def test_new_development_docs_require_direct_my_library_creation_and_readback(self):
        for phrase in (
            "MY_LIBRARY_DELIVERY_V1",
            "--parent-position my_library",
            "wiki +node-get",
            "parent_node_token",
            "不得先创建在默认 Drive 根目录",
        ):
            self.assertIn(phrase, self.text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
