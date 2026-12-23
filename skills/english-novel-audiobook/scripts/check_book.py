# -*- coding: utf-8 -*-
"""Check English chapters: naming, title format, word count, punctuation, markdown leakage."""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402

STRAIGHT = re.compile(r"[\"']")
MD_LEAK = re.compile(r"^\s*([*+]|#{2,}|\||`{3}|>\s|\[[^\]]+\]\()")
PLACEHOLDER = re.compile(r"\b(TODO|TBC|TKTK|placeholder|lorem ipsum|\?\?\?)\b", re.I)
REPORTING = re.compile(r"\b(said|asked|replied|shouted|whispered|muttered)\b", re.I)
YEAR_LINE = re.compile(r"^\s*(1[89]\d\d|20\d\d)\.\s")


def title_ok(first_line, index, units):
    if not first_line.startswith("# "):
        return False
    title = first_line[2:].strip()
    if index == 0:
        return bool(re.match(r"Prologue\b", title))
    if index == units - 1:
        return bool(re.match(r"Epilogue\b", title))
    return bool(re.match(r"Chapter\s+\w+(\s+\w+)*\s+[\u2014\u2013,-]", title))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--words", nargs=2, type=int, default=None)
    args = ap.parse_args()

    cfg = c.load_project(args.project)
    lo, hi = args.words or cfg["word_range"]
    files = c.chapter_files(cfg)
    bad = []
    warn = []
    if not files:
        sys.exit("chapters/ 裡沒有章節檔")

    print(f"units found {len(files)} / project.json says {cfg['units']}")
    if len(files) != cfg["units"]:
        warn.append(f"章數 {len(files)} 與 project.json 的 units {cfg['units']} 不符")

    seen_index = []
    paragraphs = Counter()
    for pos, path in enumerate(files):
        index = int(path.stem.split("_", 1)[0])
        seen_index.append(index)
        if index != pos:
            bad.append(f"{path.name}: 序號不連續（期望 {pos:02d}）")
        text = path.read_text(encoding="utf-8")
        lines = text.splitlines()
        words = len(re.findall(r"[A-Za-z0-9\u2019]+", re.sub(r"^#.*$", "", text, flags=re.M)))
        if not title_ok(lines[0], index, cfg["units"]):
            bad.append(f"{path.name}: 標題格式不對 -> {lines[0][:70]}")
        if not (lo <= words <= hi):
            bad.append(f"{path.name}: 字數 {words}，應在 {lo}-{hi}")
        if c.has_cjk(text):
            bad.append(f"{path.name}: 含中日韓字元或全形標點")
        if STRAIGHT.search(text):
            bad.append(f"{path.name}: 有直引號，改用彎引號 \u201c\u201d / \u2019")
        for n, line in enumerate(lines, 1):
            if MD_LEAK.match(line):
                bad.append(f"{path.name}:{n}: markdown 殘留 -> {line[:60]}")
            if PLACEHOLDER.search(line):
                bad.append(f"{path.name}:{n}: 佔位文字 -> {line[:60]}")
            if line.strip() == "---":
                before = lines[n - 2].strip() if n >= 2 else ""
                after = lines[n] if n < len(lines) else ""
                if before or (after and after.strip()):
                    bad.append(f"{path.name}:{n}: 場景分隔線前後必須是空行")
            if YEAR_LINE.match(line):
                warn.append(f"{path.name}:{n}: 年份開頭段落，標註時要轉義（見 annotation-guide）")
        for para in re.split(r"\n\s*\n", text):
            norm = c.normalize(para)
            if len(norm) > 80:
                paragraphs[norm] += 1
        if any(len([l for l in para.splitlines() if l.strip()]) > 1 for para in re.split(r"\n\s*\n", text)):
            warn.append(f"{path.name}: 有段落被硬換行，建議一段一行")

    dupes = {k: v for k, v in paragraphs.items() if v > 2}
    if dupes:
        warn.append(f"有 {len(dupes)} 段重複出現超過兩次（檢查是否灌水）")

    for line in bad:
        print("BAD  " + line)
    for line in warn:
        print("WARN " + line)
    print(f"BAD {len(bad)} / WARN {len(warn)}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
