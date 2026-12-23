import re
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
from mutagen.mp3 import MP3
from mutagen.id3 import TIT2, TALB, TPE1, TPE2, TRCK

AUD = Path(__file__).resolve().parent
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def silences(path: Path, seconds=10.0):
    r = subprocess.run(
        [FFMPEG, "-hide_banner", "-t", str(seconds), "-i", str(path),
         "-af", "silencedetect=noise=-35dB:d=0.06", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    out, start = [], None
    for line in r.stderr.splitlines():
        m = re.search(r"silence_start: ([\d.]+)", line)
        if m:
            start = float(m.group(1))
        m = re.search(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", line)
        if m and start is not None:
            out.append((start, float(m.group(1)), float(m.group(2))))
            start = None
    return out


def fix(path: Path):
    allg = [g for g in silences(path) if g[0] > 0.2]
    # 標題與正文之間的那個長停頓（最後一個 >=0.55 秒、且在 8 秒內）
    trans = None
    for i, g in enumerate(allg):
        if g[0] < 8.0 and g[2] >= 0.55:
            trans = i
    if trans is None:
        return None
    gaps = [g for g in allg[:trans] if 0.105 <= g[2] <= 0.18]
    if not gaps:
        return None
    cuts = []
    for s, e, d in gaps:
        cs, ce = s + 0.007, e - 0.007
        if ce - cs > 0.02:
            cuts.append((cs, ce))
    if not cuts:
        return None
    cuts.sort()
    parts = []
    prev = 0.0
    for cs, ce in cuts:
        parts.append((prev, cs))
        prev = ce
    parts.append((prev, None))

    chains = []
    labels = []
    for i, (a, b) in enumerate(parts):
        end = f":end={b:.3f}" if b is not None else ""
        chains.append(f"[0:a]atrim=start={a:.3f}{end},asetpts=PTS-STARTPTS[p{i}]")
        labels.append(f"[p{i}]")
    graph = ";".join(chains) + ";" + "".join(labels) + f"concat=n={len(parts)}:v=0:a=1[out]"

    tag = {}
    old = MP3(path)
    if old.tags:
        for k in ("TIT2", "TALB", "TPE1", "TPE2", "TRCK"):
            if k in old.tags:
                tag[k] = str(old.tags[k])

    tmp = Path(tempfile.gettempdir()) / (path.stem + "_titlefix.mp3")
    r = subprocess.run(
        [FFMPEG, "-y", "-hide_banner", "-i", str(path),
         "-filter_complex", graph, "-map", "[out]",
         "-c:a", "libmp3lame", "-b:a", "64k", "-f", "mp3", str(tmp)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r.returncode != 0 or not tmp.exists() or tmp.stat().st_size < 10000:
        print(f"  FAIL {path.name}: {r.stderr[-300:]}")
        return None

    tmp.replace(path)
    a = MP3(path)
    try:
        a.add_tags()
    except Exception:
        pass
    if "TIT2" in tag:
        a.tags.add(TIT2(encoding=3, text=tag["TIT2"]))
    if "TALB" in tag:
        a.tags.add(TALB(encoding=3, text=tag["TALB"]))
    if "TPE1" in tag:
        a.tags.add(TPE1(encoding=3, text=tag["TPE1"]))
    if "TPE2" in tag:
        a.tags.add(TPE2(encoding=3, text=tag["TPE2"]))
    if "TRCK" in tag:
        a.tags.add(TRCK(encoding=3, text=tag["TRCK"]))
    a.save()
    return cuts


def main():
    for p in sorted(AUD.glob("*_多聲版.mp3")):
        cuts = fix(p)
        if cuts:
            desc = ", ".join(f"{a:.2f}-{b:.2f}" for a, b in cuts)
            print(f"{p.name}: cut {desc}")


if __name__ == "__main__":
    main()
