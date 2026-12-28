#!/usr/bin/env python3
"""Report repeated books in sources/: identical files, or the same title in another format or edition."""
import hashlib
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "sources"
TYPES = {".pdf", ".epub", ".mobi", ".azw", ".azw3", ".docx", ".txt", ".rtf"}


def title(path):
    stem = re.sub(r"@\w+", " ", path.stem.lower())  # channel tags such as @some_channel
    name = re.sub(r"[\(\[].*?[\)\]]", " ", stem).replace("_", " ").replace(".", " ")
    name = re.sub(r"\b(\d+(st|nd|rd|th)|first|second|third|fourth)\s+(ed|edition)\b", " ", name)
    return " ".join(re.findall(r"[a-z0-9]+", name.replace("'", "").replace("\u2019", "")))


# Cloned guides are folders holding .git; only loose book files are compared.
clones = {p.parent for p in ROOT.glob("*/.git")}
books = [p for p in sorted(ROOT.rglob("*"))
         if p.is_file() and p.suffix.lower() in TYPES and not clones & set(p.parents)]
groups = defaultdict(list)
for book in books:
    with book.open("rb") as handle:
        groups["same file", hashlib.file_digest(handle, "sha256").hexdigest()].append(book)
    groups["same title", title(book)].append(book)

repeats = [(kind, paths) for (kind, _), paths in groups.items() if len(paths) > 1]
for kind, paths in repeats:
    print(f"{kind}:", *(f"  {p.relative_to(ROOT)}" for p in paths), sep="\n")
print(f"{len(books)} book files checked, {len(repeats)} repeat groups")
sys.exit(bool(repeats))
