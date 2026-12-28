#!/usr/bin/env python3
"""Extract a PDF, EPUB, Markdown or text book: extract_book.py BOOK OUTPUT_DIR"""
import posixpath
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote


class Text(HTMLParser):
    BLOCK = {"p", "div", "br", "li", "tr", "pre", "h1", "h2", "h3", "h4", "h5", "h6"}

    def __init__(self):
        super().__init__()
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        elif tag in self.BLOCK:
            self.out.append("\n")
            if re.fullmatch(r"h[1-6]", tag):
                self.out.append("#" * int(tag[1]) + " ")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = max(0, self.skip - 1)
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def run(*cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, errors="replace").stdout


def pdf(path):
    pages = run("pdftotext", "-layout", str(path), "-").split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    count = int(re.search(r"^Pages:\s+(\d+)", run("pdfinfo", str(path)), re.M).group(1))
    pages += [""] * (count - len(pages))
    result = []
    with tempfile.TemporaryDirectory() as tmp:
        for n, text in enumerate(pages, 1):
            if len(text.strip()) < 20:  # likely a scanned page
                base = Path(tmp) / f"p{n}"
                run("pdftoppm", "-r", "300", "-f", str(n), "-l", str(n), "-singlefile", "-png", str(path), str(base))
                text = run("tesseract", f"{base}.png", "stdout") or text
                base.with_suffix(".png").unlink()
            result.append(f"[[page {n}]]\n{text.strip()}\n")
    return "\n".join(result)


def epub(path):
    with zipfile.ZipFile(path) as z:
        box = ET.fromstring(z.read("META-INF/container.xml"))
        opf = box.find(".//{*}rootfile").attrib["full-path"]
        root = ET.fromstring(z.read(opf))
        items = {i.attrib["id"]: i.attrib["href"] for i in root.findall(".//{*}manifest/{*}item")}
        result = []
        for ref in root.findall(".//{*}spine/{*}itemref"):
            name = posixpath.normpath(posixpath.join(posixpath.dirname(opf), unquote(items[ref.attrib["idref"]])))
            parser = Text()
            parser.feed(z.read(name).decode("utf-8", "replace"))
            parser.close()
            text = re.sub(r"\n\s*\n+", "\n\n", "".join(parser.out)).strip()
            result.append(f"[[section {name}]]\n{text}\n")
    return "\n".join(result)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    book, outdir = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    kind = book.suffix.lower()
    if kind == ".pdf":
        text = pdf(book)
    elif kind == ".epub":
        text = epub(book)
    elif kind in (".md", ".txt"):
        text = book.read_text(encoding="utf-8", errors="replace")
    else:
        sys.exit(f"Unsupported file type: {kind}")
    outdir.mkdir(parents=True, exist_ok=True)
    target = outdir / f"{book.name}.txt"
    if target.exists():
        sys.exit(f"Already exists, not overwriting: {target}")
    target.write_text(text, encoding="utf-8")
    print(f"{target} ({len(text.split())} words)")


if __name__ == "__main__":
    main()
