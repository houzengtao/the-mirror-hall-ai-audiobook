# -*- coding: utf-8 -*-
"""Shared helpers for the English novel + multi-voice audiobook skill."""

import json
import re
import subprocess
import wave
from pathlib import Path

import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FRAMERATE = 24000
BITRATE = "64k"

QUOTE_CHARS = "\u201c\u201d\u2018\u2019\"'`\u300c\u300d"
CJK = re.compile(r"[\u3400-\u9fff\uf900-\ufaff\u3000-\u303f\uff00-\uffef]")


def load_project(root):
    root = Path(root).resolve()
    cfg = json.loads((root / "project.json").read_text(encoding="utf-8"))
    cfg["root"] = root
    cfg["chapters_dir"] = root / cfg["dirs"]["chapters"]
    cfg["scripts_dir"] = root / cfg["dirs"]["scripts"]
    cfg["audio_dir"] = root / cfg["dirs"]["audio"]
    cfg.setdefault("gaps", {})
    return cfg


def gap(cfg, name, default):
    return float(cfg["gaps"].get(name, default))


def chapter_files(cfg):
    return sorted(cfg["chapters_dir"].glob("[0-9][0-9]_*.md"))


def chapter_slug(cfg, path):
    stem = path.stem
    if cfg["audio_layout"] == "flat":
        return cfg["audio_dir"] / f"{stem}.mp3"
    if stem.startswith("multi"):
        return cfg["audio_dir"] / "multi" / f"{stem}.mp3"
    return cfg["audio_dir"] / f"{stem}.mp3"


def script_path(cfg, mode, index):
    name = f"multi_{index}" if mode == "multi" else f"single_{index}"
    return cfg["scripts_dir"] / f"{name}.txt"


def audio_path(cfg, mode, chapter):
    stem = chapter.stem
    if mode == "multi" and cfg["audio_layout"] == "subdir":
        return cfg["audio_dir"] / "multi" / f"{stem}.mp3"
    return cfg["audio_dir"] / f"{stem}.mp3"


def timing_path(cfg, mode, chapter):
    audio = audio_path(cfg, mode, chapter)
    return audio.parent / f"timings_{mode}_{chapter.stem}.json"


def read_title(chapter):
    first = chapter.read_text(encoding="utf-8").splitlines()[0]
    return re.sub(r"^#\s+", "", first).strip()


def parse_script(path, cfg):
    title = cfg["book_title"].rstrip(".")
    gaps = cfg["gaps"]
    default = gap(cfg, "segment", 0.28) if path.name.startswith("multi") else gap(cfg, "segment_single", 0.35)
    section = gap(cfg, "section", 1.0)
    first_gap = gap(cfg, "first", 1.1)
    last_gap = gap(cfg, "last", 0.8)
    voices = cfg["voices"]

    segs = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line == "---":
            if segs:
                segs[-1]["gap"] = section
            continue
        if line.startswith("TITLE|"):
            spoken = line.split("|", 1)[1].strip().rstrip(".")
            segs.append({"s": "n", "t": f"{title}. {spoken}.", "gap": first_gap})
            continue
        if "|" not in line:
            raise SystemExit(f"{path.name}: 行尾缺少角色碼 -> {line[:80]}")
        code, rest = line.split("|", 1)
        code = code.strip()
        text = rest.strip()
        seg_gap = default
        if "|" in rest:
            maybe_gap, maybe_text = rest.split("|", 1)
            if re.fullmatch(r"\d+(?:\.\d+)?", maybe_gap.strip()):
                seg_gap = float(maybe_gap.strip())
                text = maybe_text.strip()
        if not code or not text:
            raise SystemExit(f"{path.name}: 角色碼或文字為空 -> {line[:80]}")
        if code not in voices:
            raise SystemExit(f"{path.name}: 未知角色碼 {code!r}（project.json 的 voices 裡沒有）-> {line[:80]}")
        segs.append({"s": code, "t": text, "gap": seg_gap})
    if not segs:
        raise SystemExit(f"{path.name}: 標註稿是空的")
    segs[0]["gap"] = first_gap
    segs[-1]["gap"] = last_gap
    return segs


def display_text(seg):
    text = seg["t"].strip()
    if seg["s"] == "n":
        return text
    if text.startswith("\u201c") or text.startswith('"'):
        return text
    return f"\u201c{text}\u201d"


def to_wav(src, dst):
    subprocess.run(
        [FFMPEG, "-y", "-i", str(src), "-ar", str(FRAMERATE), "-ac", "1", "-c:a", "pcm_s16le", str(dst)],
        check=True,
        capture_output=True,
    )


def wav_duration(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def silence_wav(out, seconds):
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FRAMERATE)
        w.writeframes(b"\x00\x00" * int(round(seconds * FRAMERATE)))


def concat_wavs(items, out):
    with wave.open(str(out), "wb") as dst:
        dst.setnchannels(1)
        dst.setsampwidth(2)
        dst.setframerate(FRAMERATE)
        for path in items:
            with wave.open(str(path), "rb") as src:
                if (src.getnchannels(), src.getsampwidth(), src.getframerate()) != (1, 2, FRAMERATE):
                    raise SystemExit(f"WAV 規格不一致，無法拼接: {path}")
                dst.writeframes(src.readframes(src.getnframes()))


def encode_mp3(wav_path, out, bitrate=BITRATE):
    subprocess.run(
        [FFMPEG, "-y", "-i", str(wav_path), "-c:a", "libmp3lame", "-b:a", bitrate, str(out)],
        check=True,
        capture_output=True,
    )


def decode_ok(mp3):
    return subprocess.run(
        [FFMPEG, "-v", "error", "-i", str(mp3), "-f", "null", "-"],
        capture_output=True,
    ).returncode == 0


def duration(mp3):
    out = subprocess.run(
        [FFMPEG, "-i", str(mp3), "-f", "null", "-"],
        capture_output=True,
        text=True,
    ).stderr
    m = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", out)
    if not m:
        return 0.0
    h, mnt, sec = m.groups()
    return int(h) * 3600 + int(mnt) * 60 + float(sec)


def add_id3(mp3, cfg, mode, title, track=None):
    from mutagen.id3 import TALB, TDRC, TIT2, TPE1, TRCK

    audio = MP3File(mp3)
    try:
        audio.add_tags()
    except Exception:
        pass
    multi = mode == "multi"
    album = cfg["album_multi"] if multi else cfg["album_single"]
    artist = cfg["artist_multi"] if multi else cfg["artist_single"]
    for key in ("TIT2", "TPE1", "TALB", "TRCK", "TDRC"):
        audio.tags.delall(key)
    audio.tags.add(TIT2(encoding=3, text=title))
    audio.tags.add(TPE1(encoding=3, text=artist))
    audio.tags.add(TALB(encoding=3, text=album))
    if track:
        audio.tags.add(TRCK(encoding=3, text=track))
    audio.tags.add(TDRC(encoding=3, text=str(cfg.get("year", ""))))
    audio.save()


def MP3File(path):
    from mutagen.mp3 import MP3

    return MP3(path)


def tags_of(mp3):
    audio = MP3File(mp3)
    return audio.tags or {}


def normalize(text):
    """比對標註稿與正文字符是否一致：忽略引號、空白、markdown 與大小寫。"""
    text = re.sub(r"[#*_>]", "", text)
    text = "".join(ch for ch in text if ch not in QUOTE_CHARS)
    text = re.sub(r"[\u2013\u2014]", " ", text)
    return re.sub(r"\s+", "", text).lower()


def has_cjk(text):
    return bool(CJK.search(text))
