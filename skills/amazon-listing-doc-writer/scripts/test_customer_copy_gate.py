from copy import deepcopy
from pathlib import Path
import sys
import unittest


SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

from docx_template import validate_payload
from test_template_routing import eu_payload, uk_payload


class CustomerCopyGateTests(unittest.TestCase):
    def test_chinese_operator_note_in_bullet_is_blocked(self):
        payload = deepcopy(uk_payload())
        payload["chinese"]["bullets"][0]["body"] = "尺寸以实物复核"
        with self.assertRaisesRegex(ValueError, r"chinese.*internal QA/pending wording"):
            validate_payload(payload)

    def test_localized_pending_wording_is_blocked(self):
        payload = deepcopy(eu_payload())
        payload["locales"]["fr"]["item_highlights"] = "À vérifier selon l'échantillon"
        with self.assertRaisesRegex(ValueError, r"locales\.fr.*internal QA/pending wording"):
            validate_payload(payload)

    def test_clean_buyer_copy_passes(self):
        payload = uk_payload()
        data = validate_payload(payload)
        self.assertEqual(data["english"]["item_name"], payload["english"]["item_name"])


if __name__ == "__main__":
    unittest.main()
