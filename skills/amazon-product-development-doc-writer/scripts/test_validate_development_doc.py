import tempfile
import unittest
from pathlib import Path

from validate_development_doc import _visible_char_count, validate_document


SKILL_TEXT = (Path(__file__).resolve().parents[1] / "SKILL.md").read_text(encoding="utf-8")


VALID_DOCUMENT = """
# 猫咪三键小键盘-开发文档

## 目标国家：美国站

## 一、发现过程
先发现可编程三键小键盘，但老品销量一般。随后发现较新的猫咪按键玩具和猫主题键帽有动销，因此决定把可用小键盘与猫咪外观结合。最终产品主打真实快捷操作与礼物属性。

## 二、销量好的原因
三个竞品分别验证可编程输入、猫咪点击互动和猫主题桌搭。SellerSprite 数据只保留能够证明需求和竞争位置的指标。邻近竞品销量不能直接等同于整机销量。

## 竞品分析
功能竞品证明可编程键盘形态。邻近竞品证明猫咪按压需求。视觉竞品证明猫主题键帽需求。
| ASIN / 角色 | 上架时间 | 价格 / 评分 | 销量 / 排名 | 产品事实 | 对本项目的结论 |
|---|---|---|---|---|---|
| B0GPM41KJQ | 2026-05 | $14.99 / 4.3 | 估算 318 单 | 猫咪按键 | 只证明邻近需求 |

## 三、核心关键词
关键词优先保留能进入标题、五点和广告的词。核心功能词先于主题词。错配词用于否定。
| 词 | 搜索 | 购买率 | 用法 |
|---|---:|---:|---|
| programmable keypad | 3120 | 1.15% | 标题和精准广告 |

## 四、所在的类目
建议放入美国站 Computer Keyboards。完整输入设备按主体功能归类，不放入 Keycaps 或玩具类目。

## 五、我们怎么做
首发只做一个白色有线三键 SKU。三个按键均可自定义，并搭配两颗猫脸键帽和一颗立体猫爪键帽。包装包含英文说明卡和产品主图预览。

## 六、利润分析
利润以用户提供的利润截图为准。广告、促销和退货未计入时必须明确标注。

## 七、供应商选择
底座供应商提供白色有线三键款。键帽供应商提供三颗可选猫咪键帽。1688链接：待补充。
"""


def pad_to_visible_length(text: str, target: int) -> str:
    current = _visible_char_count(text)
    if current >= target:
        return text
    return text + "\n" + ("证" * (target - current))


class DevelopmentDocValidatorTests(unittest.TestCase):
    def write_doc(self, text: str) -> Path:
        temp = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md", delete=False)
        temp.write(text)
        temp.close()
        return Path(temp.name)

    def test_accepts_user_edited_seven_section_contract_at_benchmark_length(self):
        document = pad_to_visible_length(VALID_DOCUMENT, 4006)
        errors = validate_document(self.write_doc(document), "US")
        self.assertEqual([], errors)

    def test_rejects_document_shorter_than_80_percent_of_user_benchmark(self):
        errors = validate_document(
            self.write_doc(VALID_DOCUMENT), "US"
        )
        self.assertTrue(any("正文长度" in error and "3205" in error for error in errors))

    def test_rejects_document_longer_than_120_percent_of_user_benchmark(self):
        document = pad_to_visible_length(VALID_DOCUMENT, 4808)
        errors = validate_document(self.write_doc(document), "US")
        self.assertTrue(any("正文长度" in error and "4807" in error for error in errors))

    def test_rejects_missing_or_reordered_sections(self):
        broken = VALID_DOCUMENT.replace("## 三、核心关键词", "## 九、核心关键词")
        errors = validate_document(self.write_doc(broken), "US")
        self.assertTrue(any("三、核心关键词" in error for error in errors))

    def test_rejects_unapproved_top_level_sections(self):
        broken = VALID_DOCUMENT + "\n## 九、风险与待办\n待确认。\n"
        errors = validate_document(self.write_doc(broken), "US")
        self.assertTrue(any("未允许的顶级章节" in error for error in errors))

    def test_requires_keyword_volume_and_use(self):
        broken = VALID_DOCUMENT.replace(
            "| programmable keypad | 3120 | 1.15% | 标题和精准广告 |",
            "| programmable keypad | 待补充 | 1.15% | 标题和精准广告 |",
        )
        errors = validate_document(self.write_doc(broken), "US")
        self.assertTrue(any("关键词" in error and "搜索量" in error for error in errors))

    def test_rejects_misplaced_competitor_heading(self):
        broken = VALID_DOCUMENT.replace("## 竞品分析", "## 三、竞品分析")
        errors = validate_document(self.write_doc(broken), "US")
        self.assertTrue(any("竞品分析" in error for error in errors))

    def test_requires_product_preview_inside_our_plan_section(self):
        broken = VALID_DOCUMENT.replace(
            "包装包含英文说明卡和产品主图预览。", "包装包含英文说明卡。"
        )
        errors = validate_document(self.write_doc(broken), "US")
        self.assertTrue(any("我们怎么做" in error and "产品主图" in error for error in errors))

    def test_requires_profit_screenshot_inside_profit_section(self):
        broken = VALID_DOCUMENT.replace("用户提供的利润截图", "用户提供的数字")
        errors = validate_document(self.write_doc(broken), "US")
        self.assertTrue(any("利润分析" in error and "利润截图" in error for error in errors))

    def test_new_development_docs_require_direct_my_library_creation_and_readback(self):
        for phrase in (
            "MY_LIBRARY_DELIVERY_V3",
            "--parent-token",
            "wiki +node-list --space-id my_library",
            "wiki +node-get",
            "parent_node_token",
            "产品开发工作记录",
        ):
            self.assertIn(phrase, SKILL_TEXT)


if __name__ == "__main__":
    unittest.main()
