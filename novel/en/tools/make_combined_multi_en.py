# -*- coding: utf-8 -*-
"""Assemble the four multi-voice pilot chapters into one MP3 with subtitles."""
import json
import shutil
import subprocess
import wave
from pathlib import Path

import imageio_ffmpeg
from mutagen.id3 import TALB, TIT2, TPE1
from mutagen.mp3 import MP3

import make_lrc_en as ml

ROOT = Path(__file__).resolve().parent.parent
AUDIO = ROOT / "audio"
MULTI = AUDIO / "multi"
CHAPTERS = [
    ("00_prologue_multi", "00", "Prologue — Six Bankers at the Golden Tower; A Silver Tongue Sends the Creditors Home"),
    ("01_chapter_one_multi", "01", "Chapter One — The Smell of Cement; A King in the Cradle"),
    ("02_chapter_two_multi", "02", "Chapter Two — A Tour of the Poor Streets; The Line Between People"),
    ("03_chapter_three_multi", "03", "Chapter Three — Turned Away at the Club; Borders Drawn in the Ledger"),
]
GAP = 1.2
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def to_wav(src: Path, dst: Path):
    subprocess.run(
        [FFMPEG, "-y", "-i", str(src), "-ar", "24000", "-ac", "1",
         "-c:a", "pcm_s16le", str(dst)],
        check=True, capture_output=True,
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


def main():
    tmp = AUDIO / "_pilot_multi_tmp"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir()
    silence_wav(tmp / "gap.wav", GAP)

    t = 0.0
    concat_items = []
    all_segments = []
    chapters = []
    for name, no, title in CHAPTERS:
        mp3 = MULTI / f"{name}.mp3"
        wav = tmp / f"{name}.wav"
        to_wav(mp3, wav)
        dur = wav_duration(wav)
        data = json.loads((MULTI / f"timings_{no}.json").read_text(encoding="utf-8"))
        for seg in data["segments"]:
            all_segments.append({
                "text": seg["text"],
                "start": seg["start"] + t,
                "end": seg["end"] + t,
            })
        chapters.append({"title": title, "start": round(t, 3), "duration": round(dur, 3)})
        concat_items.append(wav)
        concat_items.append(tmp / "gap.wav")
        t += dur + GAP

    final_wav = tmp / "final.wav"
    concat_wavs(concat_items, final_wav)
    out = AUDIO / "The_Mirror_Hall_Pilot_MultiVoice.mp3"
    subprocess.run(
        [FFMPEG, "-y", "-i", str(final_wav), "-c:a", "libmp3lame", "-b:a", "64k", str(out)],
        check=True, capture_output=True,
    )

    a = MP3(out)
    try:
        a.add_tags()
    except Exception:
        pass
    a.tags.delall("TIT2")
    a.tags.delall("TPE1")
    a.tags.delall("TALB")
    a.tags.add(TIT2(encoding=3, text="The Mirror Hall — English Pilot (Full Cast)"))
    a.tags.add(TPE1(encoding=3, text="The Mirror Hall — English Cast"))
    a.tags.add(TALB(encoding=3, text="The Mirror Hall — English Edition (Multi-Voice)"))
    a.save()

    lines = ml.build_lines(all_segments)
    ml.write_lrc(AUDIO / "The_Mirror_Hall_Pilot_MultiVoice.lrc", "The Mirror Hall — English Pilot (Full Cast)", lines)
    ml.write_srt(AUDIO / "The_Mirror_Hall_Pilot_MultiVoice.srt", lines)
    ml.embed(out, lines)

    (MULTI / "timings_combined.json").write_text(
        json.dumps(
            {
                "title": "The Mirror Hall — English Pilot (Full Cast)",
                "voice": "multi",
                "chapters": chapters,
                "segments": all_segments,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"wrote {out} ({a.info.length/60:.1f} min), {len(lines)} subtitle lines")
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
