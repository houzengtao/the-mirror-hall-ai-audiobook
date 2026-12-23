# -*- coding: utf-8 -*-
"""離線校驗字幕折行：把全書 LRC 的每一行跑一遍 wrap()，查超寬與中文禁則。

改字型大小、`LINE_CHARS` 或 `balance_lines()` 的罰分後必跑。
要看到「超寬 0｜禁則違規 0」才算過——這一版 libass 不幫中文折行，
超寬的字直接溢出畫面兩側，只能靠這裡保證。
"""

import argparse
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from make_chapter_video import CLOSE_PUNCT, OPEN_PUNCT, LINE_CHARS, parse_lrc, wrap  # noqa: E402

SEP = chr(92) + "N"          # ASS 的換行標記，避免在源碼裡寫反斜線跳脫字串


def split(text):
    return wrap(text).split(SEP)


def check(audio_dir):
    root = Path(audio_dir)
    total = folded = over = orphan = longest = 0
    samples = []
    for lrc in sorted(root.glob("*.lrc")):
        for event in parse_lrc(lrc):
            total += 1
            lines = split(event[2])
            over_here = sum(1 for line in lines if len(line) > LINE_CHARS)
            over += over_here
            folded += len(lines) > 1
            longest = max([longest] + [len(line) for line in lines])
            orphan_here = sum(1 for line in lines[1:] if line[0] in CLOSE_PUNCT)
            orphan_here += sum(1 for line in lines[:-1] if line[-1] in OPEN_PUNCT)
            orphan += orphan_here
            if (orphan_here or over_here) and len(samples) < 4:
                samples.append((lrc.name, event[2], " | ".join(lines)))
    return total, folded, over, orphan, longest, samples


def main():
    ap = argparse.ArgumentParser(description="字幕折行離線校驗")
    ap.add_argument("--audio-dir", required=True, help="放 *.lrc 的目錄")
    args = ap.parse_args()

    total, folded, over, orphan, longest, samples = check(args.audio_dir)
    print(f"LINE_CHARS {LINE_CHARS}｜總字幕行 {total}｜需折行 {folded}"
          f"｜超寬 {over}｜禁則違規 {orphan}｜最長行 {longest}")
    for name, text, out in samples:
        print(f"樣本 {name}: {text}\n  → {out}")
    if over or orphan:
        sys.exit(1)


if __name__ == "__main__":
    main()
