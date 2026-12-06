"""Synthetic boundary tests; fixture words and metrics are not market evidence."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import unittest

from listing_field_gate import display_keywords, keyword_provenance, validate_keyword_review

NOW = datetime(2026, 10, 29, 9, tzinfo=timezone.utc)
WORDS = [f"synthetic chart phrase {i}" for i in range(7)]


def review():
    return {"stage": "scoped_update", "scope_reason": "Synthetic seven-term field update",
            "marketplace": "UK", "keywords": WORDS.copy(), "readback_keywords": WORDS.copy(),
            "keyword_evidence": [
                {"keyword": w, "marketplace": "UK", "source": "sellersprite", "relevance": "direct",
                 "searches": 100, "data_period": "2026-09", "source_ref": "SYNTHETIC fixture",
                 "checked_at": NOW.isoformat(), "role": "primary" if i < 3 else "explore",
                 "decision_reason": "SYNTHETIC tested field eligibility, not a performance claim"}
                for i, w in enumerate(WORDS)]}


class ScopedKeywordReviewTests(unittest.TestCase):
    def test_cli_requires_explicit_review_mode_and_reports_limited_scope(self):
        data = review()
        for record in data["keyword_evidence"]:
            record["checked_at"] = datetime.now(timezone.utc).isoformat()
        command = [sys.executable, "-B", str(Path(__file__).with_name("listing_field_gate.py")), "-"]
        raw = json.dumps(data)
        default = subprocess.run(command, input=raw, capture_output=True, text=True)
        self.assertNotEqual(default.returncode, 0)
        explicit = subprocess.run(command + ["--mode", "keyword-review"], input=raw,
                                  capture_output=True, text=True)
        self.assertEqual(explicit.returncode, 0, explicit.stderr + explicit.stdout)
        self.assertFalse(json.loads(explicit.stdout)["release_ready"])

    def test_seven_valid_words_pass_review_but_not_final(self):
        data = review()
        report = validate_keyword_review(data, NOW)
        self.assertTrue(report["valid"])
        self.assertFalse(report["release_ready"])
        self.assertEqual(report["scope"], "selected_keyword_field_only")
        self.assertIn("protected_blocks", report["not_checked"])
        with self.assertRaisesRegex(ValueError, "8–15"):
            keyword_provenance(WORDS, "UK", data["keyword_evidence"], now=NOW)

    def test_eight_words_still_do_not_certify_release(self):
        data = review()
        record = deepcopy(data["keyword_evidence"][0]);record["keyword"] = "synthetic eighth phrase"
        data["keywords"].append(record["keyword"]);data["readback_keywords"].append(record["keyword"])
        data["keyword_evidence"].append(record)
        self.assertFalse(validate_keyword_review(data, NOW)["release_ready"])

    def test_cannot_relabel_review_as_final_or_omit_scope(self):
        for changes in ({"stage": "final"}, {"stage": None}, {"scope_reason": ""}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate_keyword_review({**review(), **changes}, NOW)

    def test_wrong_market_source_missing_or_trace_demand_fail(self):
        for key, value in [("marketplace", "DE"), ("source", "sif"), ("searches", None),
                           ("searches", 0), ("searches", 1), ("searches", .5), ("searches", True),
                           ("searches", float("nan")), ("relevance", "adjacent"), ("source_ref", "")]:
            data = review();data["keyword_evidence"][0][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                validate_keyword_review(data, NOW)

    def test_missing_evidence_and_stale_observation_fail(self):
        data = review();data["keyword_evidence"].pop()
        with self.assertRaises(ValueError):validate_keyword_review(data, NOW)
        data = review();data["keyword_evidence"][0]["checked_at"] = (NOW-timedelta(days=31)).isoformat()
        with self.assertRaisesRegex(ValueError, "stale"):validate_keyword_review(data, NOW)

    def test_excluded_or_unexplained_word_cannot_enter_display_field(self):
        for key, value in [("role", "excluded"), ("role", None), ("decision_reason", "")]:
            data = review();data["keyword_evidence"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):validate_keyword_review(data, NOW)

    def test_no_empty_or_duplicate_padding(self):
        for words in ([], WORDS + ["  SYNTHETIC   CHART PHRASE 0  "], WORDS + [f"filler {i}" for i in range(9)]):
            data = review();data["keywords"] = words
            with self.subTest(words=words), self.assertRaises(ValueError):validate_keyword_review(data, NOW)

    def test_actual_readback_required_and_order_checked(self):
        for observed in (None, [], WORDS[::-1], WORDS[:-1], WORDS[:-1]+["wrong phrase"]):
            data = review();data["readback_keywords"] = observed
            with self.subTest(observed=observed), self.assertRaises(ValueError):validate_keyword_review(data, NOW)

    def test_draft_subset_keeps_the_same_evidence_rules(self):
        data = review();data["stage"] = "draft"
        self.assertTrue(validate_keyword_review(data, NOW)["valid"])
        data["keyword_evidence"][0]["searches"] = None
        with self.assertRaises(ValueError):validate_keyword_review(data, NOW)

    def test_final_gate_also_rejects_trace_volume(self):
        data = review();data["keywords"].append("eighth")
        record = deepcopy(data["keyword_evidence"][0]);record.update(keyword="eighth", searches=1)
        data["keyword_evidence"].append(record)
        with self.assertRaisesRegex(ValueError, "non-trace"):
            keyword_provenance(data["keywords"], "UK", data["keyword_evidence"], now=NOW)
        self.assertEqual(len(display_keywords(data["keywords"])), 8)


if __name__ == "__main__":unittest.main(verbosity=2)
