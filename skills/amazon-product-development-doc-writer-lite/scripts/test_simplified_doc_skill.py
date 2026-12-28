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

    def test_six_sections_opening_naming_and_keyword_display_are_explicit(self):
        for heading in (
            "一、竞品说明与分析",
            "二、我们怎么做",
            "三、利润分析",
            "四、专利与侵权排查",
            "五、关键词与类目",
            "六、供应商链接",
            "七、运营策略",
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

    def test_compact_profit_calculator(self):
        for phrase in ("不放利润表", "三要项一行 + 一张图", "截图只截计算器区域", "先填包装尺寸和重量", "利润计算器截图："):
            self.assertIn(phrase, self.text)

    def test_compact_keyword_trends(self):
        self.assertIn("关键词｜<站点> 月搜索量（数据期、来源）｜高销量源 ASIN｜使用位置｜亚马逊同比｜Google 同比｜Pinterest 同比", self.text)
        self.assertIn("本期四周均值 / 去年同期四周均值", self.text)
        self.assertIn("基期为零", self.text)
        self.assertNotIn("四列关键词表", self.text)
        self.assertIn("站外缺数不阻断交付", self.text)

    def test_keyword_twelve_month_trend_table_is_explicit(self):
        for phrase in (
            "固定两张表",
            "近 12 个月月搜索量趋势（YYYY-MM～YYYY-MM）",
            "预计到货月 YYYY-MM 去年同月 YYYY-MM 搜索量",
            "每个词在趋势格放一张最近 12 个完整月的月搜索量柱状图截图",
            "不单独放表外、不另加 caption",
            "到货月按开发日 +1.5 个月估算",
            "去年同月取到货月前一年的同一个月份",
            "口径不同",
            "1 句大白话说明",
            "1–3 处浅黄标关键点",
            "关键词/趋势大表格不逐格标黄",
            "不是同一个口径",
            "不占前六段 2860 字符上限",
        ):
            self.assertIn(phrase, self.text)

    def test_operations_feedback_blank_template_is_explicit(self):
        for phrase in ("OPERATIONS_FEEDBACK_V2", "嵌入飞书电子表格", "<sheet type=\"blank\"/>", "模块｜填写项｜运营填写", "每个小点单独一行", "不用勾选框", "商品 ASIN 链接", "广告花费（$）", "广告销售额（$）", "ACOS（自动算，不用填）", "运营策略描述（重点，自由写）", "美工的事不写进表", "卖家精灵能看到的数据不写", "没变写", "没有写", "省时间填法", "固定选项预置", "+dropdown-set", "+filter-create", "A1:C12", "多选", "{{运营1}} / {{运营2}} / {{运营3}} / {{运营4}} / {{运营5}}", "改款 / 配件 / 包装 / 质量 / 降本 / 无", "加大 / 维持 / 补货 / 清货 / 停售"):
            self.assertIn(phrase, self.text)

    def test_new_development_docs_require_direct_my_library_creation_and_readback(self):
        for phrase in (
            "MY_LIBRARY_DELIVERY_V3",
            "--parent-token <「灰蚂蚁产品开发工作记录」node_token>",
            "wiki +node-get",
            "parent_node_token",
            "不建在根节点",
        ):
            self.assertIn(phrase, self.text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
