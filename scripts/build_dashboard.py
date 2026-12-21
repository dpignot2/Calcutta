#!/usr/bin/env python3
"""Build calcutta_dashboard.html from the canonical source.

The ONLY file you should edit is dashboard/calcutta_dashboard.jsx.
This script splices it into dashboard/calcutta_dashboard.template.html
and writes dashboard/calcutta_dashboard.html. Never hand-edit the HTML --
it gets overwritten on every build.

Usage:
    python scripts/build_dashboard.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSX = ROOT / "dashboard" / "calcutta_dashboard.jsx"
TEMPLATE = ROOT / "dashboard" / "calcutta_dashboard.template.html"
OUT = ROOT / "dashboard" / "calcutta_dashboard.html"
PLACEHOLDER = "/*__APP_SOURCE__*/"


def main():
    src = JSX.read_text(encoding="utf-8")
    tpl = TEMPLATE.read_text(encoding="utf-8")
    if PLACEHOLDER not in tpl:
        sys.exit(f"ERROR: placeholder {PLACEHOLDER} not found in {TEMPLATE}")
    # Basic sanity checks before writing
    for marker in ("CalcuttaDashboard", "ReactDOM.createRoot"):
        if marker not in src:
            sys.exit(f"ERROR: '{marker}' missing from {JSX} -- refusing to build")
    html = tpl.replace(PLACEHOLDER, src)
    OUT.write_text(html, encoding="utf-8", newline="\n")
    print(f"Built {OUT} ({len(html):,} bytes) from {JSX.name}")


if __name__ == "__main__":
    main()
