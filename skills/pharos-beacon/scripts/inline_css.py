#!/usr/bin/env python3
"""Make an Exodus mockup self-contained.

Replaces <link rel="stylesheet" href="./assets/exodus-mantine.css" /> with the
kit CSS inside a <style> tag, so the HTML opens correctly on its own (as an
artifact, a single attachment, or anywhere without the assets folder).

Usage: python inline_css.py <input.html> <output.html>
"""
import re
import sys
from pathlib import Path

CSS = Path(__file__).resolve().parent.parent / "assets" / "exodus-mantine.css"
LINK = re.compile(r'<link[^>]*href="\.?/?assets/exodus-mantine\.css"[^>]*/?>')


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit("Usage: inline_css.py <input.html> <output.html>")
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    html = src.read_text(encoding="utf-8")
    if not LINK.search(html):
        sys.exit("Link ke ./assets/exodus-mantine.css tidak ditemukan; cek boilerplate.")
    css = CSS.read_text(encoding="utf-8")
    html = LINK.sub(lambda _: "<style>\n" + css + "\n</style>", html, count=1)
    dst.write_text(html, encoding="utf-8")
    print(f"OK: {dst} ({dst.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
