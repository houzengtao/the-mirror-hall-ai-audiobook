import argparse
import re
from pathlib import Path

from common import chapter_files, chapter_no_name, chapter_title, load_project


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    args = ap.parse_args()
    cfg = load_project(args.project)
    root = Path(cfg["_root"])
    files = chapter_files(root)
    print(f"chapters: {len(files)}")
    warn = 0
    for ch in files:
        no, name = chapter_no_name(ch)
        title = chapter_title(ch)
        text = ch.read_text(encoding="utf-8")
        chars = len(re.sub(r"\s+", "", re.sub(r"^# .*$", "", text, flags=re.M)))
        issues = []
        if no is not None and no > 0 and no <= cfg.get("chapter_count", 10**9):
            if not re.match(r"^第[一二三四五六七八九十百〇零兩]+回", title):
                issues.append("main chapter title should start 第X回")
        if chars < 1200:
            issues.append(f"short ({chars} chars)")
        if chars > 4000:
            issues.append(f"long ({chars} chars)")
        if issues:
            warn += 1
            print(f"{no:02d} {name}: {chars} chars, {title} -> {'; '.join(issues)}")
        else:
            print(f"{no:02d} {name}: {chars} chars, {title}")
    print("WARN", warn)


if __name__ == "__main__":
    main()
