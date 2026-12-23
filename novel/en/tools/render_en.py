# -*- coding: utf-8 -*-
"""Render an annotated English chapter into markdown and a TTS script.

Source format:
TITLE|Prologue — ...
n|narration paragraph
D|dialogue paragraph (outer curly quotes added automatically)
---

Dialogue text should use single curly quotes for any quoted words inside it.
"""
import re
import sys
from pathlib import Path

BOOK = "The Mirror Hall"


def main(src: str, md_out: str, script_out: str):
    lines = Path(src).read_text(encoding="utf-8").splitlines()
    title = None
    blocks = []
    for raw in lines:
        line = raw.rstrip("\n")
        if not line.strip():
            continue
        if line.startswith("TITLE|"):
            title = line.split("|", 1)[1].strip()
            continue
        if line.strip() == "---":
            blocks.append(("---", "", None))
            continue
        if "|" not in line:
            raise SystemExit(f"bad line: {line[:80]}")
        code, text = line.split("|", 1)
        code = code.strip()
        text = text.strip()
        gap = None
        m = re.match(r"^(\d+(?:\.\d+)?)\|(.+)$", text)
        if m:
            gap, text = m.group(1), m.group(2).strip()
        if not code or not text:
            raise SystemExit(f"empty code/text: {line[:80]}")
        blocks.append((code, text, gap))
    if not title:
        raise SystemExit("missing TITLE")

    md = [f"# {title}", ""]
    for code, text, _gap in blocks:
        if code == "---":
            md.extend(["---", ""])
        elif code == "n":
            md.extend([text, ""])
        else:
            md.extend([f"“{text}”", ""])
    while md and md[-1] == "":
        md.pop()
    Path(md_out).parent.mkdir(parents=True, exist_ok=True)
    Path(md_out).write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")

    title_script = f"{BOOK}. {title}."
    script = [f"n|{title_script}"]
    for code, text, gap in blocks:
        if code == "---":
            script.append("---")
        elif gap:
            script.append(f"{code}|{gap}|{text}")
        else:
            script.append(f"{code}|{text}")
    Path(script_out).parent.mkdir(parents=True, exist_ok=True)
    Path(script_out).write_text("\n".join(script) + "\n", encoding="utf-8", newline="\n")
    print(f"md: {md_out} ({len(md)} lines)")
    print(f"script: {script_out} ({len(script)} lines)")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: render_en.py SRC MD_OUT SCRIPT_OUT")
    main(sys.argv[1], sys.argv[2], sys.argv[3])
