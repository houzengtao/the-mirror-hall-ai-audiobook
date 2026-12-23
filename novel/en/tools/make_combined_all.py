from pathlib import Path
import argparse
import json
import shutil
import subprocess
import wave

import imageio_ffmpeg
from mutagen.id3 import TALB, TIT2, TPE1
from mutagen.mp3 import MP3

import make_lrc_en as ml

ROOT = Path(__file__).resolve().parent.parent
AUDIO = ROOT / "audio"
SOURCE = ROOT / "source"
GAP = 1.2
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def units():
    out = []
    for p in sorted(SOURCE.glob("*.annotated.txt")):
        if p.name.startswith("_"):
            continue
        stem = p.name.replace(".annotated.txt", "")
        out.append((stem.split("_", 1)[0], stem))
    return out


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
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["single", "multi"], required=True)
    args = ap.parse_args()

    src_dir = AUDIO if args.mode == "single" else AUDIO / "multi"
    out_name = "The_Mirror_Hall_EN.mp3" if args.mode == "single" else "The_Mirror_Hall_EN_MultiVoice.mp3"
    title = (
        "The Mirror Hall — English Edition"
        if args.mode == "single"
        else "The Mirror Hall — English Edition (Full Cast)"
    )

    tmp = AUDIO / f"_combined_{args.mode}_tmp"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir()
    silence_wav(tmp / "gap.wav", GAP)

    t = 0.0
    concat_items = []
    all_segments = []
    chapters = []
    for num, stem in units():
        mp3 = src_dir / (f"{stem}.mp3" if args.mode == "single" else f"{stem}_multi.mp3")
        if not mp3.exists():
            raise SystemExit(f"missing chapter audio: {mp3}")
        wav = tmp / f"{stem}.wav"
        to_wav(mp3, wav)
        dur = wav_duration(wav)
        data = json.loads((src_dir / f"timings_{num}.json").read_text(encoding="utf-8"))
        for seg in data["segments"]:
            all_segments.append({
                "text": seg["text"],
                "start": round(seg["start"] + t, 3),
                "end": round(seg["end"] + t, 3),
            })
        chapters.append({
            "num": num,
            "stem": stem,
            "title": data["title"],
            "start": round(t, 3),
            "duration": round(dur, 3),
            "audio": f"audio/{mp3.relative_to(AUDIO).as_posix()}",
            "lrc": f"audio/{src_dir.relative_to(AUDIO).as_posix()}/{stem}.lrc" if args.mode == "multi" else f"audio/{stem}.lrc",
            "srt": f"audio/{src_dir.relative_to(AUDIO).as_posix()}/{stem}.srt" if args.mode == "multi" else f"audio/{stem}.srt",
        })
        concat_items.append(wav)
        concat_items.append(tmp / "gap.wav")
        t += dur + GAP

    final_wav = tmp / "final.wav"
    concat_wavs(concat_items, final_wav)
    out = AUDIO / out_name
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
    a.tags.add(TIT2(encoding=3, text=title))
    a.tags.add(TPE1(encoding=3, text="The Mirror Hall — English Cast" if args.mode == "multi" else "The Mirror Hall"))
    a.tags.add(TALB(encoding=3, text="The Mirror Hall — English Edition"))
    a.save()

    lines = ml.build_lines(all_segments)
    lrc = AUDIO / (f"The_Mirror_Hall_EN_MultiVoice.lrc" if args.mode == "multi" else "The_Mirror_Hall_EN.lrc")
    srt = AUDIO / (f"The_Mirror_Hall_EN_MultiVoice.srt" if args.mode == "multi" else "The_Mirror_Hall_EN.srt")
    ml.write_lrc(lrc, title, lines)
    ml.write_srt(srt, lines)
    ml.embed(out, lines)

    combined = {
        "title": title,
        "voice": args.mode,
        "chapters": chapters,
        "segments": all_segments,
    }
    (AUDIO / f"timings_combined_{args.mode}.json").write_text(
        json.dumps(combined, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (AUDIO / f"chapters_{args.mode}.json").write_text(
        json.dumps(chapters, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"wrote {out} ({a.info.length/60:.1f} min), {len(lines)} subtitle lines")
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
