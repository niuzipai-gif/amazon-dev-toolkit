"""Synthetic regressions for reference categories versus account selection."""
from copy import deepcopy
from datetime import timedelta
import unittest

from listing_field_gate import category_evidence
from test_listing_field_gate import proof, NOW


def mcp_proof():
    data = proof()
    data.update(source_kind="sellersprite_crosscheck", front_end_status="not_checked")
    row = {key: data[key] for key in ("marketplace", "observed_path", "node_id", "checked_at", "raw_evidence_ref")}
    data["asin_detail"] = {**row, "asin": "B0D9W9VYPN"}
    data["product_node"] = dict(row)
    return data


def check(data):
    return category_evidence(data["observed_path"], "BE", data, NOW)


class SelectionTests(unittest.TestCase):
    def test_frontend_does_not_prove_seller_selection(self):
        result = check(proof())
        self.assertFalse(result["seller_central_selectable"])
        self.assertEqual(result["category_usage"], "competitor_reference")

    def test_legacy_missing_status_and_missing_node_fail(self):
        for key in ("seller_selection_status", "category_usage", "node_id", "product_fit", "raw_evidence_ref", "unresolved_conflict"):
            data = proof()
            del data[key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                check(data)

    def test_reference_cannot_be_relabelled_as_selectable(self):
        data = proof()
        data["category_usage"] = "seller_central_verified"
        with self.assertRaisesRegex(ValueError, "competitor_reference"):
            check(data)
        data["seller_selection_status"] = "verified"
        with self.assertRaisesRegex(ValueError, "seller_selection_evidence"):
            check(data)

    def test_backend_not_found_requires_authorized_reference(self):
        data = proof()
        data["seller_selection_status"] = "not_found"
        with self.assertRaisesRegex(ValueError, "reference_authorization"):
            check(data)
        data["reference_authorization"] = "Synthetic user authorization to use competitor reference"
        result = check(data)
        self.assertEqual(result["seller_selection_status"], "not_found")
        self.assertFalse(result["seller_central_selectable"])

    def test_mcp_crosscheck_does_not_require_fake_frontend_visit(self):
        result = check(mcp_proof())
        self.assertEqual(result["source_kind"], "sellersprite_crosscheck")
        self.assertFalse(result["seller_central_selectable"])

    def test_mcp_tree_alone_wrong_country_path_node_asin_or_stale_fails(self):
        for key, value in (("marketplace", "NL"), ("observed_path", "Wrong > Path"),
                           ("node_id", "999"), ("raw_evidence_ref", None),
                           ("checked_at", (NOW - timedelta(days=2)).isoformat())):
            data = mcp_proof()
            data["product_node"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                check(data)
        data = mcp_proof()
        del data["asin_detail"]
        with self.assertRaises(ValueError):
            check(data)
        data = mcp_proof()
        data["asin_detail"]["asin"] = "B000000000"
        with self.assertRaisesRegex(ValueError, "competitor ASIN"):
            check(data)

    def test_real_category_wrong_product_or_conflict_fails(self):
        for key, value in (("product_fit", "not_checked"), ("product_fit_reason", ""), ("unresolved_conflict", True)):
            data = proof()
            data[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                check(data)

    def test_separate_account_evidence_is_required_and_validated(self):
        data = proof()
        data.update(category_usage="seller_central_verified", seller_selection_status="verified")
        seller = {key: data[key] for key in ("marketplace", "node_id", "observed_path", "checked_at", "raw_evidence_ref")}
        seller.update(source_url="https://sellercentral.amazon.com.be/product-search", account_ref="synthetic-account")
        data["seller_selection_evidence"] = seller
        self.assertTrue(check(data)["seller_central_selectable"])
        for key, value in (("marketplace", "NL"), ("node_id", "999"), ("observed_path", "Wrong > Path"),
                           ("source_url", "https://www.amazon.com.be/dp/B0D9W9VYPN"),
                           ("account_ref", ""), ("raw_evidence_ref", ""),
                           ("checked_at", (NOW - timedelta(days=2)).isoformat())):
            bad = deepcopy(data)
            bad["seller_selection_evidence"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                check(bad)
        data.update(source_kind="seller_central", source_url=seller["source_url"], front_end_status="not_checked")
        self.assertTrue(check(data)["seller_central_selectable"])


if __name__ == "__main__":
    unittest.main()
