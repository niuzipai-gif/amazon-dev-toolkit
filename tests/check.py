"""Offline checks. Run with Python, lxml, PyYAML and Node installed."""
from pathlib import Path
import json
import os
import re
import subprocess
import sys

import yaml

root = Path(__file__).resolve().parents[1]
os.environ["PYTHONUTF8"] = "1"
skills = sorted(p for p in (root / "skills").iterdir() if p.is_dir() and not p.name.startswith("."))
for folder in skills:
    text = (folder / "SKILL.md").read_text("utf8")
    front = yaml.safe_load(text.split("---", 2)[1])
    if "toolkit.local.json" not in text or "training" not in text:
        raise ValueError(f"Missing training instructions: {folder}")
    desc = front["description"]
    if front["name"] != folder.name or not isinstance(desc, str) or not 0 < len(desc) <= 1024:
        raise ValueError(folder)
    scripts = folder / "scripts"
    if not scripts.is_dir():
        continue
    print(folder.name, flush=True)
    for script in sorted(scripts.glob("*.mjs")):
        subprocess.run(["node", "--check", script], check=True)
    subprocess.run([sys.executable, "-m", "unittest", "discover", "-p", "test_*.py"],
                   cwd=scripts, check=True)
for folder in ("skills", "templates", "docs", "."):
    paths = (root / folder).rglob("*.md") if folder != "." else root.glob("*.md")
    for path in paths:
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text("utf8")):
            if not link.startswith(("http", "#", "<", "{{")) and not (path.parent / link.split("#")[0]).exists():
                raise ValueError(f"{path}: {link}")
config = json.loads((root / "templates/toolkit.example.json").read_text("utf8"))
if config["mode"] != "training":
    raise ValueError("Unsafe training defaults")
print(len(skills), "skill entries checked")
