from pathlib import Path
import argparse
import re
import subprocess

import imageio_ffmpeg
from mutagen.id3 import SYLT, USLT
from mutagen.mp3 import MP3

ROOT = Path(__file__).resolve().parent.parent
AUDIO = ROOT / "audio"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def units():
    out = []
    for p in sorted((ROOT / "source").glob("*.annotated.txt")):
        if p.name.startswith("_"):
            continue
        stem = p.name.replace(".annotated.txt", "")
        out.append((stem.split("_", 1)[0], stem))
    return out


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
    src = AUDIO if args.mode == "single" else AUDIO / "multi"
    failures = []
    rows = []
    for num, stem in units():
        mp3 = src / (f"{stem}.mp3" if args.mode == "single" else f"{stem}_multi.mp3")
        lrc = src / f"{stem}.lrc"
        srt = src / f"{stem}.srt"
        if not mp3.exists() or not lrc.exists() or not srt.exists():
            failures.append(f"{stem}: missing file")
            continue
        a = MP3(mp3)
        dur = a.info.length
        times = lrc_times(lrc)
        monotonic = all(b >= a0 for a0, b in zip(times, times[1:]))
        ends_ok = (not times) or (max(times) <= dur + 0.5)
        han = any("\u3400" <= ch <= "\u9fff" for ch in lrc.read_text(encoding="utf-8") + srt.read_text(encoding="utf-8"))
        tags = a.tags or {}
        tag_ok = all(k in tags for k in ("TIT2", "TPE1", "TALB"))
        embedded = bool(tags.getall("SYLT")) and bool(tags.getall("USLT"))
        r = subprocess.run(
            [FFMPEG, "-v", "error", "-i", str(mp3), "-f", "null", "-"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        decode_ok = r.returncode == 0
        if not (monotonic and ends_ok and not han and tag_ok and embedded and decode_ok):
            failures.append(
                f"{stem}: mono={monotonic} ends={ends_ok} han={han} tags={tag_ok} embed={embedded} decode={decode_ok}"
            )
        rows.append((stem, dur, len(times), len(srt.read_text(encoding="utf-8").split("\n\n")), decode_ok))
    total = sum(r[1] for r in rows)
    print(f"{args.mode}: {len(rows)} files, total {total/3600:.2f} h")
    for stem, dur, n, s, ok in rows:
        print(f"{stem:38} {int(dur//60):3}:{int(dur%60):02d} lrc={n:4} srt={s:4} decode={ok}")
    print("FAILURES", failures)


if __name__ == "__main__":
    main()
