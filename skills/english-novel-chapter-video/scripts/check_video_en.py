# -*- coding: utf-8 -*-
"""校驗有聲書 MP4：章數齊不齊、時長對不對、能不能乾淨解碼、聲波真不真的在動。

只印一行一章與最後的 BAD 計數，方便直接讀進上下文。
"""

import argparse
import re
import subprocess
import sys
from io import BytesIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from make_chapter_video_en import (  # noqa: E402
    WAVE_H, WAVE_W, WAVE_X, WAVE_Y, SUB_Y, chapter_index, chapter_title,
    get_ffmpeg, parse_lrc,
)

DURATION_RE = re.compile(r"Duration: (\d+):(\d+):(\d+\.\d+)")
SAMPLE_STEP = 0.12          # 動差抽樣的两幀間隔（秒）


def probe_duration(video):
    """從 ffmpeg 的頭部資訊取容器時長（imageio-ffmpeg 這版不帶 ffprobe）。"""
    proc = subprocess.run([get_ffmpeg(), "-hide_banner", "-i", str(video)],
                          capture_output=True, text=True, errors="replace")
    match = DURATION_RE.search(proc.stderr)
    if not match:
        return None
    hour, minute, second = match.groups()
    return int(hour) * 3600 + int(minute) * 60 + float(second)


def decode_errors(video):
    proc = subprocess.run([get_ffmpeg(), "-v", "error", "-i", str(video), "-f", "null", "-"],
                          capture_output=True, text=True, errors="replace")
    return [line for line in proc.stderr.splitlines() if line.strip()]


def grab(video, offset):
    from PIL import Image
    proc = subprocess.run([get_ffmpeg(), "-hide_banner", "-loglevel", "error", "-y",
                           "-ss", format(offset, ".3f"), "-i", str(video), "-frames:v", "1",
                           "-f", "image2pipe", "-vcodec", "png", "-"],
                          capture_output=True, check=True)
    return Image.open(BytesIO(proc.stdout)).convert("RGB")


def motion(video, at):
    """相鄰兩幀的像素差：聲波區要明顯在變，字幕區必須幾乎為零。"""
    import numpy as np
    diff = np.abs(np.asarray(grab(video, at), np.int16) - np.asarray(grab(video, at + SAMPLE_STEP), np.int16))
    wave = diff[WAVE_Y:WAVE_Y + WAVE_H, WAVE_X:WAVE_X + WAVE_W].mean()
    subtitle = diff[SUB_Y:SUB_Y + 140, :].mean()
    return wave, subtitle


def sample_time(lrc, expect):
    """取一條字幕的中段來抽樣，不要剛好跨在切換點上。

    定點 20 秒落在某章的字幕邊界時，兩幀分屬兩條字幕，會被誤判成「字幕區在變」。
    """
    for start, end, _ in parse_lrc(lrc):
        if (end - start) / 1000 > SAMPLE_STEP + 2.0:
            return start / 1000 + 1.0
    return min(20.0, expect / 2)


def check_one(index, lrc, audio_dir, video_dir, tolerance, do_decode, do_motion, audio_suffix):
    from mutagen.mp3 import MP3
    audio = lrc.parent / f"{lrc.stem}{audio_suffix}.mp3"
    video = video_dir / (format(index, "02d") + "_" + chapter_title(lrc) + ".mp4")
    notes = []
    info = []
    if not audio.exists():
        notes.append("缺音頻")
    if not video.exists():
        notes.append("缺視頻")
    elif audio.exists():
        expect = MP3(str(audio)).info.length
        got = probe_duration(video)
        if got is None:
            notes.append("讀不到時長")
        elif abs(got - expect) > tolerance:
            notes.append("時長差 " + format(got - expect, "+.2f") + "s")
        if do_decode:
            errs = decode_errors(video)
            if errs:
                notes.append("解碼錯誤 " + str(len(errs)) + " 行")
        if do_motion:
            wave, subtitle = motion(video, sample_time(lrc, expect))
            info.append("動差 聲波" + format(wave, ".1f") + "/字幕" + format(subtitle, ".2f"))
            if wave < 1.0:
                notes.append("聲波幾乎不動")
            if subtitle > 1.0:
                notes.append("字幕區在變")
    size = video.stat().st_size / 1e6 if video.exists() else 0.0
    line = format(index, "02d") + "｜" + format(size, "6.1f") + " MB｜"
    parts = notes + info
    line += " ".join(parts) if parts else "OK"
    return line, bool(notes)


def main():
    ap = argparse.ArgumentParser(description="章節有聲書 MP4 驗收")
    ap.add_argument("--video-dir", required=True)
    ap.add_argument("--audio-dir", required=True)
    ap.add_argument("--audio-suffix", default="_multi",
                    help="MP3 相對 LRC 主檔名的後綴；EN 是 00_prologue_multi.mp3")
    ap.add_argument("--chapters", help="章號清單，例如 00,01；留空＝全部")
    ap.add_argument("--tolerance", type=float, default=0.5, help="視頻與音頻時長容差（秒）")
    ap.add_argument("--decode", action="store_true", help="全量解碼掃錯（每章多花 1-2 分鐘）")
    ap.add_argument("--motion", action="store_true", help="抽兩幀比對，確認聲波在動、字幕不動")
    args = ap.parse_args()

    video_dir, audio_dir = Path(args.video_dir), Path(args.audio_dir)
    wanted = {int(x) for x in args.chapters.split(",")} if args.chapters else None
    bad = 0
    rows = []
    for lrc in sorted(audio_dir.glob("*.lrc"), key=lambda p: chapter_index(p.stem)):
        index = chapter_index(lrc.stem)
        if index < 0 or (wanted is not None and index not in wanted):
            continue
        line, failed = check_one(index, lrc, audio_dir, video_dir,
                                 args.tolerance, args.decode, args.motion, args.audio_suffix)
        bad += failed
        rows.append(line)

    for line in rows:
        print(line)
    print("")
    print("檢查 " + str(len(rows)) + " 章｜BAD " + str(bad))
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
