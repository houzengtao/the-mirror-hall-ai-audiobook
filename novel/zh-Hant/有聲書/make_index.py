import re
from pathlib import Path

from mutagen.mp3 import MP3

ROOT = Path(__file__).resolve().parent.parent
AUD = Path(__file__).resolve().parent


def main():
    order = []
    for ch in sorted((ROOT / "鏡廳").glob("*.md")):
        if not ch.stem.split("_", 1)[0].isdigit():
            continue
        no = int(ch.stem.split("_", 1)[0])
        name = ch.stem.split("_", 1)[1]
        p = AUD / f"{name}_多聲版.mp3"
        if p.exists():
            order.append((no, p))

    rows = []
    m3u = ["#EXTM3U"]
    for no, p in order:
        a = MP3(p)
        dur = a.info.length
        title = str(a.tags.get("TIT2", p.stem)) if a.tags else p.stem
        mm, ss = int(dur // 60), int(dur % 60)
        rows.append((no, title, f"{mm}:{ss:02d}", p.name))
        m3u.append(f"#EXTINF:{int(dur)},{title}")
        m3u.append(p.name)

    lines = ["# 《鏡廳》有聲書目錄", "", "| 回 | 時長 | 檔案 |", "|---|---|---|"]
    for no, title, length, name in rows:
        lines.append(f"| {no:02d} | {length} | {name} |")
    (AUD / "目錄.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (AUD / "鏡廳_有聲書.m3u").write_text("\n".join(m3u) + "\n", encoding="utf-8")
    print(f"indexed {len(rows)} files")


if __name__ == "__main__":
    main()
