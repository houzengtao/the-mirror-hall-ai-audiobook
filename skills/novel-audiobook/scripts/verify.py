import argparse
import re
import subprocess
import sys
from pathlib import Path

from mutagen.mp3 import MP3

from common import FFMPEG, chapter_files, chapter_no_name, load_project

QUOTES = "「」『』“”‘’\"'"


def norm(s: str) -> str:
    s = "".join(ch for ch in s if ch not in QUOTES)
    return re.sub(r"\s+", "", s)


def parse_lrc(path: Path):
    out = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\[(\d+):(\d+\.\d+)\](.*)$", raw)
        if m:
            out.append((int(m.group(1)) * 60 + float(m.group(2)), m.group(3)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--decode", action="store_true")
    args = ap.parse_args()
    cfg = load_project(args.project)
    root = Path(cfg["_root"])
    aud = root / "有聲書"
    bad = 0
    total = 0.0
    files = chapter_files(root)
    print(f"project: {root}")
    print(f"chapters: {len(files)} (configured {cfg.get('chapter_count')} + 楔子/尾聲)")

    configured = int(cfg.get("chapter_count") or 0)
    if configured:
        expected = set(range(0, configured + 2))
        actual = {chapter_no_name(f)[0] for f in files}
        missing = sorted(n for n in expected - actual if n is not None)
        extra = sorted(n for n in actual - expected if n is not None)
        if missing or extra:
            bad += 1
            print(f"UNIT NUMBERING: FAIL missing={missing} extra={extra}")

    for ch in files:
        no, _ = chapter_no_name(ch)
        if no is None:
            continue
        script = aud / f"script_{no:02d}.txt"
        mp3 = aud / f"{ch.stem}_多聲版.mp3"
        lrc = aud / f"{ch.stem}_多聲版.lrc"
        errors = []
        if not script.exists():
            errors.append("script missing")
        if not mp3.exists():
            errors.append("mp3 missing")
        if not lrc.exists():
            errors.append("lrc missing")

        if mp3.exists():
            try:
                a = MP3(mp3)
                total += a.info.length
                if not a.tags or "TIT2" not in a.tags:
                    errors.append("TIT2 missing")
                if args.decode:
                    r = subprocess.run([FFMPEG, "-v", "error", "-i", str(mp3), "-t", "3", "-f", "null", "-"],
                                       capture_output=True, text=True)
                    if r.returncode != 0 or r.stderr.strip():
                        errors.append("decode error")
            except Exception as e:
                errors.append(f"mp3 unreadable: {e}")

        if script.exists() and lrc.exists():
            lines = parse_lrc(lrc)
            ts = [t for t, _ in lines]
            if any(b <= a for a, b in zip(ts, ts[1:])):
                errors.append("LRC timestamps not increasing")
            if mp3.exists() and ts and ts[-1] > MP3(mp3).info.length + 0.1:
                errors.append("LRC past end")
            body = "\n".join(
                line for line in ch.read_text(encoding="utf-8").splitlines()
                if line.strip() and not line.startswith("# ") and not re.fullmatch(r"-{3,}", line.strip())
            )
            sl = script.read_text(encoding="utf-8").splitlines()
            if sl and sl[0].startswith("n|"):
                sl = sl[1:]
            text = "".join(line.split("|", 1)[1] for line in sl if "|" in line)
            if norm(body) != norm(text):
                errors.append("script text differs from chapter")

        if errors:
            bad += 1
            print(f"{no:02d} {ch.stem}: FAIL {', '.join(errors)}")
        else:
            print(f"{no:02d} {ch.stem}: OK")

    print(f"total duration: {int(total//3600)} h {int(total%3600//60)} min")
    print("BAD", bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
