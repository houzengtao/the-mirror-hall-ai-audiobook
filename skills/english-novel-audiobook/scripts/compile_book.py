# -*- coding: utf-8 -*-
"""Assemble the reading edition from chapter files and assert every chapter is verbatim."""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402


def anchor(title):
    out = title.lower()
    out = re.sub(r"[^\w\s\u2019-]", "", out)
    return re.sub(r"\s+", "-", out.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    args = ap.parse_args()

    cfg = c.load_project(args.project)
    files = c.chapter_files(cfg)
    if not files:
        sys.exit("chapters/ 裡沒有章節檔")

    parts = [f"# {cfg['book_title']}"]
    if cfg.get("subtitle"):
        parts.append(f"*{cfg['subtitle']}*")
    parts.append("English edition")
    parts.append(f"*{cfg['disclaimer']}*")
    parts.append("## Contents")
    contents = []
    for path in files:
        title = c.read_title(path)
        contents.append(f"- [{title}](#{anchor(cfg['book_title'] + ' ' + title)})")
    parts.append("\n".join(contents))

    body = []
    for path in files:
        body.append(path.read_text(encoding="utf-8").strip())
    parts.append("\n\n---\n\n".join(body))

    book = "\n\n".join(parts) + "\n"
    out = cfg["root"] / f"{re.sub(r'[^A-Za-z0-9]+', '_', cfg['book_title']).strip('_')}_EN.md"
    out.write_text(book, encoding="utf-8")

    full = c.normalize(book)
    missing = [p.name for p in files if c.normalize(p.read_text(encoding="utf-8")) not in full]
    words = len(re.findall(r"[A-Za-z0-9\u2019]+", book))
    print(f"{out} | {len(book.encode('utf-8')):,} bytes | {words:,} words | {len(files)} units")
    if missing:
        sys.exit(f"VERBATIM FAIL: 這些章未完整出現在書裡 -> {missing}")
    print("VERBATIM OK: 每章原文都完整出現在彙總檔")


if __name__ == "__main__":
    main()
