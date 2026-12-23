"""Render the combined Nightshade Mile generators document to PDF.

Reads nightshade_mile/all_generators.md and writes nightshade_mile/all_generators.pdf
with headless Chrome (same renderer as make_pdf_bundles).

Run from the NightshadeMile folder:
    python -m worldsmith_planner.render_club_district_combined
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .make_pdf_bundles import CSS, find_chrome, md_to_html

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "nightshade_mile"
IN_MD = SRC / "all_generators.md"
OUT_PDF = SRC / "all_generators.pdf"


def build_html(md: str) -> str:
    body = md_to_html(md)
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<title>Nightshade Mile - all generators combined</title>"
        f"<style>{CSS}</style></head><body>{body}</body></html>"
    )


def main() -> int:
    if not IN_MD.is_file():
        print("Missing all_generators.md. Run make_club_district_combined first.", file=sys.stderr)
        return 1
    chrome = find_chrome()
    if not chrome:
        print("Chrome not found. Set CHROME_PATH to chrome.exe and retry.", file=sys.stderr)
        return 1
    tmp = Path(tempfile.mkdtemp(prefix="wsplan_render_"))
    try:
        html_path = tmp / "all_generators.html"
        html_path.write_text(build_html(IN_MD.read_text(encoding="utf-8")), encoding="utf-8")
        cmd = [chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
               "--no-pdf-header-footer", f"--print-to-pdf={OUT_PDF}", html_path.as_uri()]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if not OUT_PDF.is_file() or OUT_PDF.stat().st_size == 0:
            print("Render failed: " + (proc.stderr or proc.stdout).strip()[-400:], file=sys.stderr)
            return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"Wrote {OUT_PDF} ({OUT_PDF.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
