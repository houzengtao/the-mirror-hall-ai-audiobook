import re
import sys
from pathlib import Path

from mutagen.mp3 import MP3

AUD = Path(__file__).resolve().parent
ROOT = AUD.parent
NAMES = {
    "唐納德", "小唐納德", "老唐公", "唐瑪麗", "弗雷迪", "瑪麗安", "伊婉娜",
    "梅蘭妮亞", "伊凡卡", "小唐", "艾瑞克", "蒂芬妮", "巴倫", "柯恩",
    "老韓", "霍華", "摩爾", "老錢", "阿瑟", "小陸", "艾美", "長者",
    "男子", "青年", "女子", "女士", "露絲", "老周", "林小姐", "麥克",
    "旁人", "護士",
}


def parse_lrc(path):
    lines = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\[(\d+):(\d+\.\d+)\](.*)$", raw)
        if not m:
            continue
        t = int(m.group(1)) * 60 + float(m.group(2))
        lines.append((t, m.group(3)))
    return lines


def main():
    bad = 0
    for no in range(58):
        chs = list((ROOT / "鏡廳").glob(f"{no:02d}_*.md"))
        name = chs[0].stem.split("_", 1)[1]
        lrc = AUD / f"{name}_多聲版.lrc"
        mp3 = AUD / f"{name}_多聲版.mp3"
        script = AUD / f"script_{no:02d}.txt"
        if not lrc.exists() or not mp3.exists():
            print(f"{no:02d} MISSING {lrc.name} / {mp3.name}")
            bad += 1
            continue
        lines = parse_lrc(lrc)
        dur = MP3(mp3).info.length
        times = [t for t, _ in lines]
        mono = all(b > a for a, b in zip(times, times[1:]))
        in_range = bool(times) and times[-1] < dur + 0.05
        # 原稿字數（去掉角色代號、換行）
        text = "".join(
            line.split("|", 1)[1]
            for line in script.read_text(encoding="utf-8").splitlines()
            if "|" in line
        )
        text = re.sub(r"\s+", "", text)
        body_parts = []
        for _, s in lines:
            s2 = s
            for nm in NAMES:
                if s2.startswith(nm + "："):
                    s2 = s2[len(nm) + 1:]
                    break
            body_parts.append(s2)
        body = re.sub(r"\s+", "", "".join(body_parts))
        diff = len(body) - len(text)
        if not mono or not in_range or diff != 0:
            print(f"{no:02d} {name}: lines={len(lines)} mono={mono} range={in_range} "
                  f"body={len(body)} script={len(text)} diff={diff} dur={dur:.1f} last={times[-1]:.1f}")
            bad += 1
    print("BAD", bad)

if __name__ == "__main__":
    main()
