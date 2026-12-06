from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ConversionCopyContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        cls.copy = (ROOT / "references" / "copy-framework.md").read_text(encoding="utf-8")
        cls.qa = (ROOT / "references" / "compliance-and-qa.md").read_text(encoding="utf-8")

    def test_skill_requires_promise_state_change_and_anti_manual_gate(self):
        for phrase in (
            "Listing promise",
            "buyer state change",
            "Anti-manual gate",
        ):
            self.assertIn(phrase, self.skill)

    def test_copy_framework_defines_adaptive_mode_and_20_point_gate(self):
        for phrase in (
            "## Adaptive conversion mode",
            "## Listing promise and buyer state change",
            "## Anti-manual gate",
            "## 20-point acceptance rubric",
            "Result appeal",
            "Scene visualisation",
        ):
            self.assertIn(phrase, self.copy)

    def test_qa_rejects_specification_first_copy(self):
        for phrase in (
            "## Anti-manual copy check",
            "first bullet",
            "inventory or specification",
            "three bullets",
            "so what",
        ):
            self.assertIn(phrase, self.qa)

    def test_skill_requires_dual_title_fields_and_no_auto_split(self):
        for phrase in (
            "item_name",
            "item_highlights",
            "75 characters",
            "125 characters",
            "Never auto-split",
        ):
            self.assertIn(phrase, self.skill)

    def test_skill_requires_customer_copy_isolation_and_readback(self):
        for phrase in (
            "CUSTOMER_COPY_GATE_V1",
            "customer-facing listing fields",
            "actual read-back content",
            "fixed account map",
            "competitor-structure review",
        ):
            self.assertIn(phrase, self.skill)

    def test_copy_framework_assigns_distinct_field_roles(self):
        self.assertIn("## Item Name and Item Highlights", self.copy)
        self.assertIn("brand + primary product root", self.copy)
        self.assertIn("remaining verified", self.copy)


if __name__ == "__main__":
    unittest.main()
