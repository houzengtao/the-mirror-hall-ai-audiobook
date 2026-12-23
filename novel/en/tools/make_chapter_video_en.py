# -*- coding: utf-8 -*-
"""把英文章節 MP3 + LRC 字幕 + 封面燒成豎屏 MP4（實時頻譜聲波，字幕與聲波互不重疊）。

英文版獨立一套：字幕按**詞**折行、用 Georgia 的真實字寬度量；
不套中文版的 17 字定寬與標點禁則（那兩條對拉丁文是錯的）。
版式 1080x1920（聲波與字幕合成一個置中區塊）：
  封面   1080x1620 等比縮放，垂直置中（y 150-1770），不裁切不變形
  聲波   y 760-960，1000x200，逐幀 FFT 的對數頻帶柱狀圖，鏡像對稱、快起慢落、帶峰值帽
  字幕   y 990 起（距聲波 30px），56px Georgia，頂部對齊，按字寬折行
"""

import argparse
import math
import re
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image
from mutagen.mp3 import MP3

CANVAS_W, CANVAS_H = 1080, 1920
COVER_H = 1620
PANEL_BG = "0x0d0a06"

WAVE_X, WAVE_Y, WAVE_W, WAVE_H = 40, 760, 1000, 200
HEAD_W = 4

SUB_Y = WAVE_Y + WAVE_H + 30
SUB_FONT = 56
SUB_MARGIN_X = 50
MAX_LINE_W = CANVAS_W - 2 * SUB_MARGIN_X      # 一行字幕可用的像素寬
# 罰分一律用「像素」當單位，跟行寬同一尺度，數字才有直覺：
# 400px 約半行寬，比「把片語鋸斷」的難看程度；中文那套按字元計價，單位不同。
LINE_PENALTY = 250.0          # 每多一行；用它換「斷在標點後」或「尾行不孤詞」
WIDOW_PENALTY = 600.0         # 最後一行只剩一個詞，讀起來像斷句錯誤
PUNCT_PENALTY = 300.0         # 行尾不收在標點上，等於從片語中間鋸開
END_PUNCT = ".,;:!?—)’”"

# 聲波逐幀 FFT 的參數。ATTACK/RELEASE 決定柱子的彈性：
# 起得太慢像爬行、落得太快像閃爍，0.55/0.86 剛好跟人聲的音節節奏。
SAMPLE_RATE = 24000
FFT_SIZE = 2048
FREQ_LO, FREQ_HI = 70.0, 7000.0
BAND_COUNT = 256
ATTACK, RELEASE = 0.55, 0.86
CAP_FALL = 3.4
GAIN_EXP = 0.8

CENTER_RGB = (168, 96, 26)
MID_RGB = (240, 190, 92)
TIP_RGB = (255, 246, 220)
CAP_RGB = (255, 248, 228)
HEAD_RGB = (255, 243, 214)


def chapter_index(stem):
    """00_prologue → 0。英文稿一律 `NN_` 開頭，認不出前綴就回 -1 讓呼叫端跳過。"""
    head = stem.split("_")[0]
    return int(head) if head.isdigit() else -1


def chapter_title(lrc):
    """取 LRC 的 [ti:] 當章節標題，放進文件名方便直接辨認是哪一回。"""
    for line in lrc.read_text(encoding="utf-8").splitlines()[:10]:
        match = re.match(r"\[ti:(.*?)\]", line)
        if match:
            return safe_name(match.group(1))
    return safe_name(lrc.stem.split("_")[0])


def safe_name(text):
    """Windows 文件名不能有的字元一律去掉，首尾的點和空格也會被系統吃掉。"""
    cleaned = re.sub(r'[\\/:*?"<>|]', "", text)
    return re.sub(r"\s+", " ", cleaned).strip(" .")


def parse_lrc(path):
    events = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stamps = re.findall(r"\[(\d{1,2}):(\d{2})(?:\.(\d{1,3}))?\]", line)
        if not stamps:
            continue
        text = re.sub(r"\[[^\]]*\]", "", line).strip()
        if not text:
            continue
        for mm, ss, frac in stamps:
            ms = int(mm) * 60000 + int(ss) * 1000 + int((frac or "0").ljust(3, "0")[:3])
            events.append([ms, ms + 5000, text])
    events.sort(key=lambda e: e[0])
    for i in range(len(events) - 1):
        events[i][1] = events[i + 1][0]
    if events:
        events[-1][1] = events[-1][0] + 6000
    return events


def load_font(font_dir, name, size=SUB_FONT):
    """拿一個真正的 TTF 來度量字寬。libass 用系列名挑字型，所以這裡也按系列名找，
    不靠檔名猜（georgiaz.ttf 是粗體，系列名是 Georgia Bold）。"""
    from PIL import ImageFont
    for path in sorted(Path(font_dir).glob("*.ttf")):
        try:
            font = ImageFont.truetype(str(path), size)
        except OSError:
            continue
        if font.getname()[0].lower() == name.lower():
            return font
    sys.exit(f"{font_dir} 裡沒有系列名為「{name}」的 TTF")


def wrap(text, font):
    r"""按真實字寬切成若干不超寬的字行，用 \\N 連接。

    拉丁文的 m 差不多是 l 的三倍寬，按字元數定寬會一邊溢出、一邊留大洞，
    所以行寬必須用字型度量來算；libass 自己不會替我們決定在哪裡斷行。
    """
    if font.getlength(text) <= MAX_LINE_W:
        return text
    return "\\N".join(balance_lines(text, font))


def balance_lines(text, font):
    """動態規劃找斷行點：每行不超寬、斷點盡量落在標點之後，各行寬度還要對稱。

    行數不固定：多一行若能換來「斷在標點後」通常更划算，所以用 LINE_PENALTY
    跟留白、標點罰分放在一起比價；尾行只剩一個詞再額外罰，免得掛個孤詞。
    """
    words = text.split()
    n = len(words)
    space = font.getlength(" ")
    widths = [font.getlength(word) for word in words]
    prefix = [0.0]
    for width in widths:
        prefix.append(prefix[-1] + width + space)

    def line_w(a, b):                      # 第 a 到第 b-1 個詞拼起來的寬度
        return prefix[b] - prefix[a] - space

    # 貪心裝行給出最少行數：詞不能拆，這個下界是準的
    lines_min, i = 0, 0
    while i < n:
        j = i
        while j < n and line_w(i, j + 1) <= MAX_LINE_W:
            j += 1
        i = j if j > i else i + 1          # 單詞本身比行寬就硬放，交給 check_wrap 抓
        lines_min += 1

    inf = float("inf")
    best_plan, overall = None, inf
    for count in range(lines_min, min(lines_min + 2, n) + 1):
        target = line_w(0, n) / count      # 各行往平均寬靠攏：置中字幕要的是對稱
        best = [[inf] * (n + 1) for _ in range(count + 1)]
        back = [[0] * (n + 1) for _ in range(count + 1)]
        best[0][0] = 0.0
        for seg in range(1, count + 1):
            for end in range(seg, n + 1):
                if n - end < count - seg:
                    continue
                for start in range(seg - 1, end):
                    if best[seg - 1][start] == inf:
                        continue
                    width = line_w(start, end)
                    if width > MAX_LINE_W:
                        continue
                    # 非尾行：偏離平均寬計價，再對「沒斷在標點後」加收罰分。
                    cost = best[seg - 1][start] + abs(width - target)
                    if seg == count:
                        if end - start == 1:
                            cost += WIDOW_PENALTY
                    elif not words[end - 1].endswith(END_PUNCT):
                        cost += PUNCT_PENALTY
                    if cost < best[seg][end]:
                        best[seg][end] = cost
                        back[seg][end] = start
        if best[count][n] == inf:
            continue
        overall_cost = best[count][n] + LINE_PENALTY * count
        if overall_cost < overall:
            overall = overall_cost
            cuts, end = [], n
            for seg in range(count, 0, -1):
                start = back[seg][end]
                if start:
                    cuts.append(start)
                end = start
            cuts.sort()
            best_plan = cuts
    lines, prev = [], 0
    for cut in (best_plan or []) + [n]:
        lines.append(" ".join(words[prev:cut]))
        prev = cut
    return lines


def ass_time(ms):
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, milli = divmod(rem, 1000)
    return f"{h}:{m:02d}:{s:02d}.{milli // 10:02d}"


def build_ass(events, font_name, metrics, out_path):
    head = (
        "[Script Info]\nScriptType: v4.00+\n"
        f"PlayResX: {CANVAS_W}\nPlayResY: {CANVAS_H}\n"
        "WrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
        "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Sub,{font_name},{SUB_FONT},&H009ADBFA,&H00FFFFFF,&H78000000,&H00000000,0,0,0,0,"
        f"100,100,0,0,1,2.0,1,8,{SUB_MARGIN_X},{SUB_MARGIN_X},{SUB_Y},1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    body = "".join(
        f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Sub,,0,0,0,,{wrap(text, metrics)}\n"
        for start, end, text in events
    )
    out_path.write_text(head + body, encoding="utf-8")


def get_ffmpeg():
    return imageio_ffmpeg.get_ffmpeg_exe()


def load_samples(audio, rate=SAMPLE_RATE):
    """解碼成單聲道 float32 PCM，逐幀 FFT 要用數組。"""
    raw = subprocess.run(
        [get_ffmpeg(), "-hide_banner", "-loglevel", "error", "-i", str(audio),
         "-f", "f32le", "-ac", "1", "-ar", str(rate), "-"],
        capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def band_edges(rate, size, count):
    """對數分佈的頻帶邊界（FFT bin 索引）。

    人聲能量全壓在低頻，線性分頻會讓左邊幾條頂天、右邊一大片貼地，
    對數分頻才把 70Hz-7kHz 鋪成一眼看過去都在動的柱子。
    """
    freqs = np.linspace(0.0, rate / 2.0, size // 2 + 1)
    edges = np.searchsorted(freqs, np.geomspace(FREQ_LO, FREQ_HI, count + 1))
    edges = np.clip(edges, 1, size // 2)
    for i in range(1, len(edges)):
        if edges[i] <= edges[i - 1]:
            edges[i] = edges[i - 1] + 1
    return edges[:-1], edges[1:] - edges[:-1]


def analyse(audio, fps, limit=None, batch=512):
    """逐幀 FFT → (幀數, 頻帶數) 的 0-1 強度矩陣。

    歸一化用「每條自身 95 百分位」和「全局 95 百分位」混出來的參考值：
    純按自身歸一會讓所有頻帶一樣高（頻譜傾斜被抹平），
    純按全局歸一會讓低頻頂天、高頻幾乎不動，兩邊各取一點才有層次。
    """
    samples = load_samples(audio)
    size, rate = FFT_SIZE, SAMPLE_RATE
    if limit:
        samples = samples[:int(limit * rate)]
    starts, counts = band_edges(rate, size, BAND_COUNT)
    hop = rate / fps
    frames = max(1, int(len(samples) / hop) + 2)
    padded = np.concatenate([np.zeros(size, np.float32), samples, np.zeros(size, np.float32)])
    window = np.hanning(size).astype(np.float32)
    out = np.empty((frames, len(counts)), np.float32)
    for s in range(0, frames, batch):
        e = min(s + batch, frames)
        idx = (np.arange(s, e) * hop).astype(np.int64)
        chunk = np.stack([padded[i:i + size] for i in idx]) * window
        spec = np.abs(np.fft.rfft(chunk, axis=1))
        out[s:e] = np.add.reduceat(spec, starts, axis=1)[:, :len(counts)] / counts
    local = np.percentile(out, 95, axis=0)
    overall = np.percentile(out, 95)
    ref = np.power(np.maximum(local, 1e-9), 0.65) * max(overall, 1e-9) ** 0.35
    return np.clip(out / ref, 0.0, 1.0) ** GAIN_EXP


def color_ramp():
    """中心深琥珀 → 中段金 → 尖端亮白的 256 級查色表，柱越高尖端越亮。"""
    a, b, c = (np.array(x, np.float32) for x in (CENTER_RGB, MID_RGB, TIP_RGB))
    lut = np.empty((256, 3), np.float32)
    for i in range(256):
        r = i / 255.0
        lut[i] = a + (b - a) * (r / 0.55) if r < 0.55 else b + (c - b) * ((r - 0.55) / 0.45)
    return lut


def band_tint(count):
    """低頻偏暖橘、高頻偏亮金，讓整條聲波橫向也有色相變化。"""
    f = np.linspace(0.0, 1.0, count)[:, None]
    warm = np.array([1.00, 0.84, 0.66], np.float32)
    cool = np.array([0.95, 1.00, 1.02], np.float32)
    return warm + (cool - warm) * f


def wave_frames(levels, fps, total, out_frames):
    """逐幀畫頻譜柱：鏡像對稱、快起慢落、峰值帽緩降，頂上一條進度線。

    柱高每幀都從那一瞬間的真實音頻重算，所以是真的在跳，
    不像整條包絡線那樣只靠播放頭慢慢掃過去。
    """
    h, w = WAVE_H, WAVE_W
    n = levels.shape[1]
    pitch = w / n
    bar_w = max(2, int(round(pitch * 0.75)))
    xs = (np.arange(n) * pitch + (pitch - bar_w) / 2).astype(np.int64)
    center = h // 2
    max_half = center - 6
    lut, tint = color_ramp(), band_tint(n)
    y = np.arange(h)
    level = np.zeros(n, np.float32)
    caps = np.zeros(n, np.float32)
    last = levels.shape[0] - 1

    for f in range(out_frames):
        instant = levels[min(f, last)]
        rising = instant > level
        level[rising] += (instant[rising] - level[rising]) * ATTACK
        level[~rising] *= RELEASE
        caps = np.maximum(caps - CAP_FALL, level)

        frame = np.zeros((h, w, 4), np.uint8)
        for i in range(n):
            half = max(1, int(level[i] * max_half))
            top, bot = center - half, center + half
            rel = np.abs(y[top:bot] - center)
            rgb = np.clip(lut[(rel / half * 255).astype(np.int64)] * tint[i], 0, 255).astype(np.uint8)
            frame[top:bot, xs[i]:xs[i] + bar_w, :3] = rgb[:, None]
            frame[top:bot, xs[i]:xs[i] + bar_w, 3] = 255
            cap_h = max(1, int(caps[i] * max_half))
            for row in (center - cap_h - 3, center + cap_h + 2):
                if 0 <= row < h:
                    frame[row, xs[i]:xs[i] + bar_w, :3] = CAP_RGB
                    frame[row, xs[i]:xs[i] + bar_w, 3] = 190

        x = min(w, int(w * (f / fps) / total))
        frame[0:2, :x, :3] = MID_RGB
        frame[0:2, :x, 3] = 165
        frame[0:4, max(0, x - HEAD_W):x, :3] = HEAD_RGB
        frame[0:4, max(0, x - HEAD_W):x, 3] = 235
        yield frame.tobytes()


def draw_scrim(path, y0=620, y1=1290, peak=0.45):
    """字幕與聲波背後的柔光暗帶，兩端淡出，避免硬邊。"""
    col = Image.new("RGBA", (1, CANVAS_H), (0, 0, 0, 0))
    px = col.load()
    for y in range(CANVAS_H):
        alpha = 0.0
        if y0 <= y <= y1:
            alpha = peak * math.sin((y - y0) / (y1 - y0) * math.pi) ** 0.7
        px[0, y] = (0, 0, 0, int(alpha * 255))
    col.resize((CANVAS_W, CANVAS_H)).save(path)


def render(chapter, audio, cover, lrc, out, work, font, fps, crf, preset, dry_run, duration):
    events = parse_lrc(lrc)
    if not events:
        sys.exit(f"{lrc.name} 沒有帶時間軸的行")
    total = MP3(str(audio)).info.length
    if duration:
        out = out.with_name(f"{out.stem}_smoke.mp4")
    # 先寫 .part 再改名：批次跑幾個小時，中途被殺留下的半截檔案
    # 會被 --skip-existing 誤當成完成品跳過，改名這一步把沒寫完的擋在外面。
    tmp = out.with_name(f"{out.stem}.part.mp4")

    ass = work / f"sub_{chapter:02d}.ass"
    build_ass(events, font, load_font(work / "fonts", font), ass)
    scrim_path = work / "scrim.png"
    draw_scrim(scrim_path)
    limit = duration or total

    graph = (
        f"[0:v]scale={CANVAS_W}:{COVER_H}:force_original_aspect_ratio=decrease,"
        f"pad={CANVAS_W}:{CANVAS_H}:(ow-iw)/2:(oh-ih)/2:color={PANEL_BG}[bg];"
        f"[bg][2:v]overlay=0:0[bg2];"
        f"[bg2][3:v]overlay={WAVE_X}:{WAVE_Y},"
        f"subtitles={ass.name}:fontsdir={(work / 'fonts').name}[v]"
    )
    cmd = [
        get_ffmpeg(), "-hide_banner", "-loglevel", "error", "-y",
        "-loop", "1", "-framerate", str(fps), "-i", str(cover.resolve()),
        "-i", str(audio.resolve()),
        "-loop", "1", "-framerate", str(fps), "-i", str(scrim_path.resolve()),
        "-f", "rawvideo", "-pix_fmt", "rgba", "-video_size", f"{WAVE_W}x{WAVE_H}",
        "-framerate", str(fps), "-i", "pipe:",
    ]
    cmd += [
        "-filter_complex", graph,
        "-map", "[v]", "-map", "1:a",
        "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
        # 聲波逐幀在動，stillimage 那套調參會把快速變化的細柱抹糊
        "-pix_fmt", "yuv420p", "-r", str(fps), "-g", str(fps * 2),
        "-c:a", "aac", "-b:a", "96k", "-ar", "44100", "-ac", "1",
        # -shortest 留不住多餵的緩衝幀，必須用 -t 硬切，否則視頻比音頻長 2-3 秒
        "-t", f"{limit:.3f}", "-shortest", "-movflags", "+faststart",
        str(tmp.resolve()),
    ]
    print(f"第 {chapter:02d} 章｜字幕 {len(events)} 行｜封面 {cover.name}｜全長 {total:.1f}s", flush=True)
    if dry_run:
        print(" ".join(cmd))
        return out

    out_frames = int(limit * fps) + fps
    levels = analyse(audio, fps, limit)
    proc = subprocess.Popen(cmd, cwd=str(work), stdin=subprocess.PIPE)
    try:
        for chunk in wave_frames(levels, fps, limit, out_frames):
            proc.stdin.write(chunk)
        proc.stdin.close()
    except BrokenPipeError:
        pass
    if proc.wait() != 0:
        tmp.unlink(missing_ok=True)
        sys.exit(f"ffmpeg 非零退出 {proc.returncode}（第 {chapter:02d} 章）")
    tmp.replace(out)
    return out


def main():
    ap = argparse.ArgumentParser(description="英文章節有聲書轉帶字幕與聲波的 MP4")
    ap.add_argument("--audio-dir", required=True,
                    help="放 *.lrc 與同名 *_multi.mp3 的目錄（英文版多聲版在 audio/multi）")
    ap.add_argument("--covers", required=True, help="封面目錄：NN_*.jpg，NN 是章號")
    ap.add_argument("--out", default="video")
    ap.add_argument("--work", default="_video_work")
    ap.add_argument("--chapters", help="章號清單，例如 00,01；留空＝全部")
    ap.add_argument("--audio-suffix", default="_multi",
                    help="MP3 檔名相對於 LRC 主檔名的後綴；EN 是 00_prologue_multi.mp3")
    ap.add_argument("--font", default="Georgia")
    ap.add_argument("--fps", type=int, default=25)
    ap.add_argument("--crf", type=int, default=23)
    ap.add_argument("--preset", default="fast")
    ap.add_argument("--duration", type=int, default=0, help="只渲染前 N 秒（試片用，輸出加 _smoke）")
    ap.add_argument("--skip-existing", action="store_true",
                    help="已有輸出的章直接跳過；幾小時的批次被中斷後可以接著跑")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    audio_dir, covers = Path(args.audio_dir), Path(args.covers)
    out_dir, work = Path(args.out), Path(args.work)
    out_dir.mkdir(parents=True, exist_ok=True)
    (work / "fonts").mkdir(parents=True, exist_ok=True)
    if not list((work / "fonts").glob("*.ttf")):
        sys.exit(f"{work / 'fonts'} 裡沒有字型檔（需要 {args.font}）")

    cover_by_num = {}
    for path in covers.glob("*.jpg"):
        if path.stem[:2].isdigit():
            cover_by_num.setdefault(int(path.stem[:2]), path)

    wanted = {int(x) for x in args.chapters.split(",")} if args.chapters else None
    lrc_list = sorted(audio_dir.glob("*.lrc"), key=lambda p: chapter_index(p.stem))
    plan = []
    for lrc in lrc_list:
        index = chapter_index(lrc.stem)
        if index < 0 or (wanted is not None and index not in wanted):
            continue
        audio = lrc.parent / f"{lrc.stem}{args.audio_suffix}.mp3"
        if not audio.exists():
            print(f"跳過 {index:02d}：找不到 {audio.name}", flush=True)
            continue
        if index not in cover_by_num:
            print(f"跳過 {index:02d}：covers 裡沒有對應封面", flush=True)
            continue
        title = chapter_title(lrc)
        out = out_dir / f"{index:02d}_{title}.mp4"
        if args.skip_existing and out.exists():
            print(f"跳過 {index:02d}：{out.name} 已存在", flush=True)
            continue
        plan.append((index, audio, lrc, cover_by_num[index], out))

    print(f"待渲染 {len(plan)} 章", flush=True)
    done = []
    for position, (index, audio, lrc, cover, out) in enumerate(plan, 1):
        print(f"[{position}/{len(plan)}]", end=" ", flush=True)
        done.append(render(index, audio, cover, lrc, out, work,
                            args.font, args.fps, args.crf, args.preset,
                            args.dry_run, args.duration))

    print(f"\n完成 {len(done)} 章：")
    for path in done:
        print(" ", path)


if __name__ == "__main__":
    main()
