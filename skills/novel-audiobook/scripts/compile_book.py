import argparse
from pathlib import Path

from common import book_title, chapter_files, chapter_title, load_project


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    args = ap.parse_args()
    cfg = load_project(args.project)
    root = Path(cfg["_root"])
    files = chapter_files(root)
    title = book_title(cfg)
    out = [f"# {title}", "", "> 本書為虛構作品。人物、地名、機構皆經改寫，情節多有虛構，若有雷同，實屬巧合。", "", "## 目錄", ""]
    for ch in files:
        out.append(f"- {chapter_title(ch)}")
    out.append("")
    for ch in files:
        out.append(ch.read_text(encoding="utf-8").strip())
        out.append("")
    dst = root / "小說" / "全書.md"
    dst.write_text("\n".join(out), encoding="utf-8")
    chars = sum(len(ch.read_text(encoding="utf-8").replace("\n", "")) for ch in files)
    print(f"{dst} ({len(files)} units, {chars:,} chars)")


if __name__ == "__main__":
    main()
