# -*- coding: utf-8 -*-
"""Build a multi-voice English audiobook chapter from an annotated script.

Each speaker code maps to an Edge TTS voice, rate, and pitch. The script format
is `code|text` or `code|gap|text`; `---` marks a section break. Dialogue lines
are wrapped in curly quotes for the subtitle track, while the TTS input keeps
the raw text.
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

# Speaker code -> voice configuration. Codes are deliberately short so the
# annotated scripts stay readable. Minor characters may share a voice with a
# different rate/pitch; the main cast stays distinct.
VOICES = {
    "n": {"voice": "en-US-AndrewNeural", "rate": "-4%", "pitch": "+0Hz", "label": "Narrator"},
    "D": {"voice": "en-US-GuyNeural", "rate": "-2%", "pitch": "-2Hz", "label": "Donald (adult)"},
    "d": {"voice": "en-US-BrianNeural", "rate": "+2%", "pitch": "+10Hz", "label": "Donald (young)"},
    "F": {"voice": "en-US-ChristopherNeural", "rate": "-6%", "pitch": "-8Hz", "label": "Old Man Trask"},
    "B": {"voice": "en-US-RogerNeural", "rate": "-8%", "pitch": "-6Hz", "label": "Moore / Iron Abacus"},
    "S": {"voice": "en-US-AriaNeural", "rate": "-2%", "pitch": "+2Hz", "label": "Secretary"},
    "Z": {"voice": "en-US-SteffanNeural", "rate": "-8%", "pitch": "-4Hz", "label": "Old Zhou"},
    "L": {"voice": "en-US-MichelleNeural", "rate": "-4%", "pitch": "+0Hz", "label": "Miss Lin"},
    "M": {"voice": "en-GB-SoniaNeural", "rate": "-2%", "pitch": "+0Hz", "label": "Mary Trask"},
    "C": {"voice": "en-US-EricNeural", "rate": "+4%", "pitch": "+8Hz", "label": "Freddy"},
    "A": {"voice": "en-US-JennyNeural", "rate": "+0%", "pitch": "+4Hz", "label": "Marianne"},
    "K": {"voice": "en-US-SteffanNeural", "rate": "+0%", "pitch": "+0Hz", "label": "Mike"},
    "N": {"voice": "en-US-EmmaNeural", "rate": "+2%", "pitch": "+2Hz", "label": "Nurse"},
    "O": {"voice": "en-IE-EmilyNeural", "rate": "-4%", "pitch": "+0Hz", "label": "Irish woman"},
    "P": {"voice": "en-US-SteffanNeural", "rate": "-2%", "pitch": "+0Hz", "label": "Generic male"},
    "T": {"voice": "en-US-SteffanNeural", "rate": "-2%", "pitch": "+0Hz", "label": "Gatekeeper"},
    "Y": {"voice": "en-US-EricNeural", "rate": "+6%", "pitch": "+10Hz", "label": "Henry"},
    "R": {"voice": "en-US-AvaNeural", "rate": "-4%", "pitch": "-2Hz", "label": "Ruth Walker"},
    "G": {"voice": "en-US-AnaNeural", "rate": "+2%", "pitch": "+6Hz", "label": "Grace Walker"},
    "E": {"voice": "en-US-BrianNeural", "rate": "-4%", "pitch": "-4Hz", "label": "Elijah Walker"},
    "V": {"voice": "en-US-RogerNeural", "rate": "-2%", "pitch": "+0Hz", "label": "Mr. Webb"},
    "W": {"voice": "en-US-SteffanNeural", "rate": "-6%", "pitch": "-2Hz", "label": "Other banker"},
    "Q": {"voice": "en-US-ChristopherNeural", "rate": "-8%", "pitch": "-6Hz", "label": "Old Qian"},
    "H": {"voice": "en-US-SteffanNeural", "rate": "-4%", "pitch": "+0Hz", "label": "Mr. Ho"},
    "X": {"voice": "en-US-AriaNeural", "rate": "-2%", "pitch": "+0Hz", "label": "Generic female"},
    "I": {"voice": "en-US-AvaNeural", "rate": "-2%", "pitch": "+4Hz", "label": "Ivana"},
    "J": {"voice": "en-US-GuyNeural", "rate": "+2%", "pitch": "+2Hz", "label": "Don Jr."},
    "U": {"voice": "en-US-JennyNeural", "rate": "+2%", "pitch": "+6Hz", "label": "Ivanka"},
    "k": {"voice": "en-US-BrianNeural", "rate": "-2%", "pitch": "-2Hz", "label": "Eric"},
    "m": {"voice": "en-US-AriaNeural", "rate": "-4%", "pitch": "+4Hz", "label": "Marla"},
    "t": {"voice": "en-US-MichelleNeural", "rate": "+2%", "pitch": "+4Hz", "label": "Tiffany"},
    "e": {"voice": "en-US-AriaNeural", "rate": "-8%", "pitch": "-2Hz", "label": "Melania"},
    "b": {"voice": "en-US-BrianNeural", "rate": "+2%", "pitch": "+18Hz", "label": "Barron"},
    "c": {"voice": "en-US-ChristopherNeural", "rate": "-2%", "pitch": "-2Hz", "label": "Roy Cohn"},
    "h": {"voice": "en-US-SteffanNeural", "rate": "-6%", "pitch": "-2Hz", "label": "Old Han"},
    "u": {"voice": "en-US-EricNeural", "rate": "+2%", "pitch": "+2Hz", "label": "Luke"},
    "g": {"voice": "en-US-GuyNeural", "rate": "-4%", "pitch": "+0Hz", "label": "Howard King"},
    "a": {"voice": "en-US-MichelleNeural", "rate": "-2%", "pitch": "+2Hz", "label": "Amy Chen"},
    "s": {"voice": "en-US-SteffanNeural", "rate": "-2%", "pitch": "+2Hz", "label": "Schwartz"},
    "o": {"voice": "en-US-AriaNeural", "rate": "+2%", "pitch": "+2Hz", "label": "Corran"},
    "q": {"voice": "en-US-ChristopherNeural", "rate": "-4%", "pitch": "+0Hz", "label": "Senator Roe"},
    "w": {"voice": "en-US-SteffanNeural", "rate": "-4%", "pitch": "-2Hz", "label": "Weiss"},
    "y": {"voice": "en-US-EricNeural", "rate": "-4%", "pitch": "-2Hz", "label": "Arthur"},
    "r": {"voice": "en-US-ChristopherNeural", "rate": "-6%", "pitch": "+0Hz", "label": "Harding"},
    "j": {"voice": "en-US-SteffanNeural", "rate": "-4%", "pitch": "+2Hz", "label": "Mo"},
    "z": {"voice": "en-US-GuyNeural", "rate": "-6%", "pitch": "+0Hz", "label": "White"},
    "l": {"voice": "en-US-RogerNeural", "rate": "-4%", "pitch": "+0Hz", "label": "Milken"},
    "v": {"voice": "en-US-SteffanNeural", "rate": "-2%", "pitch": "+0Hz", "label": "Bell"},
    "f": {"voice": "en-US-EricNeural", "rate": "-2%", "pitch": "+0Hz", "label": "Mai"},
}

DEFAULT_GAP = 0.28
SECTION_GAP = 1.0
FIRST_GAP = 1.1
LAST_GAP = 0.8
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
        if line.startswith("TITLE|"):
            title = line.split("|", 1)[1].strip().rstrip(".")
            segs.append({"s": "n", "t": f"The Mirror Hall. {title}.", "gap": FIRST_GAP})
            continue
        if "|" not in line:
            raise SystemExit(f"bad script line: {line[:100]}")
        first, rest = line.split("|", 1)
        code = first.strip()
        gap = DEFAULT_GAP
        text = rest.strip()
        # Optional explicit gap: code|0.06|text
        if "|" in rest:
            maybe_gap, maybe_text = rest.split("|", 1)
            if re.fullmatch(r"\d+(?:\.\d+)?", maybe_gap.strip()):
                gap = float(maybe_gap.strip())
                text = maybe_text.strip()
        if not code or not text:
            raise SystemExit(f"empty code/text: {line[:100]}")
        if code not in VOICES:
            raise SystemExit(f"unknown speaker code {code!r}: {line[:100]}")
        segs.append({"s": code, "t": text, "gap": gap})
    if not segs:
        raise SystemExit("empty script")
    segs[0]["gap"] = FIRST_GAP
    segs[-1]["gap"] = LAST_GAP
    return segs


def display_text(seg):
    """Return the subtitle text; dialogue gets curly quotes."""
    text = seg["t"].strip()
    if seg["s"] == "n":
        return text
    if text.startswith("\u201c") or text.startswith('"'):
        return text
    return f"\u201c{text}\u201d"


async def synth_one(seg, out: Path, sem: asyncio.Semaphore):
    cfg = VOICES[seg["s"]]
    async with sem:
        for attempt in range(7):
            try:
                comm = edge_tts.Communicate(
                    seg["t"], cfg["voice"], rate=cfg["rate"], pitch=cfg["pitch"]
                )
                await comm.save(str(out))
                await asyncio.sleep(0.12)
                if out.stat().st_size > 0:
                    return
            except Exception as exc:
                if attempt == 6:
                    raise RuntimeError(
                        f"TTS failed for {seg['s']} {seg['t'][:50]!r}"
                    ) from exc
                await asyncio.sleep(2.5 + 2.5 * attempt)


async def synth_all(segs, tmp: Path):
    sem = asyncio.Semaphore(int(os.environ.get("TTS_CONCURRENCY", "6")))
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
    audio.tags.add(TPE1(encoding=3, text="The Mirror Hall — English Cast"))
    audio.tags.add(TALB(encoding=3, text="The Mirror Hall — English Edition (Multi-Voice)"))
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
    ap.add_argument("--max-segments", type=int, default=None)
    args = ap.parse_args()

    src = Path(args.script)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.parent / f"_{out.stem}_seg"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)

    segs = parse_script(src)
    if args.max_segments:
        segs = segs[: args.max_segments]
        if segs:
            segs[-1]["gap"] = LAST_GAP
    print(f"multi-voice cast: {len({s['s'] for s in segs})} speakers")
    print(f"segments: {len(segs)}")

    asyncio.run(synth_all(segs, tmp))

    # Decode every TTS segment to WAV before assembling. Concatenating MP3
    # frames directly accumulates encoder padding and makes subtitle timing
    # drift by seconds over a long chapter.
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
        cfg = VOICES[seg["s"]]
        timings.append({
            "i": i,
            "code": seg["s"],
            "speaker": cfg["label"],
            "voice": cfg["voice"],
            "rate": cfg["rate"],
            "pitch": cfg["pitch"],
            "text": display_text(seg),
            "tts_text": seg["t"],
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
        json.dumps(
            {
                "title": title,
                "voice": "multi",
                "cast": VOICES,
                "segments": timings,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(f"done: {out} ({out.stat().st_size:,} bytes, {t/60:.1f} min)")
    print(f"timings: {timing_path}")
    if not args.keep_temp:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
