import subprocess
import unittest
from pathlib import Path


class ERPTests(unittest.TestCase):
    def test_guard(self):
        subprocess.run(["node", str(Path(__file__).with_name("test_guard.mjs"))], check=True)

    def test_bulk_image_update_disabled(self):
        result = subprocess.run(["node", str(Path(__file__).with_name("04-images-variants.mjs"))],
                                capture_output=True, encoding="utf-8")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("禁止批量清图", result.stderr)
