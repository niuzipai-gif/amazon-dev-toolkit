import shutil
import subprocess
import unittest
from pathlib import Path


class CartTests(unittest.TestCase):
    def test_disabled_before_browser_access(self):
        for name in ["03-cart-read.mjs", "04-clear-cart.mjs"]:
            path = Path(__file__).with_name(name)
            result = subprocess.run([shutil.which("node") or "node", str(path)],
                                    capture_output=True, encoding="utf-8")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("采购车操作已停用", result.stderr)
            self.assertNotIn("ReferenceError", result.stderr)
