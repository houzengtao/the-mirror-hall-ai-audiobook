# -*- coding: utf-8 -*-
"""離線校驗英文字幕折行：把全書 LRC 的每一行跑一遍 wrap()，用真實字寬查超寬。

改字型、`SUB_FONT`、`MAX_LINE_W` 或 `balance_lines()` 的罰分後必跑。
要看到「超寬 0｜單詞過寬 0」才算過——這一版 libass 不會替我們決定斷行位置，
超寬的行直接溢出畫面兩側，只能靠這裡保證。
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from make_chapter_video_en import (  # noqa: E402
    MAX_LINE_W, SUB_FONT, load_font, parse_lrc, wrap,
)

SEP = chr(92) + "N"          # ASS 的換行標記，避免在源碼裡寫反斜線跳脫字串


def check(audio_dir, work, font_name):
    metrics = load_font(Path(work) / "fonts", font_name)
    total = folded = over = huge = widow = 0
    widest = 0.0
    samples = []
    for lrc in sorted(Path(audio_dir).glob("*.lrc")):
        for event in parse_lrc(lrc):
            total += 1
            lines = wrap(event[2], metrics).split(SEP)
            folded += len(lines) > 1
            widow += len(lines) > 1 and len(lines[-1].split()) == 1
            for line in lines:
                width = metrics.getlength(line)
                widest = max(widest, width)
                if width > MAX_LINE_W:
                    over += 1
            for word in event[2].split():
                if metrics.getlength(word) > MAX_LINE_W:
                    huge += 1
            if (over or huge) and len(samples) < 4:
                samples.append((lrc.name, event[2], " | ".join(lines)))
    return total, folded, over, huge, widow, widest, samples


def main():
    ap = argparse.ArgumentParser(description="英文字幕折行離線校驗")
    ap.add_argument("--audio-dir", required=True, help="放 *.lrc 的目錄")
    ap.add_argument("--work", default="_video_work", help="fonts/ 所在的工作目錄")
    ap.add_argument("--font", default="Georgia")
    args = ap.parse_args()

    total, folded, over, huge, widow, widest, samples = check(
        args.audio_dir, args.work, args.font)
    print(f"MAX_LINE_W {MAX_LINE_W}px｜字型 {args.font} {SUB_FONT}px｜總字幕行 {total}"
          f"｜需折行 {folded}｜超寬 {over}｜單詞過寬 {huge}｜尾行孤詞 {widow}"
          f"｜最寬行 {widest:.0f}px")
    for name, text, out in samples:
        print(f"樣本 {name}: {text}\n  → {out}")
    if over or huge:
        sys.exit(1)


if __name__ == "__main__":
    main()
