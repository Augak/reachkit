from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"


def main():
    if not README.is_file():
        raise SystemExit("README.md is missing")

    text = README.read_text(encoding="utf-8")
    references = set(re.findall(r"<img\b[^>]*\bsrc=[\"']([^\"']+)[\"']", text, re.I))
    references.update(re.findall(r"!?\[[^\]]*\]\(([^)\s]+)", text))

    for reference in sorted(references):
        parsed = urlsplit(reference)
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        target = (ROOT / unquote(parsed.path)).resolve()
        if not target.is_relative_to(ROOT.resolve()):
            raise SystemExit(f"README reference escapes the repository: {reference}")
        if not target.exists():
            raise SystemExit(f"README reference does not exist: {reference}")

    svg_files = sorted((ROOT / "assets").rglob("*.svg"))
    if not svg_files:
        raise SystemExit("No SVG assets found under assets/")
    for svg in svg_files:
        root = ET.parse(svg).getroot()
        if root.tag.rsplit("}", 1)[-1] != "svg":
            raise SystemExit(f"Not an SVG document: {svg.relative_to(ROOT)}")

    print(f"OK: {len(references)} README references resolve; {len(svg_files)} SVG assets parse.")


if __name__ == "__main__":
    main()
