# -*- coding: utf-8 -*-
"""Write LRC and SRT from the timing JSON produced by tts.py, and embed SYLT/USLT."""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402

MAX_LEN = 86
MIN_LINE = 12
ABBR = {
    "mr.", "mrs.", "ms.", "dr.", "st.", "jr.", "sr.", "prof.", "gen.", "sen.", "gov.",
    "u.s.", "u.n.", "vs.", "etc.", "e.g.", "i.e.", "no.", "approx.", "dept.", "inc.",
}
ABBR_KEYS = {a.rstrip(".") for a in ABBR}
SENT = re.compile(r"(?<=[.!?\u201d])\s+(?=[A-Z\u201c\u2018])")


def split_sentences(text):
    out = []
    for part in SENT.split(text):
        if out and out[-1].strip():
            last = out[-1].rstrip().split()[-1].lower().rstrip(".")
            if last in ABBR_KEYS:
                out[-1] = f"{out[-1]} {part}"
                continue
        out.append(part)
    return [p for p in (s.strip() for s in out) if p] or [text.strip()]


def wrap(text, max_len=MAX_LEN):
    lines = []
    for sentence in split_sentences(text):
        if len(sentence) <= max_len:
            lines.append(sentence)
            continue
        current = ""
        for word in sentence.split():
            if len(current) + len(word) + 1 <= max_len:
                current = f"{current} {word}".strip()
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
    merged = []
    for line in lines:
        if merged and len(line) < MIN_LINE and len(merged[-1]) + len(line) + 1 <= max_len:
            merged[-1] = f"{merged[-1]} {line}"
        else:
            merged.append(line)
    return merged


def cue_lines(segments):
    """Yield (start_seconds, text) per subtitle line, splitting long segments by character weight."""
    cues = []
    for seg in segments:
        span = seg["end"] - seg["start"]
        lines = wrap(seg["text"])
        total = sum(len(line) for line in lines) or 1
        offset = seg["start"]
        for line in lines:
            cues.append((offset, line))
            offset += span * len(line) / total
    return cues


def lrc_time(seconds):
    minutes = int(seconds // 60)
    rest = seconds - minutes * 60
    return f"[{minutes:02d}:{rest:05.2f}]"


def srt_time(seconds):
    ms = int(round(seconds * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, milli = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{milli:03d}"


def write_lrc(path, cues, title, artist, album):
    head = [
        f"[ti:{title}]",
        f"[ar:{artist}]",
        f"[al:{album}]",
        "[by:OpenCode]",
        "[offset:0]",
        "",
    ]
    body = [f"{lrc_time(start)}{text}" for start, text in cues]
    path.write_text("\n".join(head + body) + "\n", encoding="utf-8", newline="\n")


def write_srt(path, cues, end_last):
    blocks = []
    for i, (start, text) in enumerate(cues):
        stop = cues[i + 1][0] if i + 1 < len(cues) else end_last
        blocks.append(f"{i + 1}\n{srt_time(start)} --> {srt_time(stop)}\n{text}")
    path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8", newline="\n")


def embed(mp3, cues):
    from mutagen.id3 import SYLT, USLT

    audio = c.MP3File(mp3)
    try:
        audio.add_tags()
    except Exception:
        pass
    audio.tags.delall("SYLT")
    audio.tags.delall("USLT")
    audio.tags.add(
        SYLT(
            encoding=3,
            lang="eng",
            format=2,
            type=1,
            desc="",
            text=[(text, int(round(start * 1000))) for start, text in cues],
        )
    )
    audio.tags.add(USLT(encoding=3, lang="eng", estd="", text="\n".join(t for _, t in cues)))
    audio.save()


def process(mp3, timing_json, cfg, album=None):
    data = json.loads(timing_json.read_text(encoding="utf-8"))
    cues = cue_lines(data["segments"])
    title = data["title"]
    artist = cfg["artist_multi"] if data.get("mode") == "multi" else cfg["artist_single"]
    album = album or (cfg["album_multi"] if data.get("mode") == "multi" else cfg["album_single"])
    write_lrc(mp3.with_suffix(".lrc"), cues, title, artist, album)
    end_last = data["segments"][-1]["end"]
    write_srt(mp3.with_suffix(".srt"), cues, end_last)
    embed(mp3, cues)
    return len(cues)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--chapter", default="all")
    ap.add_argument("--mode", choices=["multi", "single", "both"], default="both")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    cfg = c.load_project(args.project)
    wanted = None if args.chapter == "all" else args.chapter.zfill(2)
    modes = ["multi", "single"] if args.mode == "both" else [args.mode]
    total = 0
    for mode in modes:
        for timing in sorted(cfg["audio_dir"].rglob(f"timings_{mode}_*.json")):
            stem = timing.name[len(f"timings_{mode}_") : -len(".json")]
            mp3 = timing.parent / f"{stem}.mp3"
            index = re.match(rf"timings_{mode}_(\d\d)", timing.name).group(1)
            if wanted and index != wanted:
                continue
            if not mp3.exists():
                print(f"SKIP {timing.name}: 沒有 {mp3.name}")
                continue
            lrc = mp3.with_suffix(".lrc")
            if lrc.exists() and not args.force:
                print(f"exists {lrc.name}（--force 重做）")
                continue
            count = process(mp3, timing, cfg)
            print(f"{lrc.name} + {mp3.with_suffix('.srt').name} | cues {count}")
            total += count
    print(f"字幕同步完成，共 {total} 行")


if __name__ == "__main__":
    main()
