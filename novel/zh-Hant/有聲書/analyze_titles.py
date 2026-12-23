import re
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
AUD = Path(__file__).resolve().parent


def silences(path: Path, seconds=10.0):
    r = subprocess.run(
        [FFMPEG, "-hide_banner", "-t", str(seconds), "-i", str(path),
         "-af", "silencedetect=noise=-35dB:d=0.06", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    out = []
    start = None
    for line in r.stderr.splitlines():
        m = re.search(r"silence_start: ([\d.]+)", line)
        if m:
            start = float(m.group(1))
        m = re.search(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", line)
        if m and start is not None:
            end, dur = float(m.group(1)), float(m.group(2))
            out.append((start, end, dur))
            start = None
    return out


def main():
    files = sorted(AUD.glob("*_多聲版.mp3"))
    for p in files:
        gaps = [g for g in silences(p) if g[0] > 0.2]
        flag = [g for g in gaps if 0.10 <= g[2] <= 0.19]
        mark = "  <<<" if flag else ""
        desc = " ".join(f"{s:.2f}-{e:.2f}({d:.3f})" for s, e, d in gaps)
        print(f"{p.name}: {desc}{mark}")


if __name__ == "__main__":
    main()
