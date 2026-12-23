import argparse
import asyncio
import json
import os
import re
import subprocess
from pathlib import Path

import edge_tts
from mutagen.id3 import ID3, TALB, TIT2, TPE1, TPE2, TRCK
from mutagen.mp3 import MP3

from common import (
    FFMPEG,
    chapter_files,
    chapter_no_name,
    chapter_title,
    fix_pronunciation,
    load_project,
    merge_segments,
    parse_script,
)


def measure(path: Path) -> float:
    try:
        return float(MP3(path).info.length)
    except Exception:
        return 0.0


async def synth_one(seg, out: Path, sem: asyncio.Semaphore):
    if out.exists() and out.stat().st_size > 0:
        return
    voice = seg["voice"]
    rate = seg.get("rate", "+0%")
    pitch = seg.get("pitch", "+0Hz")
    async with sem:
        for attempt in range(7):
            try:
                comm = edge_tts.Communicate(seg["t"], voice, rate=rate, pitch=pitch)
                await comm.save(str(out))
                await asyncio.sleep(0.12)
                if out.exists() and out.stat().st_size > 0:
                    if seg.get("trim"):
                        trimmed = out.with_name(out.stem + "_trim.mp3")
                        subprocess.run(
                            [FFMPEG, "-y", "-i", str(out), "-af",
                             "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-40dB,"
                             "areverse,"
                             "silenceremove=start_periods=1:start_duration=0.08:start_threshold=-40dB,"
                             "areverse",
                             "-c:a", "libmp3lame", "-b:a", "48k", str(trimmed)],
                            check=True, capture_output=True,
                        )
                        trimmed.replace(out)
                    return
            except Exception as exc:
                out.unlink(missing_ok=True)
                if attempt == 6:
                    raise RuntimeError(f"TTS failed: {seg['t'][:40]!r}") from exc
                await asyncio.sleep(3.0 + 3.0 * attempt)


def make_silence(path: Path, seconds: float):
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
         "-t", str(seconds), "-c:a", "libmp3lame", "-b:a", "48k", str(path)],
        check=True, capture_output=True,
    )


def tag_mp3(path: Path, title: str, album: str, track: int, total: int):
    tags = ID3()
    tags.add(TIT2(encoding=3, text=title))
    tags.add(TALB(encoding=3, text=album))
    tags.add(TPE1(encoding=3, text=f"{album} 有聲書"))
    tags.add(TPE2(encoding=3, text=album))
    tags.add(TRCK(encoding=3, text=f"{track}/{total}"))
    tags.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--chapter", default="all", help="chapter number, or all")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--keep-temp", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cfg = load_project(args.project)
    root = Path(cfg["_root"])
    aud = root / "有聲書"
    aud.mkdir(exist_ok=True)
    all_files = chapter_files(root)
    files = all_files
    if args.chapter != "all":
        want = int(args.chapter)
        files = [f for f in files if chapter_no_name(f)[0] == want]
    if not files:
        raise SystemExit("no chapter files")

    manifest_path = aud / "manifest.json"
    manifest = {}
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            manifest = {}

    total = len(all_files)
    for ch in files:
        no, _ = chapter_no_name(ch)
        if no is None:
            continue
        script_path = aud / f"script_{no:02d}.txt"
        if not script_path.exists():
            raise SystemExit(f"missing script: {script_path}")
        out = aud / f"{ch.stem}_多聲版.mp3"
        if out.exists() and not args.force:
            print(f"skip {out.name} (exists; use --force)")
            continue

        segs = merge_segments(parse_script(script_path, cfg["voices"]))
        for seg in segs:
            seg["orig"] = seg["t"]
            seg["t"] = fix_pronunciation(seg["t"])
            v = cfg["voices"][seg["s"]]
            seg["voice"] = v["voice"]
            seg["rate"] = v.get("rate", "+0%")
            seg["pitch"] = v.get("pitch", "+0Hz")
        print(f"{no:02d} {ch.stem}: {len(segs)} segments")
        if args.dry_run:
            continue

        tmp = aud / f"_tmp_{ch.stem}"
        tmp.mkdir(exist_ok=True)
        if args.force:
            for f in tmp.glob("*.mp3"):
                f.unlink()

        asyncio.run(synth_all(segs, tmp))

        # 量每段與每個停頓，寫一份時間表；就算日後重新編碼，字幕仍可退回這份時間表
        sil_cache = {}
        for gap in sorted({seg["gap"] for seg in segs}):
            p = tmp / f"_sil_{int(round(gap * 1000))}.mp3"
            if not p.exists():
                make_silence(p, gap)
            sil_cache[gap] = p

        cursor = 0.0
        timing = []
        for seg, i in zip(segs, range(len(segs))):
            p = tmp / f"{i:04d}.mp3"
            d = measure(p)
            timing.append({
                "start": round(cursor, 3),
                "end": round(cursor + d, 3),
                "speaker": seg["s"],
                "text": seg["orig"],
                "gap": seg["gap"],
            })
            cursor += d + measure(sil_cache[seg["gap"]])

        lines = []
        for i, seg in enumerate(segs):
            lines.append(f"file '{(tmp / f'{i:04d}.mp3').resolve().as_posix()}'")
            lines.append(f"file '{sil_cache[seg['gap']].resolve().as_posix()}'")
        listfile = tmp / "list.txt"
        listfile.write_text("\n".join(lines), encoding="utf-8")

        cmd = [FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0",
               "-i", str(listfile), "-c", "copy", str(out)]
        r = subprocess.run(cmd, capture_output=True)
        if r.returncode != 0:
            print("  concat copy failed; re-encoding 64k")
            subprocess.run(
                [FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0",
                 "-i", str(listfile), "-c:a", "libmp3lame", "-b:a", "64k", str(out)],
                check=True, capture_output=True,
            )

        title = f"{cfg.get('book_title') or cfg.get('title') or '無題'}。{chapter_title(ch)}（多聲版）"
        tag_mp3(out, title, cfg.get("book_title") or cfg.get("title") or "有聲書", no + 1, total)
        timing_path = aud / f"{ch.stem}_timing.json"
        timing_path.write_text(json.dumps(timing, ensure_ascii=False, indent=2), encoding="utf-8")
        dur = measure(out)
        manifest[ch.stem] = {"file": out.name, "title": title, "duration": round(dur, 3)}
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  done {out.name} {dur/60:.1f} min")

        if not args.keep_temp:
            for f in tmp.iterdir():
                f.unlink()
            tmp.rmdir()


async def synth_all(segs, tmp: Path):
    n = int(os.environ.get("TTS_CONCURRENCY", "2"))
    sem = asyncio.Semaphore(max(1, n))
    tasks = [synth_one(seg, tmp / f"{i:04d}.mp3", sem) for i, seg in enumerate(segs)]
    await asyncio.gather(*tasks)


if __name__ == "__main__":
    main()
