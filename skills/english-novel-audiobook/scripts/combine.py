# -*- coding: utf-8 -*-
"""Merge chapter MP3s into one full-audiobook file per mode, plus playlists and synced lyrics."""

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
import subtitles  # noqa: E402


def book_slug(cfg):
    return re.sub(r"[^A-Za-z0-9]+", "_", cfg["book_title"]).strip("_")


def combined_name(mode):
    return "MultiVoice" if mode == "multi" else "EN"


def combine(cfg, mode, force=False):
    chapters = c.chapter_files(cfg)
    mp3s = [(ch, c.audio_path(cfg, mode, ch)) for ch in chapters]
    missing = [ch.name for ch, p in mp3s if not p.exists()]
    if missing:
        raise SystemExit(f"缺少 {mode} 音檔：{missing}；先跑 tts.py")

    out = cfg["audio_dir"] / f"{book_slug(cfg)}_{combined_name(mode)}.mp3"
    if out.exists() and out.stat().st_size > 1_000_000 and not force:
        print(f"exists {out.name}（--force 重做）")
        return out
    tmp = cfg["audio_dir"] / f"_combined_{mode}"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)

    chapter_gap = c.gap(cfg, "chapter", 1.2)
    gap_wav = tmp / "_gap.wav"
    c.silence_wav(gap_wav, chapter_gap)

    items = []
    chapters_meta = []
    segments = []
    offset = 0.0
    for index, (chapter, mp3) in enumerate(mp3s):
        wav = tmp / f"{index:04d}.wav"
        c.to_wav(mp3, wav)
        dur = c.wav_duration(wav)
        timing_json = mp3.parent / f"timings_{mode}_{mp3.stem}.json"
        data = json.loads(timing_json.read_text(encoding="utf-8")) if timing_json.exists() else None
        title = data["title"] if data else c.read_title(chapter)
        chapters_meta.append(
            {"index": chapter.stem.split("_", 1)[0], "file": mp3.name, "title": title,
             "start": round(offset, 3), "end": round(offset + dur, 3)}
        )
        if data:
            for seg in data["segments"]:
                segments.append({**seg, "start": round(seg["start"] + offset, 3),
                                 "end": round(seg["end"] + offset, 3)})
        items.append(wav)
        if index < len(mp3s) - 1:
            items.append(gap_wav)
        offset += dur + chapter_gap

    final_wav = tmp / "final.wav"
    c.concat_wavs(items, final_wav)
    c.encode_mp3(final_wav, out)

    track_total = f"1/{len(mp3s)}"
    c.add_id3(out, cfg, mode, f"{cfg['book_title']} (complete)", track_total)

    combined_timing = cfg["audio_dir"] / f"timings_combined_{mode}.json"
    combined_timing.write_text(
        json.dumps(
            {"title": f"{cfg['book_title']} (complete)", "mode": mode, "chapters": chapters_meta,
             "segments": segments},
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    chapters_path = cfg["audio_dir"] / f"chapters_{mode}.json"
    chapters_path.write_text(json.dumps(chapters_meta, ensure_ascii=False, indent=2), encoding="utf-8")

    cues = subtitles.cue_lines(segments)
    artist = cfg["artist_multi"] if mode == "multi" else cfg["artist_single"]
    album = cfg["album_multi"] if mode == "multi" else cfg["album_single"]
    subtitles.write_lrc(out.with_suffix(".lrc"), cues, cfg["book_title"], artist, album)
    subtitles.write_srt(out.with_suffix(".srt"), cues, segments[-1]["end"])
    subtitles.embed(out, cues)

    playlist = cfg["audio_dir"] / f"playlist_{mode}.m3u"
    lines = ["#EXTM3U"]
    for meta in chapters_meta:
        secs = int(round(meta["end"] - meta["start"]))
        folder = "multi/" if mode == "multi" and cfg["audio_layout"] == "subdir" else ""
        lines.append(f"#EXTINF:{secs},{meta['title']}")
        lines.append(f"{folder}{meta['file']}")
    playlist.write_text("\n".join(lines) + "\n", encoding="utf-8")

    shutil.rmtree(tmp)
    print(f"{out.name} | {offset / 3600:.2f} h | {len(chapters_meta)} chapters | cues {len(cues)}")
    print(f"  {chapters_path.name}, {combined_timing.name}, {playlist.name}, {out.with_suffix('.lrc').name}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--mode", choices=["multi", "single", "both"], default="both")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    cfg = c.load_project(args.project)
    for mode in (["multi", "single"] if args.mode == "both" else [args.mode]):
        combine(cfg, mode, args.force)


if __name__ == "__main__":
    main()
