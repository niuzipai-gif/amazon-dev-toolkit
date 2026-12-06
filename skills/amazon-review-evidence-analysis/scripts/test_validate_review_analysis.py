"""Unit tests for review-evidence payload validation."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parent))

from validate_review_analysis import validate_payload  # noqa: E402


VALID_PAYLOAD = {
    "scope": {
        "marketplace": "US",
        "asin": "B0TEST12345",
        "asin_role": "child",
        "target_variant": "Purple / 64GB",
        "all_variants": False,
        "star_range": {"min": 1, "max": 3},
        "sample_limit": 20,
        "collection_status": "SAMPLED",
    },
    "reviews": [
        {
            "review_id": "review-001",
            "rating": 1,
            "date": "2026-09-01",
            "variant": "Purple / 64GB",
            "source_url": "https://www.amazon.com/review/R1",
            "excerpt": "The device restarts during playback.",
        },
        {
            "review_id": "review-002",
            "rating": 3,
            "date": "2026-09-02",
            "variant": "Purple / 64GB",
            "source_url": "https://www.amazon.com/review/R2",
            "excerpt": "Moving files to the device is confusing.",
        },
    ],
    "themes": [
        {
            "theme_id": "unexpected-restarts",
            "label": "Unexpected restarts",
            "classification": "product_reliability",
            "confidence": "supported",
            "review_ids": ["review-001"],
            "evidence_count": 1,
        }
    ],
}


def issue_codes(payload: dict) -> set[str]:
    return {issue["code"] for issue in validate_payload(payload)}


class ValidateReviewAnalysisTests(unittest.TestCase):
    def test_valid_payload_has_no_issues(self) -> None:
        self.assertEqual(validate_payload(copy.deepcopy(VALID_PAYLOAD)), [])

    def test_missing_marketplace_is_reported(self) -> None:
        payload = copy.deepcopy(VALID_PAYLOAD)
        payload["scope"]["marketplace"] = ""
        self.assertIn("MISSING_MARKETPLACE", issue_codes(payload))

    def test_missing_collection_status_is_reported(self) -> None:
        payload = copy.deepcopy(VALID_PAYLOAD)
        del payload["scope"]["collection_status"]
        self.assertIn("MISSING_COLLECTION_STATUS", issue_codes(payload))

    def test_invalid_collection_status_is_reported(self) -> None:
        payload = copy.deepcopy(VALID_PAYLOAD)
        payload["scope"]["collection_status"] = "ALL_DONE"
        self.assertIn("INVALID_COLLECTION_STATUS", issue_codes(payload))

    def test_duplicate_review_id_is_reported(self) -> None:
        payload = copy.deepcopy(VALID_PAYLOAD)
        payload["reviews"].append(copy.deepcopy(payload["reviews"][0]))
        self.assertIn("DUPLICATE_REVIEW_ID", issue_codes(payload))

    def test_rating_out_of_scope_is_reported(self) -> None:
        payload = copy.deepcopy(VALID_PAYLOAD)
        payload["reviews"][0]["rating"] = 4
        self.assertIn("RATING_OUT_OF_SCOPE", issue_codes(payload))

    def test_review_variant_mismatch_is_reported(self) -> None:
        payload = copy.deepcopy(VALID_PAYLOAD)
        payload["reviews"][0]["variant"] = "Blue / 64GB"
        self.assertIn("REVIEW_VARIANT_MISMATCH", issue_codes(payload))

    def test_all_variants_scope_is_explicitly_warned(self) -> None:
        payload = copy.deepcopy(VALID_PAYLOAD)
        payload["scope"]["all_variants"] = True
        payload["scope"]["target_variant"] = None
        self.assertIn("ALL_VARIANTS_SCOPE", issue_codes(payload))

    def test_unknown_review_id_in_theme_is_reported(self) -> None:
        payload = copy.deepcopy(VALID_PAYLOAD)
        payload["themes"][0]["review_ids"] = ["not-in-inventory"]
        self.assertIn("THEME_UNKNOWN_REVIEW_ID", issue_codes(payload))

    def test_theme_evidence_count_mismatch_is_reported(self) -> None:
        payload = copy.deepcopy(VALID_PAYLOAD)
        payload["themes"][0]["evidence_count"] = 2
        self.assertIn("THEME_COUNT_MISMATCH", issue_codes(payload))


if __name__ == "__main__":
    unittest.main()
