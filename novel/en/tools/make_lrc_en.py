# -*- coding: utf-8 -*-
"""Generate LRC and SRT subtitles from an English audiobook timing file."""
import argparse
import json
import re
from pathlib import Path

from mutagen.id3 import SYLT, USLT
from mutagen.mp3 import MP3

MAX_LEN = 86
ABBR = {"Mr.", "Mrs.", "Ms.", "Dr.", "J.", "St.", "U.S.", "a.m.", "p.m.", "No."}


def split_sentences(text: str):
    raw = re.split(r"(?<=[.!?])\s+", text.strip())
    merged = []
    for part in raw:
        part = part.strip()
        if not part:
            continue
        if merged:
            last_word = merged[-1].split()[-1] if merged[-1].split() else ""
            if last_word in ABBR or len(merged[-1]) < 14:
                merged[-1] += " " + part
                continue
        merged.append(part)
    return merged or [text.strip()]


def split_long(text: str):
    out = []
    rest = text.strip()
    while len(rest) > MAX_LEN:
        cut = max(
            rest.rfind(", ", 0, MAX_LEN),
            rest.rfind("; ", 0, MAX_LEN),
            rest.rfind("— ", 0, MAX_LEN),
            rest.rfind(" ", 0, MAX_LEN),
        )
        if cut < MAX_LEN // 3:
            cut = MAX_LEN
        else:
            cut += 1
        out.append(rest[:cut].strip())
        rest = rest[cut:].strip()
    if rest:
        out.append(rest)
    return out


def parts_for(text: str):
    parts = []
    for sentence in split_sentences(text):
        parts.extend(split_long(sentence))
    # Avoid one- or two-word flashes.
    merged = []
    for p in parts:
        if merged and len(p) < 12:
            merged[-1] += " " + p
        else:
            merged.append(p)
    return merged or [text.strip()]


def lrc_ts(sec: float):
    sec = max(sec, 0)
    mm = int(sec // 60)
    ss = sec - mm * 60
    return f"[{mm:02d}:{ss:05.2f}]"


def srt_ts(sec: float):
    sec = max(sec, 0)
    hh = int(sec // 3600)
    mm = int((sec % 3600) // 60)
    ss = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    if ms == 1000:
        ss += 1
        ms = 0
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"


def build_lines(segments):
    lines = []
    for seg in segments:
        st, en = float(seg["start"]), float(seg["end"])
        parts = parts_for(seg["text"])
        weights = [max(len(p), 1) for p in parts]
        total = sum(weights)
        t = st
        for p, w in zip(parts, weights):
            dur = (en - st) * w / total if total else 0
            lines.append((t, t + dur, p))
            t += dur
    return lines


def write_lrc(path: Path, title: str, lines):
    body = [
        f"[ti:{title}]",
        "[ar:The Mirror Hall]",
        "[al:The Mirror Hall — English Edition]",
        "[by:OpenCode]",
        "[offset:0]",
    ]
    body += [f"{lrc_ts(st)}{text}" for st, _en, text in lines]
    path.write_text("\n".join(body) + "\n", encoding="utf-8", newline="\n")
    return len(lines)


def write_srt(path: Path, lines):
    blocks = []
    for i, (st, en, text) in enumerate(lines, 1):
        blocks.append(f"{i}\n{srt_ts(st)} --> {srt_ts(en)}\n{text}\n")
    path.write_text("\n".join(blocks), encoding="utf-8", newline="\n")
    return len(lines)


def embed(mp3: Path, lines):
    audio = MP3(mp3)
    try:
        audio.add_tags()
    except Exception:
        pass
    audio.tags.delall("SYLT")
    audio.tags.delall("USLT")
    sylt = [(text, int(st * 1000)) for st, _en, text in lines]
    audio.tags.add(SYLT(encoding=3, lang="eng", format=2, type=1, desc="", text=sylt))
    audio.tags.add(USLT(encoding=3, lang="eng", desc="", text="\n".join(t for _s, _e, t in lines)))
    audio.save()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timings")
    ap.add_argument("mp3")
    ap.add_argument("lrc")
    ap.add_argument("srt")
    args = ap.parse_args()

    data = json.loads(Path(args.timings).read_text(encoding="utf-8"))
    lines = build_lines(data["segments"])
    n = write_lrc(Path(args.lrc), data["title"], lines)
    write_srt(Path(args.srt), lines)
    embed(Path(args.mp3), lines)
    print(f"{Path(args.lrc).name}: {n} lines")
    print(f"{Path(args.srt).name}: {n} lines")


if __name__ == "__main__":
    main()
