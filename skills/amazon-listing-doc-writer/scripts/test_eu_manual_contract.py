from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
MANUAL_REFERENCE = ROOT / "references" / "eu-product-manual-workflow.md"


class EuProductManualContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        cls.feishu = (ROOT / "references" / "feishu-template-spec.md").read_text(
            encoding="utf-8"
        )

    def test_eu_manual_reference_exists(self):
        self.assertTrue(
            MANUAL_REFERENCE.is_file(),
            "EU listing deliveries need a dedicated, testable manual workflow reference.",
        )

    def test_manual_reference_covers_scope_content_and_placement(self):
        manual = MANUAL_REFERENCE.read_text(encoding="utf-8")
        for phrase in (
            "EU-only",
            "mixed EU + UK",
            "UK-only",
            "US-only",
            "English",
            "German",
            "Italian",
            "French",
            "Spanish",
            "Dutch",
            "product introduction",
            "use instructions and safety notes",
            "package contents",
            "产品说明书：",
            "一、尺寸",
            "block_move_after",
        ):
            self.assertIn(phrase.casefold(), manual.casefold())

    def test_manual_filename_is_derived_from_the_live_listing_title(self):
        manual = MANUAL_REFERENCE.read_text(encoding="utf-8")
        for phrase in (
            "Filename contract",
            "live Feishu listing-document title",
            "-上架文档",
            "—上架文档",
            "说明书.pdf",
            "Drive file title",
            "visible Feishu `<source name>`",
            "do not append a second resource",
        ):
            self.assertIn(phrase.casefold(), manual.casefold())
        self.assertIn("title-derived `<简短产品名>说明书.pdf`", self.skill)

    def test_skill_routes_only_eu_deliveries_to_the_manual_reference(self):
        self.assertIn("eu-product-manual-workflow.md", self.skill)
        self.assertIn("pure non-EU", self.skill)

    def test_requested_listing_defaults_to_review_draft_before_final_gates(self):
        artifact_contract = (ROOT / "references" / "artifact-contract.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("默认目标是先交一份可审阅的 Feishu 草稿", self.skill)
        self.assertIn("not an automatic reason to ask", artifact_contract)
        self.assertIn("unsupported locale keyword paragraphs empty", artifact_contract)
        self.assertIn("Never label an incomplete draft `可上架终稿`", artifact_contract)

    def test_eu_review_draft_can_defer_manual_until_contents_are_stable(self):
        manual = MANUAL_REFERENCE.read_text(encoding="utf-8")
        self.assertIn("review draft", manual)
        self.assertIn("validated final", manual)
        self.assertIn("does not block the listing draft", manual)

    def test_eu_chinese_keywords_are_a_controlled_template_extension(self):
        self.assertIn("exactly the two normal paragraphs `关键词：`", self.skill)
        self.assertIn("Chinese keyword pair when missing", self.skill)
        self.assertIn("before `三、其他`", self.feishu)

    def test_eu_feishu_contract_allows_only_the_controlled_manual_extension(self):
        for phrase in (
            "EU-only product-manual extension",
            "产品说明书：",
            "exactly one attached final PDF",
            "before `一、尺寸`",
        ):
            self.assertIn(phrase, self.feishu)


if __name__ == "__main__":
    unittest.main()
