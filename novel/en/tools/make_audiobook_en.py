# -*- coding: utf-8 -*-
"""Build an English audiobook chapter from an annotated script.

The pilot uses one narrator for every speaker code. Segment timings are
written to a JSON file so LRC/SRT subtitles can be generated without
re-decoding the concatenated MP3.
"""
import argparse
import asyncio
import json
import os
import re
import shutil
import subprocess
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from mutagen.id3 import TALB, TIT2, TPE1, TRCK, TDRC
from mutagen.mp3 import MP3

VOICE = os.environ.get("EN_VOICE", "en-US-AndrewNeural")
RATE = os.environ.get("EN_RATE", "-4%")
PITCH = os.environ.get("EN_PITCH", "+0Hz")
DEFAULT_GAP = 0.35
SECTION_GAP = 1.0
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def parse_script(path: Path):
    segs = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line == "---":
            if segs:
                segs[-1]["gap"] = SECTION_GAP
            continue
        if "|" not in line:
            raise SystemExit(f"bad script line: {line[:100]}")
        code, text = line.split("|", 1)
        code = code.strip()
        text = text.strip()
        gap = DEFAULT_GAP
        m = re.match(r"^(\d+(?:\.\d+)?)\|(.+)$", text)
        if m:
            gap = float(m.group(1))
            text = m.group(2).strip()
        if not code or not text:
            raise SystemExit(f"empty code/text: {line[:100]}")
        segs.append({"s": code, "t": text, "gap": gap})
    if not segs:
        raise SystemExit("empty script")
    segs[0]["gap"] = 1.1
    segs[-1]["gap"] = 0.8
    return segs


async def synth_one(seg, out: Path, sem: asyncio.Semaphore):
    async with sem:
        for attempt in range(7):
            try:
                comm = edge_tts.Communicate(seg["t"], VOICE, rate=RATE, pitch=PITCH)
                await comm.save(str(out))
                await asyncio.sleep(0.12)
                if out.stat().st_size > 0:
                    return
            except Exception as exc:
                if attempt == 6:
                    raise RuntimeError(f"TTS failed: {seg['t'][:50]!r}") from exc
                await asyncio.sleep(2.5 + 2.5 * attempt)


async def synth_all(segs, tmp: Path):
    sem = asyncio.Semaphore(int(os.environ.get("TTS_CONCURRENCY", "4")))
    tasks = [synth_one(seg, tmp / f"{i:04d}.mp3", sem) for i, seg in enumerate(segs)]
    await asyncio.gather(*tasks)


def to_wav(src: Path, dst: Path):
    subprocess.run(
        [
            FFMPEG, "-y", "-i", str(src), "-ar", "24000", "-ac", "1",
            "-c:a", "pcm_s16le", str(dst),
        ],
        check=True,
        capture_output=True,
    )


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def silence_wav(out: Path, seconds: float, framerate: int = 24000):
    frames = int(round(seconds * framerate))
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(framerate)
        w.writeframes(b"\x00\x00" * frames)


def concat_wavs(items, out: Path):
    with wave.open(str(out), "wb") as dst:
        dst.setnchannels(1)
        dst.setsampwidth(2)
        dst.setframerate(24000)
        for path in items:
            with wave.open(str(path), "rb") as src:
                if (src.getnchannels(), src.getsampwidth(), src.getframerate()) != (1, 2, 24000):
                    raise SystemExit(f"unexpected WAV format: {path}")
                dst.writeframes(src.readframes(src.getnframes()))


def clean_title(first_line: str) -> str:
    t = first_line.split("|", 1)[1].strip()
    if t.startswith("The Mirror Hall. "):
        t = t[len("The Mirror Hall. "):]
    return t.rstrip(".")


def add_tags(mp3: Path, title: str, track: str | None):
    audio = MP3(mp3)
    try:
        audio.add_tags()
    except Exception:
        pass
    audio.tags.delall("TIT2")
    audio.tags.delall("TPE1")
    audio.tags.delall("TALB")
    audio.tags.delall("TRCK")
    audio.tags.delall("TDRC")
    audio.tags.add(TIT2(encoding=3, text=title))
    audio.tags.add(TPE1(encoding=3, text="The Mirror Hall"))
    audio.tags.add(TALB(encoding=3, text="The Mirror Hall — English Edition"))
    if track:
        audio.tags.add(TRCK(encoding=3, text=track))
    audio.tags.add(TDRC(encoding=3, text="2026"))
    audio.save()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("output")
    ap.add_argument("--keep-temp", action="store_true")
    ap.add_argument("--track", default=None)
    args = ap.parse_args()

    src = Path(args.script)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.parent / f"_{out.stem}_seg"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)

    segs = parse_script(src)
    print(f"voice: {VOICE} rate={RATE} pitch={PITCH}")
    print(f"segments: {len(segs)}")

    asyncio.run(synth_all(segs, tmp))

    # Decode each TTS segment to WAV before assembly so MP3 encoder padding
    # does not accumulate and push the subtitle timing off over a chapter.
    for i in range(len(segs)):
        to_wav(tmp / f"{i:04d}.mp3", tmp / f"{i:04d}.wav")

    sil_cache = {}

    def silence_for(seconds: float):
        ms = int(round(seconds * 1000))
        if ms not in sil_cache:
            p = tmp / f"_sil{ms}.wav"
            silence_wav(p, seconds)
            sil_cache[ms] = p
        return sil_cache[ms]

    concat_items = []
    timings = []
    t = 0.0
    for i, seg in enumerate(segs):
        wav = tmp / f"{i:04d}.wav"
        dur = wav_duration(wav)
        timings.append({
            "i": i,
            "code": seg["s"],
            "text": seg["t"],
            "start": round(t, 3),
            "end": round(t + dur, 3),
            "gap": seg["gap"],
        })
        t += dur + seg["gap"]
        concat_items.append(wav)
        concat_items.append(silence_for(seg["gap"]))

    final_wav = tmp / "final.wav"
    concat_wavs(concat_items, final_wav)
    subprocess.run(
        [FFMPEG, "-y", "-i", str(final_wav), "-c:a", "libmp3lame", "-b:a", "64k", str(out)],
        check=True, capture_output=True,
    )

    first = src.read_text(encoding="utf-8").splitlines()[0]
    title = clean_title(first)
    add_tags(out, title, args.track)

    timing_path = out.with_name(f"timings_{out.stem.split('_', 1)[0]}.json")
    timing_path.write_text(
        json.dumps({"title": title, "voice": VOICE, "segments": timings},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"done: {out} ({out.stat().st_size:,} bytes, {t/60:.1f} min)")
    print(f"timings: {timing_path}")
    if not args.keep_temp:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
