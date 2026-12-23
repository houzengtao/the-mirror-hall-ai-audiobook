import argparse
import asyncio
import os
import re
import subprocess
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from opencc import OpenCC

_CC = OpenCC("tw2sp")
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

# 旁白、老唐公、唐瑪麗、唐納德、弗雷迪、瑪麗安、麥克、旁人、護士
VOICES = {
    "n": ("zh-CN-YunjianNeural", "-4%", "+0Hz"),
    "f": ("zh-CN-YunyangNeural", "-8%", "-10Hz"),
    "m": ("zh-CN-XiaoxiaoNeural", "-2%", "+0Hz"),
    "d": ("zh-CN-XiaoyiNeural", "+2%", "+8Hz"),
    "b": ("zh-CN-YunxiNeural", "+4%", "+6Hz"),
    "s": ("zh-TW-HsiaoChenNeural", "+2%", "+6Hz"),
    "k": ("zh-CN-YunxiaNeural", "+2%", "-2Hz"),
    "w": ("zh-CN-YunxiaNeural", "+0%", "-6Hz"),
    "h": ("zh-CN-XiaoxiaoNeural", "+0%", "+8Hz"),
    # 楔子：成年唐納德、鐵算盤摩爾、老周、秘書、林小姐
    "D": ("zh-CN-YunxiNeural", "-2%", "+0Hz"),
    "M": ("zh-CN-YunyangNeural", "-12%", "-12Hz"),
    "Z": ("zh-CN-YunxiaNeural", "-10%", "-8Hz"),
    "E": ("zh-CN-XiaoxiaoNeural", "-2%", "+4Hz"),
    "L": ("zh-TW-HsiaoChenNeural", "-2%", "+0Hz"),
    # 第二回：露絲
    "r": ("zh-CN-XiaoxiaoNeural", "-6%", "-2Hz"),
    # 全書角色
    "I": ("zh-TW-HsiaoChenNeural", "+0%", "-2Hz"),   # 伊婉娜
    "J": ("zh-CN-YunxiNeural", "-8%", "-6Hz"),       # 小唐
    "V": ("zh-CN-XiaoyiNeural", "-2%", "-2Hz"),      # 伊凡卡
    "R": ("zh-CN-YunxiaNeural", "-4%", "-2Hz"),      # 艾瑞克
    "T": ("zh-CN-XiaoyiNeural", "-6%", "-4Hz"),      # 蒂芬妮
    "E": ("zh-TW-HsiaoChenNeural", "-10%", "-8Hz"),  # 梅蘭妮亞
    "B": ("zh-CN-XiaoyiNeural", "-6%", "+2Hz"),      # 巴倫
    "C": ("zh-CN-YunxiaNeural", "+4%", "+0Hz"),      # 柯恩
    "K": ("zh-CN-YunyangNeural", "-4%", "-4Hz"),     # 老韓
    "H": ("zh-TW-YunJheNeural", "-2%", "+0Hz"),      # 霍華
    "Q": ("zh-TW-YunJheNeural", "-8%", "-4Hz"),      # 老錢
    "A": ("zh-CN-YunxiaNeural", "-6%", "-4Hz"),      # 阿瑟
    "U": ("zh-CN-YunxiNeural", "+2%", "-2Hz"),       # 小陸
    "N": ("zh-CN-XiaoxiaoNeural", "-4%", "+0Hz"),    # 艾美
    "P": ("zh-CN-YunyangNeural", "-6%", "-8Hz"),     # 年長男性／官員
    "G": ("zh-CN-YunxiaNeural", "-2%", "-2Hz"),      # 一般男性
    "X": ("zh-CN-YunxiNeural", "-4%", "-2Hz"),       # 年輕男性
    "W": ("zh-CN-XiaoxiaoNeural", "+2%", "+2Hz"),    # 一般女性
    "Y": ("zh-TW-HsiaoChenNeural", "-4%", "-2Hz"),   # 年長女性
}


CHONG_WORDS = [
    "重新", "重來", "重複", "重覆", "重疊", "重建", "重組", "重整", "重演",
    "重審", "重啟", "重遊", "重聚", "重逢", "重婚", "重印", "重製", "重播",
    "重溫", "重考", "重讀", "重寫", "重做", "重說", "重提", "重估", "重算",
    "重登", "重現", "重返", "重回", "重投", "重拾", "重述", "重申", "重振",
    "重興", "重圓", "重歸", "重開", "重判", "重查", "重計", "重修", "重築",
    "重奏", "重唱", "重編", "重陽", "重慶", "重圍", "重九", "重霄", "重蹈",
    "重見", "重光", "重出", "重臨",
]

ZHANG_WORDS = [
    "長大成人", "長知識", "長見識", "長本事", "長力氣", "長個子", "長大",
    "長得", "長相", "長進", "長成", "長高", "長胖", "長肉", "長牙", "長草",
    "長霉", "長瘡", "長鏽", "增長", "成長", "生長", "滋長", "助長",
    "家長", "長輩", "長官", "長者", "長老", "長兄", "長姐", "長男", "長女",
    "長子", "長孫", "長媳", "長房", "長幼", "長上", "長親", "長公主", "長史", "行長",
    "長吏", "校長", "部長", "市長", "州長", "縣長", "院長", "會長", "社長",
    "船長", "機長", "連長", "排長", "班長", "組長", "科長", "處長", "局長",
    "廳長", "署長", "館長", "站長", "廠長", "村長", "鎮長", "鄉長", "區長",
    "省長", "總長", "次長", "秘書長", "理事長", "董事長", "委員長", "參謀長",
    "教長",
]


CHONG_WORDS = [_CC.convert(w) for w in CHONG_WORDS]
ZHANG_WORDS = [_CC.convert(w) for w in ZHANG_WORDS]


def fix_pronunciation(text: str) -> str:
    """先轉簡體，再把容易讀錯的多音字換成同音字；只影響語音，不動原稿。"""
    text = _CC.convert(text)

    # tw2sp 會把「麼」轉成「幺」，zh-CN 語音讀成 yāo；換回「麼」才會讀 me
    text = text.replace("幺", "麼").replace("么", "麼")
    # 少數台灣異體字，換成大陸標準字形，避免語音誤讀
    text = text.replace("擡", "抬")

    for word in sorted(CHONG_WORDS, key=len, reverse=True):
        text = text.replace(word, word.replace("重", "崇"))
    text = text.replace("重", "仲")

    for word in sorted(ZHANG_WORDS, key=len, reverse=True):
        text = text.replace(word, word.replace("长", "掌"))
    text = text.replace("长", "常")
    return text


def parse_script(path: Path):
    segs = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line == "---":
            if segs:
                segs[-1]["gap"] = 0.9
            continue
        parts = line.split("|", 2)
        trim = False
        if len(parts) == 3 and re.fullmatch(r"\d+(?:\.\d+)?t?", parts[1].strip()):
            code, gap_s, text = parts[0].strip(), parts[1].strip(), parts[2].strip()
            if gap_s.endswith("t"):
                trim = True
                gap_s = gap_s[:-1]
            gap = float(gap_s)
        else:
            code, text = parts[0].strip(), parts[1].strip()
            gap = 0.25
        if code not in VOICES:
            raise ValueError(f"unknown speaker {code!r}: {line}")
        segs.append({"s": code, "t": text, "gap": gap, "trim": trim})
    return segs


def merge_segments(segs):
    merged = []
    for seg in segs:
        prev = merged[-1] if merged else None
        if prev and prev["s"] == seg["s"] and prev["gap"] == 0.25 and seg["gap"] == 0.25:
            prev["t"] += "\n" + seg["t"]
        else:
            merged.append(dict(seg))
    return merged


async def synth_one(seg, out: Path, sem: asyncio.Semaphore):
    voice, rate, pitch = VOICES[seg["s"]]
    async with sem:
        for attempt in range(7):
            try:
                comm = edge_tts.Communicate(seg["t"], voice, rate=rate, pitch=pitch)
                await comm.save(str(out))
                await asyncio.sleep(0.15)
                if out.stat().st_size > 0:
                    if seg.get("trim"):
                        trimmed = out.with_name(out.stem + "_trim.mp3")
                        subprocess.run(
                            [FFMPEG, "-y", "-i", str(out), "-af",
                             "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-40dB,"
                             "areverse,"
                             "silenceremove=start_periods=1:start_duration=0.08:start_threshold=-40dB,"
                             "areverse",
                             "-c:a", "libmp3lame", "-b:a", "48k", str(trimmed)],
                            check=True, capture_output=True,
                        )
                        trimmed.replace(out)
                    return
            except Exception as exc:
                if attempt == 6:
                    raise RuntimeError(f"TTS failed: {seg['t'][:30]!r}") from exc
                await asyncio.sleep(3.0 + 3.0 * attempt)


async def synth_all(segs, tmp: Path):
    sem = asyncio.Semaphore(int(os.environ.get("TTS_CONCURRENCY", "5")))
    tasks = [synth_one(seg, tmp / f"{i:04d}.mp3", sem) for i, seg in enumerate(segs)]
    await asyncio.gather(*tasks)


def silence(ffmpeg: str, out: Path, seconds: float):
    subprocess.run(
        [ffmpeg, "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
         "-t", str(seconds), "-c:a", "libmp3lame", "-b:a", "48k", str(out)],
        check=True, capture_output=True,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("output")
    ap.add_argument("--keep-temp", action="store_true")
    args = ap.parse_args()

    src = Path(args.script)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.parent / f"_{out.stem}_seg"
    tmp.mkdir(exist_ok=True)

    segs = merge_segments(parse_script(src))
    for seg in segs:
        seg["t"] = fix_pronunciation(seg["t"])
    print(f"segments: {len(segs)}")

    asyncio.run(synth_all(segs, tmp))

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    sil_cache = {}

    def silence_for(seconds: float):
        ms = int(round(seconds * 1000))
        if ms not in sil_cache:
            path = tmp / f"_sil{ms}.mp3"
            silence(ffmpeg, path, seconds)
            sil_cache[ms] = path
        return sil_cache[ms]

    lines = []
    for i, seg in enumerate(segs):
        p = (tmp / f"{i:04d}.mp3").resolve().as_posix()
        lines.append(f"file '{p}'")
        lines.append(f"file '{silence_for(seg['gap']).resolve().as_posix()}'")
    listfile = tmp / "list.txt"
    listfile.write_text("\n".join(lines), encoding="utf-8")

    cmd = [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(listfile),
           "-c", "copy", str(out)]
    result = subprocess.run(cmd, capture_output=True)
    if result.returncode != 0:
        cmd = [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(listfile),
               "-c:a", "libmp3lame", "-b:a", "64k", str(out)]
        subprocess.run(cmd, check=True, capture_output=True)

    print(f"done: {out} ({out.stat().st_size:,} bytes)")
    if not args.keep_temp:
        for f in tmp.iterdir():
            f.unlink()
        tmp.rmdir()


if __name__ == "__main__":
    main()
