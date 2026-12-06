from copy import deepcopy
from pathlib import Path
import sys
import unittest


SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

from docx_template import validate_payload
from test_template_routing import eu_payload, uk_payload


def split_fields(
    block: dict,
    name: str = "N" * 75,
    highlights: str = "H" * 125,
) -> None:
    block.pop("title", None)
    block["item_name"] = name
    block["item_highlights"] = highlights


def migrated_uk() -> dict:
    payload = deepcopy(uk_payload())
    split_fields(payload["chinese"], "中" * 75, "亮" * 125)
    split_fields(payload["english"])
    payload["limits"].pop("title_max_chars", None)
    return payload


def migrated_eu() -> dict:
    payload = deepcopy(eu_payload())
    split_fields(payload["chinese"], "中" * 75, "亮" * 125)
    for block in payload["locales"].values():
        split_fields(block)
    for limits in payload["limits"].values():
        limits.pop("title_max_chars", None)
    return payload


class TitleSplitContractTests(unittest.TestCase):
    def test_exact_75_and_125_character_boundaries_pass(self):
        data = validate_payload(migrated_uk())
        self.assertEqual(len(data["english"]["item_name"]), 75)
        self.assertEqual(len(data["english"]["item_highlights"]), 125)

    def test_item_name_76_characters_fails_with_path(self):
        payload = migrated_uk()
        payload["english"]["item_name"] = "N" * 76
        with self.assertRaisesRegex(
            ValueError,
            r"english\.item_name is 76 characters; limit is 75",
        ):
            validate_payload(payload)

    def test_item_highlights_126_characters_fails_with_path(self):
        payload = migrated_eu()
        payload["locales"]["fr"]["item_highlights"] = "H" * 126
        with self.assertRaisesRegex(
            ValueError,
            r"locales\.fr\.item_highlights is 126 characters; limit is 125",
        ):
            validate_payload(payload)

    def test_legacy_title_is_rejected_with_migration_message(self):
        payload = migrated_uk()
        payload["english"]["title"] = "Legacy title"
        with self.assertRaisesRegex(
            ValueError,
            r"english\.title is no longer supported",
        ):
            validate_payload(payload)

    def test_missing_highlights_is_rejected_with_path(self):
        payload = migrated_eu()
        del payload["locales"]["de"]["item_highlights"]
        with self.assertRaisesRegex(ValueError, r"locales\.de\.item_highlights"):
            validate_payload(payload)


if __name__ == "__main__":
    unittest.main()
