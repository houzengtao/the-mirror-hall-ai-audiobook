import argparse
import re
from collections import Counter
from pathlib import Path

from common import chapter_files, chapter_no_name, load_project

QUOTES = "「」『』“”‘’\"'"


def norm(s: str) -> str:
    s = "".join(ch for ch in s if ch not in QUOTES)
    return re.sub(r"\s+", "", s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    args = ap.parse_args()
    cfg = load_project(args.project)
    root = Path(cfg["_root"])
    bad = 0
    for ch in chapter_files(root):
        no, _ = chapter_no_name(ch)
        if no is None:
            continue
        script_path = root / "有聲書" / f"script_{no:02d}.txt"
        if not script_path.exists():
            print(f"{no:02d} MISSING {script_path.name}")
            bad += 1
            continue
        body = "\n".join(
            line for line in ch.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("# ") and not re.fullmatch(r"-{3,}", line.strip())
        )
        script_lines = script_path.read_text(encoding="utf-8").splitlines()
        # 第一行是「書名。回目。」，不在正文裡
        if script_lines and script_lines[0].startswith("n|"):
            script_lines = script_lines[1:]
        text = "".join(
            line.split("|", 1)[1] for line in script_lines
            if "|" in line and line.strip() != "---"
        )
        a, b = norm(body), norm(text)
        if a != b:
            import difflib
            print(f"{no:02d} {ch.stem}: TEXT MISMATCH chapter={len(a)} script={len(b)}")
            sm = difflib.SequenceMatcher(None, a, b)
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag != "equal":
                    print("   ", tag, repr(a[max(0, i1 - 20):i2 + 20]), repr(b[max(0, j1 - 20):j2 + 20]))
                    break
            bad += 1
        else:
            codes = Counter(
                line.split("|", 1)[0] for line in script_lines
                if "|" in line and line.strip() != "---"
            )
            top = " ".join(f"{k}:{v}" for k, v in codes.most_common(6))
            print(f"{no:02d} {ch.stem}: OK {len(a)} chars [{top}]")
    print("BAD", bad)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
