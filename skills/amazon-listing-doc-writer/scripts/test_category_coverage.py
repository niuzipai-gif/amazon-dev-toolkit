"""Synthetic category coverage regressions; no test record is live Amazon proof."""
from datetime import datetime, timedelta, timezone
from html import escape
import unittest

from listing_field_gate import STOREFRONTS, DELIVERY_SCOPES, validate_category_coverage

NOW = datetime(2026, 10, 30, 0, tzinfo=timezone.utc)
LABELS = {"UK": "英语", "US": "英语", "DE": "德语", "FR": "法语", "IT": "意大利语",
          "ES": "西班牙语", "NL": "荷兰语", "BE": "比利时语（荷兰语）"}
PATH = "Toys & Games > Learning & Education > Reward Charts"


def ledger(scopes=("uk", "eu")):
    markets = {}
    for scope in scopes:
        for market in sorted(DELIVERY_SCOPES[scope]):
            markets[market] = {"category": PATH, "category_evidence": {
                "marketplace": market, "front_end_status": "verified", "category_usage": "competitor_reference", "seller_selection_status": "not_checked", "product_fit": "verified", "product_fit_reason": "Synthetic same-form test fixture", "raw_evidence_ref": "test-only-record", "unresolved_conflict": False,  "observed_path": PATH,
                "source_kind": "product_breadcrumb", "source_url": f"https://www.{STOREFRONTS[market]}/dp/B012345678",
                "node_id": "123", "checked_at": NOW.isoformat()}}
    return {"delivery_scopes": list(scopes), "phase": "readback", "markets": markets}


def xml_for(data):
    sections = []
    for scope in data["delivery_scopes"]:
        sections.append("<h2>上架国家：" + {"uk": "英国", "us": "美国", "eu": "欧盟"}[scope] + "</h2><h1>二、中文</h1><p>关键词：</p><p/>")
        for market in sorted(DELIVERY_SCOPES[scope]):
            sections.append(f'<h3>{LABELS[market]}</h3><p>类目：</p><p id="{market}">{escape(PATH)}</p><p>商品名称：Example</p><p>关键词：</p><p/>')
    return "".join(sections)


class CategoryCoverageTests(unittest.TestCase):
    def setUp(self):
        self.data = ledger()
        self.data["feishu_xml"] = xml_for(self.data)

    def test_mixed_document_passes_seven_without_keyword_certification(self):
        result = validate_category_coverage(self.data, NOW)
        self.assertEqual((result["expected_count"], result["covered_count"]), (7, 7))
        self.assertTrue(result["readback_matches"])
        self.assertFalse(result["release_ready"])
        self.assertIn("keywords", result["not_checked"])

    def test_pure_eu_requires_all_six(self):
        data = ledger(("eu",))
        data["feishu_xml"] = xml_for(data)
        self.assertEqual(validate_category_coverage(data, NOW)["covered_count"], 6)
        del data["markets"]["BE"]
        with self.assertRaisesRegex(ValueError, "missing=.*BE"):
            validate_category_coverage(data, NOW)

    def test_blank_category_does_not_consume_following_title(self):
        self.data["feishu_xml"] = self.data["feishu_xml"].replace(f'<p id="DE">{escape(PATH)}</p>', '<p id="DE"/>')
        with self.assertRaisesRegex(ValueError, "DE.category must be non-empty"):
            validate_category_coverage(self.data, NOW)

    def test_missing_value_paragraph_rejects_following_title(self):
        self.data["feishu_xml"] = self.data["feishu_xml"].replace(f'<p id="DE">{escape(PATH)}</p>', '')
        with self.assertRaisesRegex(ValueError, "DE: category must be a complete path"):
            validate_category_coverage(self.data, NOW)

    def test_missing_language_section_fails_even_with_full_ledger(self):
        self.data["feishu_xml"] = self.data["feishu_xml"].replace('<h3>比利时语（荷兰语）</h3>', '<h3>未识别区块</h3>')
        with self.assertRaisesRegex(ValueError, "Category field has no marketplace|Duplicate category field|language coverage"):
            validate_category_coverage(self.data, NOW)

    def test_missing_category_label_fails(self):
        self.data["feishu_xml"] = self.data["feishu_xml"].replace('<h3>德语</h3><p>类目：</p>', '<h3>德语</h3>')
        with self.assertRaisesRegex(ValueError, "DE.category must be non-empty"):
            validate_category_coverage(self.data, NOW)

    def test_duplicate_language_section_fails(self):
        self.data["feishu_xml"] += '<h3>比利时语（荷兰语）</h3>'
        with self.assertRaisesRegex(ValueError, "Duplicate category language"):
            validate_category_coverage(self.data, NOW)

    def test_duplicate_category_field_fails(self):
        self.data["feishu_xml"] += '<p>类目：</p><p>A &gt; B</p>'
        with self.assertRaisesRegex(ValueError, "Duplicate category field"):
            validate_category_coverage(self.data, NOW)

    def test_cannot_hide_eu_scope_by_reducing_ledger(self):
        self.data["delivery_scopes"] = ["uk"]
        self.data["markets"] = {"UK": self.data["markets"]["UK"]}
        with self.assertRaisesRegex(ValueError, "Document delivery scopes differ"):
            validate_category_coverage(self.data, NOW)

    def test_same_language_does_not_allow_wrong_storefront(self):
        self.data["markets"]["BE"]["category_evidence"]["source_url"] = 'https://www.amazon.nl/dp/B012345678'
        with self.assertRaisesRegex(ValueError, "exact Amazon storefront"):
            validate_category_coverage(self.data, NOW)

    def test_readback_path_must_match_selected_path(self):
        self.data["feishu_xml"] = self.data["feishu_xml"].replace(f'<p id="IT">{escape(PATH)}</p>', '<p id="IT">Toys &gt; Wrong Leaf</p>')
        with self.assertRaisesRegex(ValueError, "read-back category differs"):
            validate_category_coverage(self.data, NOW)

    def test_old_evidence_fails(self):
        self.data["markets"]["FR"]["category_evidence"]["checked_at"] = (NOW - timedelta(days=2)).isoformat()
        with self.assertRaisesRegex(ValueError, "stale"):
            validate_category_coverage(self.data, NOW)

    def test_prewrite_is_distinct_from_readback(self):
        del self.data["feishu_xml"]
        with self.assertRaisesRegex(ValueError, "readback requires"):
            validate_category_coverage(self.data, NOW)
        self.data["phase"] = "prewrite"
        result = validate_category_coverage(self.data, NOW)
        self.assertFalse(result["readback_matches"])

    def test_eu_empty_fields_all_reported_together(self):
        for market in ("DE", "FR", "ES", "NL", "BE"):
            self.data["feishu_xml"] = self.data["feishu_xml"].replace(f'<p id="{market}">{escape(PATH)}</p>', '<p/>')
        with self.assertRaises(ValueError) as error:
            validate_category_coverage(self.data, NOW)
        for market in ("DE", "FR", "ES", "NL", "BE"):
            self.assertIn(market + '.category must be non-empty', str(error.exception))

    def test_inline_path_is_accepted(self):
        self.data["feishu_xml"] = self.data["feishu_xml"].replace('<p>类目：</p><p id="DE">', '<p>类目：')
        self.assertEqual(validate_category_coverage(self.data, NOW)["covered_count"], 7)


if __name__ == "__main__":
    unittest.main()
