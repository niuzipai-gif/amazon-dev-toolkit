"""Offline template round trip using only the bundled synthetic test fixtures."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

scripts = Path(__file__).resolve().parents[2] / "skills/amazon-listing-doc-writer/scripts"
sys.path.insert(0, str(scripts))
from test_template_routing import uk_payload, eu_payload


def main():
    root = Path(tempfile.mkdtemp(prefix="training-only-"))
    print(root, flush=True)
    for country, make in (("uk", uk_payload), ("eu", eu_payload)):
        data = root / f"mock-{country}.json"
        output = root / f"mock-{country}.docx"
        payload = make()
        payload["document_title"] = "模拟练习勿提交-" + payload["document_title"]
        data.write_text(json.dumps(payload, ensure_ascii=False, indent=2), "utf8")
        for command in (["fill_template.py", data, output],
                        ["validate_listing_doc.py", output, "--data", data]):
            subprocess.run([sys.executable, *command], cwd=scripts,
                           check=True, stdout=subprocess.DEVNULL)
        print(country, "OK", output)


if __name__ == "__main__":
    main()
