import hashlib
import re
import sys
from pathlib import Path

from mutagen.id3 import SYLT, USLT
from mutagen.mp3 import MP3

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_multivoice as m
from recover_timing import frames, signatures

AUD = Path(__file__).resolve().parent
ROOT = AUD.parent

NAMES = {
    "D": "唐納德", "d": "小唐納德", "f": "老唐公", "m": "唐瑪麗",
    "b": "弗雷迪", "s": "瑪麗安", "I": "伊婉娜", "E": "梅蘭妮亞",
    "V": "伊凡卡", "J": "小唐", "R": "艾瑞克", "T": "蒂芬妮",
    "B": "巴倫", "C": "柯恩", "K": "老韓", "H": "霍華",
    "M": "摩爾", "Q": "老錢", "A": "阿瑟", "U": "小陸",
    "N": "艾美", "P": "長者", "G": "男子", "X": "青年",
    "W": "女子", "Y": "女士", "r": "露絲", "Z": "老周",
    "L": "林小姐", "k": "麥克", "w": "旁人", "h": "護士",
}

# 需要從「修正前」音檔取時間的兩回。
PRE = {
    "00": ("_舊版/楔子_多聲版_舊.mp3", [(4.93, 4.99, 0.02)]),
    "01": ("第一回_多聲版_簡體版_v4.mp3", [(2.690, 2.820, 0.02)]),
}

# 標題微隙已剪、且檔案被重新編碼，需用重建音檔取時間的七回。
FALLBACK = {
    "06": [(1.71, 1.82, 0.02)],
    "09": [(1.70, 1.80, 0.02)],
    "19": [(1.90, 2.01, 0.02)],
    "28": [(4.72, 4.81, 0.02)],
    "29": [(2.00, 2.12, 0.02), (5.19, 5.28, 0.02)],
    "32": [(4.89, 4.98, 0.02)],
}

FRAME_DT = 0.024
MAX_LEN = 28


def adjust_time(t, cuts):
    for s, e, keep in cuts:
        removed = (e - s) - keep
        if t > e:
            t -= removed
    return t


def recover(mp3: Path, script: Path, sig):
    segs = m.merge_segments(m.parse_script(script))
    data = mp3.read_bytes()
    fs = frames(data)
    hs = [hashlib.md5(f[2]).hexdigest() for f in fs]
    marker = sig[0.25]["marker"]
    mid = sig[0.25]["mid"]
    found = []
    for i, h in enumerate(hs):
        if h != marker:
            continue
        k = 0
        j = i + 1
        while j < len(hs) and hs[j] == mid:
            k += 1
            j += 1
        if k in (11, 38):
            found.append((i, k))
    exp = [38 if s["gap"] == 0.9 else 11 for s in segs]
    if len(found) != len(segs) or [k for _, k in found] != exp:
        raise RuntimeError(f"timing mismatch {mp3.name}: marks={len(found)} N={len(segs)}")
    starts, ends = [], []
    prev = 0.0
    for i, (mk, run) in enumerate(found):
        starts.append(prev)
        ends.append(mk * FRAME_DT)
        prev = (mk + run + 2) * FRAME_DT
    return segs, starts, ends, len(fs) * FRAME_DT


def split_parts(text: str):
    raw_parts = []
    for block in text.split("\n"):
        block = block.strip()
        if not block:
            continue
        for p in re.split(r"(?<=[。！？!?；;])", block):
            p = p.strip()
            if not p:
                continue
            while len(p) > MAX_LEN:
                idx = max(p.rfind("，", 0, MAX_LEN), p.rfind("、", 0, MAX_LEN),
                          p.rfind("：", 0, MAX_LEN), p.rfind(",", 0, MAX_LEN))
                if idx < MAX_LEN // 3:
                    idx = MAX_LEN
                else:
                    idx += 1
                raw_parts.append(p[:idx])
                p = p[idx:]
            if p:
                raw_parts.append(p)
    # 把過短的片段併到下一段，避免字幕一閃而過
    merged = []
    buf = ""
    for p in raw_parts:
        if buf:
            p = buf + p
            buf = ""
        if len(p) < 6 and merged:
            merged[-1] += p
        elif len(p) < 6:
            buf = p
        else:
            merged.append(p)
    if buf:
        merged.append(buf)
    return merged or [text.strip()]


def ts(sec: float):
    sec = max(sec, 0)
    mm = int(sec // 60)
    ss = sec - mm * 60
    return f"[{mm:02d}:{ss:05.2f}]"


def title_body_start(src: Path):
    """回目最後一個長停頓的結束點，也就是正文第一句的開口時間。"""
    from fix_title_gaps import silences
    gaps = [g for g in silences(src, 9.0) if g[0] > 0.2 and g[2] >= 0.55]
    if not gaps:
        return None
    # 「鏡廳。」之後與回目末尾各有一個 0.6～0.7 秒的停頓；
    # 回目末尾那一個通常在 4.5～7.5 秒之間，而且是最早出現的長停頓。
    cands = [g for g in gaps if 4.5 <= g[0] < 7.5]
    if not cands:
        cands = [g for g in gaps if g[0] >= 4.0]
    pick = cands[0] if cands else gaps[-1]
    return pick[1]


def build_lines(segs, starts, ends, cuts, src=None, scale=1.0):
    out = []
    for idx, (seg, st, en) in enumerate(zip(segs, starts, ends)):
        st = adjust_time(st, cuts)
        en = adjust_time(en, cuts)
        parts = split_parts(seg["t"])
        # 第一段是「鏡廳。第X回，……」加正文；把回目單獨延到標題與正文的停頓結束，
        # 不要按字數比例切，否則回目最後幾個字會提前被正文蓋掉。
        if idx == 0 and src is not None and len(parts) > 1 and parts[0].startswith("鏡廳。"):
            bs = title_body_start(src)
            if bs is not None:
                bs = adjust_time(bs * scale, cuts)
            if bs and st < bs < en:
                out.append((st, parts[0]))
                rest = parts[1:]
                weights = [max(len(p), 1) for p in rest]
                total = sum(weights)
                t = bs
                for p, w in zip(rest, weights):
                    out.append((t, p))
                    t += (en - bs) * w / total if total else 0
                continue
        weights = [max(len(p), 1) for p in parts]
        total = sum(weights)
        t = st
        for i, (p, w) in enumerate(zip(parts, weights)):
            display = p
            if seg["s"] != "n" and i == 0:
                display = f"{NAMES.get(seg['s'], '旁人')}：{p}"
            out.append((t, display))
            t += (en - st) * w / total if total else 0
    return out


def write_lrc(path: Path, title: str, lines):
    body = [
        f"[ti:{title}]",
        "[ar:鏡廳有聲書]",
        "[al:鏡廳]",
        "[by:OpenCode]",
        "[offset:0]",
    ]
    body += [f"{ts(t)}{text}" for t, text in lines]
    path.write_text("\n".join(body) + "\n", encoding="utf-8")
    return len(lines)


def embed(mp3: Path, lines):
    a = MP3(mp3)
    try:
        a.add_tags()
    except Exception:
        pass
    a.tags.delall("SYLT")
    a.tags.delall("USLT")
    sylt = [(text, int(t * 1000)) for t, text in lines]
    a.tags.add(SYLT(encoding=3, lang="zho", format=2, type=1, desc="", text=sylt))
    a.tags.add(USLT(encoding=3, lang="zho", desc="", text="\n".join(t for _, t in lines)))
    a.save()


def title_of(script: Path):
    first = script.read_text(encoding="utf-8").splitlines()[0]
    t = first.split("|", 1)[1].strip()
    if t.startswith("鏡廳。"):
        t = t[3:]
    return t.rstrip("。").replace("，", " ").replace("　", " ")


def one(no: str, sig):
    no_i = int(no)
    chs = list((ROOT / "鏡廳").glob(f"{no}_*.md"))
    if not chs:
        raise SystemExit(f"no chapter {no}")
    name = chs[0].stem.split("_", 1)[1]
    script_t = AUD / f"script_{no}.txt"
    final = AUD / f"{name}_多聲版.mp3"

    if no in PRE:
        rel, cuts = PRE[no]
        src = AUD / rel
    elif no in FALLBACK:
        src = AUD / "_timing" / f"{name}.mp3"
        cuts = FALLBACK[no]
    else:
        src = final
        cuts = []

    segs, starts, ends, src_total = recover(src, script_t, sig)
    scale = 1.0
    if no in PRE or no in FALLBACK:
        final_dur = MP3(final).info.length
        removed = sum((e - s) - keep for s, e, keep in cuts)
        scale = (final_dur + removed) / src_total
        starts = [x * scale for x in starts]
        ends = [x * scale for x in ends]
    lines = build_lines(segs, starts, ends, cuts, src, scale=scale)
    lrc = AUD / f"{name}_多聲版.lrc"
    n = write_lrc(lrc, title_of(script_t), lines)
    embed(final, lines)
    print(f"{no} {name}: {n} lines, {len(segs)} segments, {ends[-1]/60:.1f} min")


def main():
    sig = signatures()
    if len(sys.argv) > 1 and sys.argv[1] != "all":
        for no in sys.argv[1:]:
            one(no, sig)
    else:
        for no in [f"{i:02d}" for i in range(0, 58)]:
            try:
                one(no, sig)
            except Exception as e:
                print(f"{no} ERROR: {e}")


if __name__ == "__main__":
    main()
