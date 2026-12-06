"""Verify package-owned workflows share the canonical review evidence gate."""

from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
CONSUMERS = (
    REPOSITORY_ROOT / "skills/amazon-product-development-doc-writer/SKILL.md",
    REPOSITORY_ROOT / "skills/amazon-product-development-doc-writer-lite/SKILL.md",
    REPOSITORY_ROOT / "skills/amazon-listing-doc-writer/SKILL.md",
)
REQUIRED_MARKER = "REVIEW_EVIDENCE_GATE_V1"


class ConsumerIntegrationContractTests(unittest.TestCase):
    def test_canonical_contract_exists(self) -> None:
        contract = REPOSITORY_ROOT / (
            "skills/amazon-review-evidence-analysis/"
            "references/consumer-integration-contract.md"
        )
        self.assertTrue(contract.is_file())
        text = contract.read_text(encoding="utf-8")
        for status in (
            "COMPLETE_PUBLIC",
            "PAGE_LIMITED",
            "SAMPLED",
            "BLOCKED",
            "NOT_REQUIRED",
        ):
            self.assertIn(status, text)

    def test_each_package_consumer_declares_the_gate(self) -> None:
        for consumer in CONSUMERS:
            with self.subTest(consumer=consumer):
                text = consumer.read_text(encoding="utf-8")
                self.assertIn(REQUIRED_MARKER, text)
                self.assertIn("amazon-review-evidence-analysis", text)
                self.assertIn("竞品评论不能成为本品事实", text)


if __name__ == "__main__":
    unittest.main()
