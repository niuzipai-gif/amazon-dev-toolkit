from copy import deepcopy
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
import unittest

from docx_template import validate_payload
from listing_field_gate import (backend_terms, category_evidence, display_keywords,
                                extract_feishu_fields, keyword_provenance, validate_release)
from test_template_routing import uk_payload, eu_payload, test_keyword_proofs


NOW = datetime(2026, 10, 16, 8, tzinfo=timezone.utc)
TERMS = ["card holder", "phone wallet", "magnetic wallet", "folding wallet",
         "wallet stand", "card sleeve", "travel wallet", "slim cardholder",
         "phone cardholder", "wallet with window"]


def proof():
    # Synthetic records test validation, not actual Amazon existence.
    return {"marketplace": "BE", "front_end_status": "verified", "category_usage": "competitor_reference", "seller_selection_status": "not_checked", "product_fit": "verified", "product_fit_reason": "Synthetic same-form test fixture", "raw_evidence_ref": "test-only-record", "unresolved_conflict": False,
            "observed_path": "High-tech > Accessoires > Porte-cartes adhésifs",
            "source_kind": "product_breadcrumb",
            "source_url": "https://www.amazon.com.be/dp/B0D9W9VYPN",
            "node_id": "27862699031", "checked_at": NOW.isoformat()}


def ledger():
    return {"chinese_keywords": ["中文词" + str(i) for i in range(10)], "markets": {"BE": {
        "category": proof()["observed_path"], "category_evidence": proof(),
        "keywords": TERMS.copy(), "keyword_evidence": test_keyword_proofs("BE", TERMS, NOW.isoformat()),
        "keyword_shortfall": None, "backend_search_terms": ["cardholder", "folding sleeve"]}}}


def xml_for(data):
    block = data["markets"]["BE"]
    return ("<h1>二、中文</h1><p>关键词：</p><p>" + "、".join(data["chinese_keywords"])
            + "</p><h3>比利时语（荷兰语、类目法语）</h3><p>类目：</p><p>"
            + block["category"].replace(">", "&gt;") + "</p><p>关键词：</p><p>"
            + "、".join(block["keywords"]) + "</p>")


def trends_record(word, market="BE"):
    geo = "GB" if market == "UK" else market
    return {"keyword": word, "source": "google_trends", "marketplace": market,
            "relevance": "direct", "checked_at": NOW.isoformat(), "geo": geo,
            "query_type": "search_term", "search_type": "web", "time_range": "today 12-m",
            "source_url": "https://trends.google.com/trends/explore?" + urlencode({
                "q": word, "geo": geo, "date": "today 12-m"}),
            "interest_points": [{"date": "2026-10-01", "value": 20, "is_partial": False},
                                {"date": "2026-10-08", "value": 30, "is_partial": False}]}


def fallback_records():
    return (test_keyword_proofs("BE", TERMS[:5], NOW.isoformat())
            + [trends_record(word) for word in TERMS[5:8]])


SHORTFALL = {"sellersprite_qualified_count": 5, "reason": "exhausted_relevant_pool",
             "research_summary": "SYNTHETIC TEST: completed relevant target-market seed and competitor queries"}


class ListingFieldGateTests(unittest.TestCase):
    def test_docx_accepts_conditional_fallback_and_rejects_missing_source_proof(self):
        data = uk_payload()
        data["chinese"]["keywords"] = data["chinese"]["keywords"][:8]
        block = data["english"]
        block["keywords"] = TERMS[:8]
        block["keyword_evidence"] = (test_keyword_proofs("UK", TERMS[:5])
                                       + [trends_record(word, "UK") for word in TERMS[5:8]])
        for record in block["keyword_evidence"]:
            record["checked_at"] = datetime.now(timezone.utc).isoformat()
            if record["source"] == "google_trends":
                today = datetime.now(timezone.utc).date()
                record["interest_points"] = [
                    {"date": (today - timedelta(days=days)).isoformat(), "value": 20, "is_partial": False}
                    for days in (14, 7)]
        block["keyword_shortfall"] = SHORTFALL.copy()
        self.assertEqual(len(validate_payload(data)["english"]["keywords"]), 8)
        block["keyword_evidence"].pop()
        with self.assertRaisesRegex(ValueError, "every selected phrase"):
            validate_payload(data)

    def test_feishu_readback_reports_mixed_sources_without_relabeling_trends(self):
        data = ledger()
        data["chinese_keywords"] = data["chinese_keywords"][:8]
        data["markets"]["BE"].update(keywords=TERMS[:8], keyword_evidence=fallback_records(),
                                     keyword_shortfall=SHORTFALL.copy())
        data["feishu_xml"] = xml_for(data)
        report = validate_release(data, NOW)
        self.assertEqual(report["markets"]["BE"]["keyword_sources"],
                         {"sellersprite": 5, "google_trends": 3})
        data["markets"]["BE"]["keyword_shortfall"] = None
        with self.assertRaisesRegex(ValueError, "documented"):
            validate_release(data, NOW)

    def test_every_selected_phrase_requires_positive_sellersprite_evidence(self):
        records = test_keyword_proofs("BE", TERMS, NOW.isoformat())
        self.assertEqual(keyword_provenance(TERMS, "BE", records, now=NOW)["sellersprite"], 10)
        for field, value in (("searches", None), ("searches", 0), ("searches", True),
                             ("searches", float("nan")), ("marketplace", "NL"), ("source", "sif"),
                             ("keyword", "unselected term"), ("data_period", "")):
            bad = deepcopy(records)
            bad[0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                keyword_provenance(TERMS, "BE", bad, now=NOW)
        with self.assertRaises(ValueError):
            keyword_provenance(TERMS, "BE", records[:-1], now=NOW)

    def test_google_trends_only_fills_a_documented_shortfall_to_eight(self):
        self.assertEqual(keyword_provenance(TERMS[:8], "BE", fallback_records(), SHORTFALL, NOW),
                         {"sellersprite": 5, "google_trends": 3})
        for shortfall in (None, {**SHORTFALL, "sellersprite_qualified_count": 8},
                          {**SHORTFALL, "sellersprite_qualified_count": 4},
                          {**SHORTFALL, "research_summary": ""}):
            with self.subTest(shortfall=shortfall), self.assertRaises(ValueError):
                keyword_provenance(TERMS[:8], "BE", fallback_records(), shortfall, NOW)
        records = test_keyword_proofs("BE", TERMS[:8], NOW.isoformat()) + [trends_record(TERMS[8])]
        with self.assertRaises(ValueError):
            keyword_provenance(TERMS[:9], "BE", records, {**SHORTFALL, "sellersprite_qualified_count": 8}, NOW)

    def test_google_trends_wrong_country_topic_zero_noise_or_partial_does_not_qualify(self):
        bad_records = []
        for field, value in (("geo", "NL"), ("query_type", "topic"),
                             ("source_url", "https://trends.google.com/trends/explore?q=other&geo=BE&date=today+12-m")):
            bad_records.append({**trends_record(TERMS[5]), field: value})
        for points in ([{"date": "2026-10-01", "value": 0, "is_partial": False}],
                       [{"date": "2026-10-01", "value": 100, "is_partial": False}],
                       [{"date": day, "value": 10, "is_partial": True} for day in ("2026-10-01", "2026-10-08")],
                       [{"date": day, "value": 10, "is_partial": False} for day in ("2026-10-01", "2026-10-02")]):
            bad_records.append({**trends_record(TERMS[5]), "interest_points": points})
        for bad_record in bad_records:
            records = fallback_records()
            records[5] = bad_record
            with self.subTest(record=bad_record), self.assertRaises(ValueError):
                keyword_provenance(TERMS[:8], "BE", records, SHORTFALL, NOW)

    def test_unsupported_market_can_use_eight_trends_terms_without_claiming_sellersprite(self):
        records = [trends_record(word) for word in TERMS[:8]]
        shortfall = {**SHORTFALL, "sellersprite_qualified_count": 0, "reason": "marketplace_unsupported"}
        self.assertEqual(keyword_provenance(TERMS[:8], "BE", records, shortfall, NOW),
                         {"sellersprite": 0, "google_trends": 8})

    def test_eight_to_fifteen_pass_but_seven_and_sixteen_fail(self):
        self.assertEqual(display_keywords(TERMS), TERMS)
        fifteen = TERMS + [f"additional wallet {i}" for i in range(5)]
        self.assertEqual(len(display_keywords(TERMS[:8])), 8)
        self.assertEqual(len(display_keywords(fifteen)), 15)
        for bad in (TERMS[:7], fifteen + ["sixteenth phrase"]):
            with self.subTest(count=len(bad)), self.assertRaisesRegex(ValueError, "8–15"):
                display_keywords(bad)

    def test_unicode_case_and_spacing_duplicates_do_not_fill_count(self):
        bad = TERMS.copy()
        bad[-1] = "ＣＡＲＤ   HOLDER"
        with self.assertRaisesRegex(ValueError, "duplicate"):
            display_keywords(bad)
        bad[-1] = "new phrase、another phrase"
        with self.assertRaisesRegex(ValueError, "separators"):
            display_keywords(bad)

    def test_utf8_boundary_includes_spaces_and_accents(self):
        self.assertEqual(backend_terms(["é" * 124 + "a"]), 249)
        with self.assertRaisesRegex(ValueError, "250 UTF-8 bytes"):
            backend_terms(["é" * 125])
        with self.assertRaisesRegex(ValueError, "250 UTF-8 bytes"):
            backend_terms(["a" * 248, "b"])

    def test_null_or_inflated_limit_cannot_disable_249_cap(self):
        for limit in (None, 250, 1000):
            with self.subTest(limit=limit), self.assertRaisesRegex(ValueError, "limit is 249"):
                backend_terms(["a" * 250], limit)
        with self.assertRaisesRegex(ValueError, "limit is 10"):
            backend_terms(["elevenbytes"], 10)

    def test_backend_rejects_repeated_words_and_list_punctuation(self):
        for bad in (["phone wallet", "phone sleeve"], ["wallet、holder"]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                backend_terms(bad)

    def test_category_requires_same_storefront_observed_path_and_node(self):
        data = proof()
        category_evidence(data["observed_path"], "BE", data, NOW)
        for key, value in (("marketplace", "FR"), ("source_url", "https://www.amazon.fr/dp/B0D9W9VYPN"),
                           ("source_url", "https://www.amazon.com.be.evil.test/b?node=27862699031"),
                           ("source_url", "https://www.amazon.com.be/s?k=wallet"),
                           ("observed_path", "Invented > translated category")):
            bad = {**data, key: value}
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                category_evidence(data["observed_path"], "BE", bad, NOW)
        data.update(source_kind="category_page", source_url="https://www.amazon.com.be/b?node=123")
        with self.assertRaisesRegex(ValueError, "node_id"):
            category_evidence(data["observed_path"], "BE", data, NOW)

    def test_category_evidence_must_be_fresh_and_timezone_aware(self):
        for date in ((NOW - timedelta(days=2)).isoformat(), (NOW + timedelta(hours=1)).isoformat(),
                     "2026-10-16T08:00:00", None):
            with self.subTest(date=date), self.assertRaises(ValueError):
                category_evidence(proof()["observed_path"], "BE", {**proof(), "checked_at": date}, NOW)

    def test_feishu_readback_verifies_actual_fields_and_all_delivered_markets(self):
        data = ledger()
        data["feishu_xml"] = xml_for(data)
        self.assertTrue(validate_release(data, NOW)["valid"])
        for bad_xml in (data["feishu_xml"].replace("wallet with window", "new phrase"),
                        data["feishu_xml"].replace("High-tech", "Wrong parent"),
                        data["feishu_xml"] + "<h3>法语</h3>",
                        data["feishu_xml"].replace("、wallet with window", "")):
            with self.subTest(xml=bad_xml), self.assertRaises(ValueError):
                validate_release({**data, "feishu_xml": bad_xml}, NOW)

    def test_duplicate_or_empty_feishu_keyword_blocks_fail(self):
        data = ledger()
        for extra in ("<p>关键词：</p><p>duplicate</p>", "<p>关键词：</p>"):
            with self.assertRaises(ValueError):
                extract_feishu_fields(xml_for(data) + extra, data["markets"])

    def test_us_english_and_all_six_eu_sections_are_checked(self):
        data = ledger()
        us = data["markets"].pop("BE")
        us["category_evidence"].update(marketplace="US", source_url="https://www.amazon.com/dp/B0D9W9VYPN")
        for record in us["keyword_evidence"]:
            record["marketplace"] = "US"
        data["markets"]["US"] = us
        data["feishu_xml"] = xml_for(ledger()).replace("比利时语（荷兰语、类目法语）", "三、英语")
        self.assertTrue(validate_release(data, NOW)["valid"])
        eu = eu_payload()
        markets = {code.upper(): {**block, "search_terms_max_bytes": 249}
                   for code, block in eu["locales"].items()}
        for block in markets.values():
            block["category_evidence"]["checked_at"] = NOW.isoformat()
            for record in block["keyword_evidence"]:
                record["checked_at"] = NOW.isoformat()
        data = {"markets": markets, "chinese_keywords": ledger()["chinese_keywords"]}
        headings = {"DE": "德语", "FR": "法语", "IT": "意大利语", "ES": "西班牙语",
                    "NL": "荷兰语", "BE": "比利时语（荷兰语）"}
        xml = "<h1>二、中文</h1><p>关键词：" + "、".join(data["chinese_keywords"]) + "</p>"
        for market, block in markets.items():
            xml += ("<h3>" + headings[market] + "</h3><p>类目：" + block["category"]
                    + "</p><h3>关键词：</h3><p>" + "、".join(block["keywords"]) + "</p>")
        data["feishu_xml"] = xml
        self.assertEqual(len(validate_release(data, NOW)["markets"]), 6)
        del data["markets"]["BE"]
        with self.assertRaisesRegex(ValueError, "sections"):
            validate_release(data, NOW)

    def test_docx_payload_requires_evidence_for_every_country(self):
        for make in (uk_payload, eu_payload):
            data = make()
            block = data["english"] if "english" in data else data["locales"]["be"]
            del block["category_evidence"]
            with self.assertRaisesRegex(ValueError, "category_evidence"):
                validate_payload(data)

    def test_docx_payload_enforces_display_count_and_nonoptional_byte_cap(self):
        for mutate in (lambda b: b.update(keywords=TERMS[:7]),
                       lambda b: b.update(backend_search_terms=["a" * 250])):
            data = uk_payload()
            mutate(data["english"])
            with self.assertRaises(ValueError):
                validate_payload(data)


if __name__ == "__main__":
    unittest.main()
