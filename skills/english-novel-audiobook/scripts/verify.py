# -*- coding: utf-8 -*-
"""End-to-end audit: every unit has script, audio, subtitles, tags, and verbatim text."""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_scripts  # noqa: E402
import common as c  # noqa: E402

CUE = re.compile(r"^\[(\d+):(\d+(?:\.\d+)?)\]")


def lrc_lines(path):
    return [l for l in path.read_text(encoding="utf-8").splitlines() if CUE.match(l)]


def check_chapter(cfg, chapter, mode, bad, warn):
    index = chapter.stem.split("_", 1)[0]
    script = c.script_path(cfg, mode, index)
    mp3 = c.audio_path(cfg, mode, chapter)
    if not script.exists():
        bad.append(f"{script.name}: 標註稿不存在")
        return
    check_scripts.check(cfg, script, bad, warn)
    if not mp3.exists():
        bad.append(f"{mp3.name}: 音檔不存在，先跑 tts.py --chapter {index} --mode {mode}")
        return
    if mp3.stat().st_size < 10_000:
        bad.append(f"{mp3.name}: 音檔只有 {mp3.stat().st_size} bytes，疑似失敗")
    if not c.decode_ok(mp3):
        bad.append(f"{mp3.name}: ffmpeg 解碼失敗")

    lrc = mp3.with_suffix(".lrc")
    srt = mp3.with_suffix(".srt")
    if not lrc.exists():
        bad.append(f"{lrc.name}: 字幕不存在，先跑 subtitles.py")
        return
    if not srt.exists():
        bad.append(f"{srt.name}: SRT 不存在")

    dur = c.duration(mp3)
    cues = lrc_lines(lrc)
    if not cues:
        bad.append(f"{lrc.name}: 沒有時間軸")
        return
    times = [int(m.group(1)) * 60 + float(m.group(2)) for m in (CUE.match(l) for l in cues)]
    if any(b < a for a, b in zip(times, times[1:])):
        bad.append(f"{lrc.name}: 時間戳非單調遞增")
    if times[-1] > dur + 0.5:
        bad.append(f"{lrc.name}: 最後一cue {times[-1]:.2f}s 超出音長 {dur:.2f}s")
    if c.has_cjk(lrc.read_text(encoding="utf-8")):
        bad.append(f"{lrc.name}: 字幕含中日韓字元")

    tags = c.tags_of(mp3)
    for frame in ("TIT2", "TPE1", "TALB"):
        if frame not in tags:
            bad.append(f"{mp3.name}: 缺少 ID3 {frame}")
    keys = list(tags.keys())
    if not any(k.startswith("SYLT") for k in keys):
        bad.append(f"{mp3.name}: 未內嵌 SYLT 歌詞")
    if not any(k.startswith("USLT") for k in keys):
        bad.append(f"{mp3.name}: 未內嵌 USLT 歌詞")


def check_combined(cfg, mode, bad, warn):
    out = cfg["audio_dir"] / f"{re.sub(r'[^A-Za-z0-9]+', '_', cfg['book_title']).strip('_')}_" \
                             f"{'MultiVoice' if mode == 'multi' else 'EN'}.mp3"
    if not out.exists():
        warn.append(f"{out.name}: 未生成合併版，跑 combine.py --mode {mode}")
        return
    meta_path = cfg["audio_dir"] / f"chapters_{mode}.json"
    if not meta_path.exists():
        bad.append(f"{meta_path.name}: 合併版缺少章節索引")
        return
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    if len(meta) != len(c.chapter_files(cfg)):
        bad.append(f"chapters_{mode}.json 有 {len(meta)} 章，實際 {len(c.chapter_files(cfg))} 章")
    if not c.decode_ok(out):
        bad.append(f"{out.name}: 合併版解碼失敗")
    if not out.with_suffix(".lrc").exists():
        bad.append(f"{out.with_suffix('.lrc').name}: 合併版字幕缺失")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--mode", choices=["multi", "single", "both"], default="both")
    ap.add_argument("--no-combined", action="store_true")
    args = ap.parse_args()

    cfg = c.load_project(args.project)
    chapters = c.chapter_files(cfg)
    bad = []
    warn = []
    if len(chapters) != cfg["units"]:
        warn.append(f"章節 {len(chapters)} 與 project.json units {cfg['units']} 不符")

    modes = ["multi", "single"] if args.mode == "both" else [args.mode]
    for mode in modes:
        for chapter in chapters:
            if not c.script_path(cfg, mode, chapter.stem.split("_", 1)[0]).exists():
                warn.append(f"{mode}_{chapter.stem.split('_', 1)[0]}.txt 尚未標註")
                continue
            check_chapter(cfg, chapter, mode, bad, warn)
        if not args.no_combined:
            check_combined(cfg, mode, bad, warn)

    for line in bad:
        print("BAD  " + line)
    for line in warn:
        print("WARN " + line)
    print(f"units {len(chapters)} | modes {','.join(modes)} | BAD {len(bad)} / WARN {len(warn)}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
