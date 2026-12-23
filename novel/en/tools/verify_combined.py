from pathlib import Path
import argparse
import json
import re

from mutagen.id3 import SYLT, USLT
from mutagen.mp3 import MP3

ROOT = Path(__file__).resolve().parent.parent
AUDIO = ROOT / "audio"


def lrc_times(path):
    vals = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\[(\d+):(\d+(?:\.\d+)?)\]", line)
        if m:
            vals.append(int(m.group(1)) * 60 + float(m.group(2)))
    return vals


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["single", "multi"], required=True)
    args = ap.parse_args()
    stem = "The_Mirror_Hall_EN_MultiVoice" if args.mode == "multi" else "The_Mirror_Hall_EN"
    mp3 = AUDIO / f"{stem}.mp3"
    lrc = AUDIO / f"{stem}.lrc"
    srt = AUDIO / f"{stem}.srt"
    chapters = json.loads((AUDIO / f"chapters_{args.mode}.json").read_text(encoding="utf-8"))
    a = MP3(mp3)
    dur = a.info.length
    times = lrc_times(lrc)
    monotonic = all(b >= a0 for a0, b in zip(times, times[1:]))
    tags = a.tags or {}
    print("mode", args.mode)
    print("duration", f"{int(dur//3600)}:{int(dur%3600//60):02d}:{int(dur%60):02d}")
    print("lrc lines", len(times), "srt blocks", len(srt.read_text(encoding="utf-8").split("\n\n")) - 1)
    print("lrc monotonic", monotonic, "last", times[-1], "duration", round(dur, 2))
    print("tags", {k: str(tags.get(k)) for k in ("TIT2", "TPE1", "TALB")})
    print("embedded", len(tags.getall("SYLT")), len(tags.getall("USLT")))
    print("chapters", len(chapters), "first", chapters[0]["start"], "last", chapters[-1]["start"] + chapters[-1]["duration"])
    print("han", any("\u3400" <= ch <= "\u9fff" for ch in lrc.read_text(encoding="utf-8") + srt.read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()
