import json
from datetime import datetime, timezone
import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path

from lxml import etree


SKILL = Path(__file__).resolve().parents[1]
FILL = SKILL / "scripts" / "fill_template.py"
VALIDATE = SKILL / "scripts" / "validate_listing_doc.py"
SKILL_TEXT = (SKILL / "SKILL.md").read_text(encoding="utf-8")



def test_category_proof(market: str, category: str) -> dict:
    """Synthetic test-only records; never use as live category evidence."""
    hosts = {"UK": "amazon.co.uk", "DE": "amazon.de", "FR": "amazon.fr", "IT": "amazon.it",
             "ES": "amazon.es", "NL": "amazon.nl", "BE": "amazon.com.be"}
    return {"marketplace": market, "front_end_status": "verified", "category_usage": "competitor_reference", "seller_selection_status": "not_checked", "product_fit": "verified", "product_fit_reason": "Synthetic same-form test fixture", "raw_evidence_ref": "test-only-record", "unresolved_conflict": False,  "observed_path": category,
            "source_url": "https://www." + hosts[market] + "/b?node=123",
            "source_kind": "category_page", "node_id": "123",
            "checked_at": datetime.now(timezone.utc).isoformat()}

def test_keyword_proofs(market, words, checked_at=None):
    """Synthetic test-only SellerSprite-shaped records, not research evidence."""
    return [{"keyword": word, "marketplace": market, "source": "sellersprite", "relevance": "direct",
             "searches": 100, "data_period": "SYNTHETIC TEST PERIOD", "source_ref": "SYNTHETIC TEST query",
             "checked_at": checked_at or datetime.now(timezone.utc).isoformat()} for word in words]

TEST_ZH_KEYWORDS = ["留言簿", "签到簿", "婚礼留言簿", "生日留言簿", "迎婴留言簿", "宾客留言册", "祝福留言册", "纪念留言册", "活动签到册", "留言簿套装"]
TEST_EN_KEYWORDS = ["guest book", "sign in book", "wedding guest book", "birthday guest book", "baby shower guest book", "guest signing book", "message book", "celebration book", "event guestbook", "guest book set"]


def locale_block(code: str) -> dict:
    return {
        "category": f"{code} category path",
        "category_evidence": test_category_proof(code.upper(), f"{code} category path"),
        "item_name": f"BRANDX {code} Native Anniversary Keepsake Box",
        "item_highlights": f"Wooden gift box for {code} anniversary celebrations, cards and small keepsakes",
        "bullets": [f"【{code} benefit {i}】Verified fact and buyer value {i}." for i in range(1, 6)],
        "keywords": [f"{code} {term}" for term in TEST_EN_KEYWORDS],
        "keyword_evidence": test_keyword_proofs(code.upper(), [f"{code} {term}" for term in TEST_EN_KEYWORDS]),
        "keyword_shortfall": None,
        "backend_search_terms": [f"{code} anniversary", "keepsake box"],
    }


def eu_payload() -> dict:
    return {
        "template_id": "eu",
        "document_title": "结婚周年纪念木盒—上架文档",
        "marketplace": "欧盟",
        "account": "欧盟——EU-ACCOUNT",
        "dimensions_cm": "14*14*3.7厘米",
        "weight_g": "202 克",
        "cost_cny": "10.00 元",
        "lead_time": "10 天",
        "variants": [
            {"label": "变体一", "chinese": "银婚（25）", "de": "Silberhochzeit", "fr": "Noces d’Argent", "it": "Nozze d’Argento", "es": "Bodas de Plata", "nl": "Zilveren Huwelijk", "be": "Zilveren Huwelijk"},
            {"label": "变体二", "chinese": "金婚（50）", "de": "Goldene Hochzeit", "fr": "Noces d’Or", "it": "Nozze d’Oro", "es": "Bodas de Oro", "nl": "Gouden Huwelijk", "be": "Gouden Huwelijk"},
            {"label": "变体三", "chinese": "钻石婚（60）", "de": "Diamantene Hochzeit", "fr": "Noces de Diamant", "it": "Nozze di Diamante", "es": "Bodas de Diamante", "nl": "Diamanten Huwelijk", "be": "Diamanten Huwelijk"},
        ],
        "prices": {"de": "14.99", "fr": "16.99", "it": "17.99", "es": "19.99", "nl": "16.99", "be": "16.99"},
        "chinese": {
            "item_name": "BRANDX 结婚周年纪念木盒",
            "item_highlights": "适合银婚、金婚和钻石婚，可收纳纪念卡片与小件礼物",
            "bullets": [f"【中文卖点{i}】真实产品事实与购买价值。" for i in range(1, 6)],
        },
        "locales": {code: locale_block(code) for code in ("de", "fr", "it", "es", "nl", "be")},
        "limits": {code: {"search_terms_max_bytes": None} for code in ("de", "fr", "it", "es", "nl", "be")},
    }


def uk_payload() -> dict:
    return {
        "template_id": "uk",
        "document_title": "留言薄—上架文档",
        "marketplace": "英国",
        "account": "英国——UK-ACCOUNT",
        "dimensions_cm": "30*20*3厘米",
        "weight_g": "800 克",
        "cost_cny": "10.00 元",
        "lead_time": "10 天",
        "variants": [
            {"label": "变体一", "chinese": "生日", "english": "Birthday", "price": "16.99"},
            {"label": "变体二", "chinese": "婚礼", "english": "Wedding", "price": "16.99"},
            {"label": "变体三", "chinese": "迎婴", "english": "Baby Shower", "price": "16.99"},
        ],
        "chinese": {
            "item_name": "BRANDX 留言薄套装",
            "item_highlights": "适合生日、婚礼与迎婴派对，用于宾客签到和留言纪念",
            "bullets": [{"lead": f"【卖点{i}】", "body": "真实产品事实与购买价值。"} for i in range(1, 6)],
            "keywords": TEST_ZH_KEYWORDS.copy(),
        },
        "english": {
            "category": "Home & Kitchen›Guestbooks",
            "category_evidence": test_category_proof("UK", "Home & Kitchen›Guestbooks"),
            "item_name": "BRANDX Guest Book Set",
            "item_highlights": "For weddings, birthdays and baby showers; captures guest names and messages",
            "bullets": [f"Verified product fact and buyer value {i}." for i in range(1, 6)],
            "keywords": TEST_EN_KEYWORDS.copy(),
            "keyword_evidence": test_keyword_proofs("UK", TEST_EN_KEYWORDS),
            "keyword_shortfall": None,
            "backend_search_terms": ["guest book", "sign in"],
        },
        "limits": {"search_terms_max_bytes": None},
    }


class TemplateRoutingTests(unittest.TestCase):
    def test_new_feishu_listing_requires_work_record_parent_creation_and_readback(self):
        for phrase in (
            "MY_LIBRARY_DELIVERY_V3",
            "--parent-token",
            "wiki +node-list --space-id my_library",
            "wiki +node-get",
            "parent_node_token",
            "产品开发工作记录",
        ):
            self.assertIn(phrase, SKILL_TEXT)

    def test_skill_requires_paired_document_titles_and_copyable_keyword_lines(self):
        self.assertIn("<简短产品名>-上架文档", SKILL_TEXT)
        self.assertIn("<简短产品名>-开发文档", SKILL_TEXT)
        self.assertIn("Chinese keyword line only uses Chinese", SKILL_TEXT)
        self.assertIn("English keyword line only uses English", SKILL_TEXT)
        self.assertIn("do not add parentheses", SKILL_TEXT)
        self.assertIn("backend_search_terms", SKILL_TEXT)

    def run_cli(self, *args: str) -> subprocess.CompletedProcess:
        environment = os.environ.copy()
        environment["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run(
            [sys.executable, *map(str, args)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=environment,
        )

    def test_eu_payload_selects_eu_template_and_validates(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "eu.json"
            output = root / "eu.docx"
            data.write_text(json.dumps(eu_payload(), ensure_ascii=False), encoding="utf-8")

            filled = self.run_cli(FILL, data, output)
            self.assertEqual(filled.returncode, 0, filled.stderr)
            fill_report = json.loads(filled.stdout)
            self.assertEqual(fill_report["template_id"], "eu")

            checked = self.run_cli(VALIDATE, output, "--data", data)
            self.assertEqual(checked.returncode, 0, checked.stderr + checked.stdout)
            report = json.loads(checked.stdout)
            self.assertTrue(report["valid"])
            self.assertEqual(report["template_id"], "eu")
            self.assertEqual(report["body_paragraphs"], 92)
            self.assertEqual(report["table_rows"], 5)
            self.assertEqual(report["table_columns"], 8)
            self.assertEqual(report["locale_bullets"], {"de": 5, "fr": 5, "it": 5, "es": 5, "nl": 5, "be": 5})
            self.assertEqual(
                report["locale_item_name_characters"]["de"],
                len(eu_payload()["locales"]["de"]["item_name"]),
            )
            self.assertEqual(
                report["locale_item_highlights_characters"]["de"],
                len(eu_payload()["locales"]["de"]["item_highlights"]),
            )

    def test_eu_display_keywords_and_backend_search_terms_are_separate(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            payload = eu_payload()
            payload["locales"]["de"]["keywords"] = [
                "very long display phrase for the document",
                "another verified display phrase",
            ] + [f"additional display phrase {i}" for i in range(8)]
            payload["locales"]["de"]["keyword_evidence"] = test_keyword_proofs("DE", payload["locales"]["de"]["keywords"])
            payload["locales"]["de"]["backend_search_terms"] = ["geschenk", "holzbox"]
            payload["limits"]["de"]["search_terms_max_bytes"] = 20
            data = root / "eu.json"
            output = root / "eu.docx"
            data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

            filled = self.run_cli(FILL, data, output)
            self.assertEqual(filled.returncode, 0, filled.stderr)
            report = json.loads(filled.stdout)
            self.assertEqual(report["locale_search_terms_utf8_bytes"]["de"], 16)

    def test_eu_marketplace_infers_eu_when_template_id_is_omitted(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            payload = eu_payload()
            del payload["template_id"]
            data = root / "eu.json"
            output = root / "eu.docx"
            data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            result = self.run_cli(FILL, data, output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["template_id"], "eu")

    def test_eu_complete_unused_variant_row_is_allowed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            payload = eu_payload()
            payload["variants"][2] = {"label": "不适用", "chinese": "不适用", "de": "N/A", "fr": "N/A", "it": "N/A", "es": "N/A", "nl": "N/A", "be": "N/A"}
            data = root / "eu.json"
            output = root / "eu.docx"
            data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            filled = self.run_cli(FILL, data, output)
            self.assertEqual(filled.returncode, 0, filled.stderr)
            checked = self.run_cli(VALIDATE, output, "--data", data)
            self.assertEqual(checked.returncode, 0, checked.stderr + checked.stdout)

    def test_eu_partial_unused_variant_row_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            payload = eu_payload()
            payload["variants"][2]["be"] = "N/A"
            data = root / "bad.json"
            output = root / "bad.docx"
            data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            result = self.run_cli(FILL, data, output)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unused EU row", result.stderr)

    def test_duplicate_json_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = json.dumps(eu_payload(), ensure_ascii=False)
            raw = raw.replace('"template_id": "eu"', '"template_id": "uk", "template_id": "eu"', 1)
            data = root / "duplicate.json"
            output = root / "duplicate.docx"
            data.write_text(raw, encoding="utf-8")
            result = self.run_cli(FILL, data, output)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("duplicate JSON key", result.stderr)

    def test_eu_bullet_requires_body_after_lead(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            payload = eu_payload()
            payload["locales"]["de"]["bullets"][0] = "【Nur Titel】"
            data = root / "bad.json"
            output = root / "bad.docx"
            data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            result = self.run_cli(FILL, data, output)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("body", result.stderr)

    def test_eu_prices_must_be_positive_plain_euro_values(self):
        for bad_price in ("0", "0.00", "£1.00", "$2.00", "€3.00"):
            with self.subTest(bad_price=bad_price), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                payload = eu_payload()
                payload["prices"]["de"] = bad_price
                data = root / "bad.json"
                output = root / "bad.docx"
                data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
                result = self.run_cli(FILL, data, output)
                self.assertNotEqual(result.returncode, 0)

    def test_text_fields_reject_numbers_and_control_characters(self):
        cases = (
            ("account", 123),
            ("fr_item_name", "line one\nline two"),
            ("fr_item_name", "line one\u007fline two"),
            ("fr_item_name", "line one\u0085line two"),
            ("fr_item_name", "line one\u2028line two"),
        )
        for case, value in cases:
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                payload = eu_payload()
                if case == "account":
                    payload["account"] = value
                else:
                    payload["locales"]["fr"]["item_name"] = value
                data = root / "bad.json"
                output = root / "bad.docx"
                data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
                result = self.run_cli(FILL, data, output)
                self.assertNotEqual(result.returncode, 0)

    def test_eu_template_cannot_be_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "eu.json"
            collision = root / "mother.docx"
            data.write_text(json.dumps(eu_payload(), ensure_ascii=False), encoding="utf-8")
            collision.write_bytes((SKILL / "assets" / "sample-eu-listing-template.docx").read_bytes())
            before = hashlib.sha256(collision.read_bytes()).hexdigest()
            result = self.run_cli(FILL, data, collision, "--template", collision)
            after = hashlib.sha256(collision.read_bytes()).hexdigest()
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)

    def test_eu_validator_rejects_missing_styles_part(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "eu.json"
            output = root / "eu.docx"
            tampered = root / "tampered.docx"
            data.write_text(json.dumps(eu_payload(), ensure_ascii=False), encoding="utf-8")
            filled = self.run_cli(FILL, data, output)
            self.assertEqual(filled.returncode, 0, filled.stderr)
            with zipfile.ZipFile(output) as source, zipfile.ZipFile(tampered, "w") as target:
                for info in source.infolist():
                    if info.filename != "word/styles.xml":
                        target.writestr(info, source.read(info.filename))
            checked = self.run_cli(VALIDATE, tampered, "--data", data)
            self.assertNotEqual(checked.returncode, 0)
            self.assertIn("package member list differs", checked.stdout)

    def test_eu_validator_rejects_duplicate_zip_members(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "eu.json"
            output = root / "eu.docx"
            tampered = root / "duplicate-member.docx"
            data.write_text(json.dumps(eu_payload(), ensure_ascii=False), encoding="utf-8")
            filled = self.run_cli(FILL, data, output)
            self.assertEqual(filled.returncode, 0, filled.stderr)
            tampered.write_bytes(output.read_bytes())
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                with zipfile.ZipFile(tampered, "a") as package:
                    package.writestr("word/document.xml", package.read("word/document.xml"))
            checked = self.run_cli(VALIDATE, tampered, "--data", data)
            self.assertNotEqual(checked.returncode, 0)
            self.assertIn("duplicate", checked.stdout.lower())

    def test_explicit_uk_payload_still_uses_uk_template(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "uk.json"
            output = root / "uk.docx"
            data.write_text(json.dumps(uk_payload(), ensure_ascii=False), encoding="utf-8")
            filled = self.run_cli(FILL, data, output)
            self.assertEqual(filled.returncode, 0, filled.stderr)
            self.assertEqual(json.loads(filled.stdout)["template_id"], "uk")
            checked = self.run_cli(VALIDATE, output, "--data", data)
            self.assertEqual(checked.returncode, 0, checked.stderr + checked.stdout)
            report = json.loads(checked.stdout)
            self.assertEqual((report["body_paragraphs"], report["table_rows"], report["table_columns"]), (32, 4, 4))
            self.assertEqual(
                report["english_item_name_characters"],
                len(uk_payload()["english"]["item_name"]),
            )
            self.assertEqual(
                report["english_item_highlights_characters"],
                len(uk_payload()["english"]["item_highlights"]),
            )

    def test_uk_writes_bilingual_keyword_lines_with_chinese_delimiter(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            payload = uk_payload()
            data = root / "uk.json"
            output = root / "uk.docx"
            data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

            filled = self.run_cli(FILL, data, output)
            self.assertEqual(filled.returncode, 0, filled.stderr)
            checked = self.run_cli(VALIDATE, output, "--data", data)
            self.assertEqual(checked.returncode, 0, checked.stderr + checked.stdout)
            report = json.loads(checked.stdout)
            self.assertEqual(report["body_paragraphs"], 32)

            with zipfile.ZipFile(output) as package:
                document = etree.fromstring(package.read("word/document.xml"))
            namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
            paragraphs = [
                "".join(paragraph.xpath(".//w:t/text()", namespaces=namespace))
                for paragraph in document.xpath("/w:document/w:body/w:p", namespaces=namespace)
            ]
            self.assertEqual(paragraphs.count("关键词："), 2)
            self.assertIn("、".join(TEST_ZH_KEYWORDS), paragraphs)
            self.assertIn("、".join(TEST_EN_KEYWORDS), paragraphs)
            self.assertIn("商品名称（75字符）：BRANDX Guest Book Set", paragraphs)
            self.assertIn(
                "商品亮点（125字符）：For weddings, birthdays and baby showers; captures guest names and messages",
                paragraphs,
            )
            self.assertNotIn("标题：", paragraphs)

    def test_uk_display_keywords_and_backend_search_terms_are_separate(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            payload = uk_payload()
            payload["english"]["keywords"] = [
                "guest book for wedding reception",
                "guest book for birthday party",
                "guest book for baby shower",
            ] + [f"additional display phrase {i}" for i in range(7)]
            payload["english"]["keyword_evidence"] = test_keyword_proofs("UK", payload["english"]["keywords"])
            payload["english"]["backend_search_terms"] = ["guestbook", "signing book"]
            payload["limits"]["search_terms_max_bytes"] = 25
            data = root / "uk.json"
            output = root / "uk.docx"
            data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

            filled = self.run_cli(FILL, data, output)
            self.assertEqual(filled.returncode, 0, filled.stderr)
            report = json.loads(filled.stdout)
            self.assertEqual(report["backend_search_terms_utf8_bytes"], 22)

    def test_uk_backend_search_terms_limit_does_not_use_display_keywords(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            payload = uk_payload()
            payload["english"]["keywords"] = TEST_EN_KEYWORDS.copy()
            payload["english"]["backend_search_terms"] = ["this backend search term is too long"]
            payload["limits"]["search_terms_max_bytes"] = 10
            data = root / "uk.json"
            output = root / "uk.docx"
            data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

            filled = self.run_cli(FILL, data, output)
            self.assertNotEqual(filled.returncode, 0)
            self.assertIn("backend_search_terms", filled.stderr)

    def test_uk_price_rejects_non_gbp_currency_symbols(self):
        for bad_price in ("$16.99", "€16.99"):
            with self.subTest(bad_price=bad_price), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                payload = uk_payload()
                payload["variants"][0]["price"] = bad_price
                data = root / "bad.json"
                output = root / "bad.docx"
                data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
                result = self.run_cli(FILL, data, output)
                self.assertNotEqual(result.returncode, 0)

    def test_eu_payload_rejects_missing_locale(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            payload = eu_payload()
            del payload["locales"]["be"]
            data = root / "bad.json"
            output = root / "bad.docx"
            data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            result = self.run_cli(FILL, data, output)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("locales", result.stderr)

    def test_explicit_uk_template_cannot_use_eu_marketplace(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            payload = eu_payload()
            payload["template_id"] = "uk"
            data = root / "mismatch.json"
            output = root / "mismatch.docx"
            data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            result = self.run_cli(FILL, data, output)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("template", result.stderr.lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
