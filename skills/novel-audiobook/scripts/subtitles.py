import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path

from mutagen.id3 import SYLT, USLT
from mutagen.mp3 import MP3

from common import (
    FFMPEG,
    chapter_files,
    chapter_no_name,
    character_name,
    load_project,
    merge_segments,
    parse_script,
)

V1L3 = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0]
V2L3 = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160, 0]
SR = {3: [44100, 48000, 32000], 2: [22050, 24000, 16000], 0: [11025, 12000, 8000]}
FRAME_DT = 0.024
MAX_LEN = 28


def mp3_frames(data: bytes):
    i = 0
    if data[:3] == b"ID3":
        size = (data[6] << 21) | (data[7] << 14) | (data[8] << 7) | data[9]
        i = 10 + size
    out = []
    n = len(data)
    while i + 4 <= n:
        if data[i] != 0xFF or (data[i + 1] & 0xE0) != 0xE0:
            i += 1
            continue
        h = data[i:i + 4]
        ver = (h[1] >> 3) & 3
        layer = (h[1] >> 1) & 3
        if layer != 1 or ver == 1:
            i += 1
            continue
        br_idx = (h[2] >> 4) & 0xF
        sr_idx = (h[2] >> 2) & 3
        pad = (h[2] >> 1) & 1
        if br_idx in (0, 15) or sr_idx == 3:
            i += 1
            continue
        br = (V1L3 if ver == 3 else V2L3)[br_idx] * 1000
        sr = SR[ver][sr_idx]
        length = (144 * br // sr + pad) if ver == 3 else (72 * br // sr + pad)
        if length <= 4 or i + length > n:
            i += 1
            continue
        out.append((i, length, data[i:i + length]))
        i += length
    return out


def silence_signatures():
    tmp = Path(tempfile.gettempdir())
    out = {}
    for sec in (0.25, 0.9):
        p = tmp / f"na_sig_{sec}.mp3"
        subprocess.run(
            [FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
             "-t", str(sec), "-c:a", "libmp3lame", "-b:a", "48k", str(p)],
            check=True,
        )
        fs = mp3_frames(p.read_bytes())
        hs = [hashlib.md5(f[2]).hexdigest() for f in fs]
        out[sec] = {"marker": hs[1], "mid": hs[2]}
    return out


def recover_frame(mp3: Path, script: Path, voices: dict, sig):
    segs = merge_segments(parse_script(script, voices))
    data = mp3.read_bytes()
    fs = mp3_frames(data)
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
        raise RuntimeError(f"frame timing mismatch marks={len(found)} segments={len(segs)}")
    starts, ends = [], []
    prev = 0.0
    for mk, run in found:
        starts.append(prev)
        ends.append(mk * FRAME_DT)
        prev = (mk + run + 2) * FRAME_DT
    return segs, starts, ends


def recover_manifest(mp3: Path, script: Path, voices: dict, root: Path, stem: str):
    timing_path = root / "有聲書" / f"{stem}_timing.json"
    if not timing_path.exists():
        raise RuntimeError("no timing.json fallback")
    timing = json.loads(timing_path.read_text(encoding="utf-8"))
    segs = merge_segments(parse_script(script, voices))
    if len(timing) != len(segs):
        raise RuntimeError(f"timing.json segments {len(timing)} != script {len(segs)}")
    starts = [float(x["start"]) for x in timing]
    ends = [float(x["end"]) for x in timing]
    return segs, starts, ends


def silences(path: Path, seconds=10.0):
    r = subprocess.run(
        [FFMPEG, "-hide_banner", "-t", str(seconds), "-i", str(path),
         "-af", "silencedetect=noise=-35dB:d=0.06", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    out, start = [], None
    for line in r.stderr.splitlines():
        m = re.search(r"silence_start: ([\d.]+)", line)
        if m:
            start = float(m.group(1))
        m = re.search(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", line)
        if m and start is not None:
            out.append((start, float(m.group(1)), float(m.group(2))))
            start = None
    return out


def title_body_start(mp3: Path):
    gaps = [g for g in silences(mp3, 10.0) if g[0] > 0.2 and g[2] >= 0.55]
    # 回目通常在 4～8 秒之間說完；取這段時間內最早的一個長停頓。
    cands = [g for g in gaps if 3.8 <= g[0] < 8.5]
    if cands:
        return cands[0][1]
    return gaps[-1][1] if gaps else None


def split_parts(text: str):
    raw = []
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
                raw.append(p[:idx])
                p = p[idx:]
            if p:
                raw.append(p)
    merged = []
    buf = ""
    for p in raw:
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
    return f"[{mm:02d}:{sec - mm * 60:05.2f}]"


def build_lines(cfg, segs, starts, ends, mp3: Path):
    out = []
    for idx, (seg, st, en) in enumerate(zip(segs, starts, ends)):
        parts = split_parts(seg["t"])
        if idx == 0 and len(parts) > 1:
            bs = title_body_start(mp3)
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
            speaker = character_name(cfg, seg["s"])
            if speaker and i == 0:
                display = f"{speaker}：{p}"
            out.append((t, display))
            t += (en - st) * w / total if total else 0
    return out


def write_lrc(path: Path, title: str, lines):
    body = [f"[ti:{title}]", "[ar:有聲書]", "[al:同步歌詞]", "[by:OpenCode]", "[offset:0]"]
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
    a.tags.add(SYLT(
        encoding=3, lang="zho", format=2, type=1, desc="",
        text=[(text, int(t * 1000)) for t, text in lines],
    ))
    a.tags.add(USLT(encoding=3, lang="zho", desc="", text="\n".join(t for _, t in lines)))
    a.save()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--chapter", default="all")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-embed", action="store_true")
    args = ap.parse_args()
    cfg = load_project(args.project)
    root = Path(cfg["_root"])
    aud = root / "有聲書"
    files = chapter_files(root)
    if args.chapter != "all":
        want = int(args.chapter)
        files = [f for f in files if chapter_no_name(f)[0] == want]
    if not files:
        raise SystemExit("no chapter files")
    sig = silence_signatures()

    for ch in files:
        no, _ = chapter_no_name(ch)
        if no is None:
            continue
        script = aud / f"script_{no:02d}.txt"
        mp3 = aud / f"{ch.stem}_多聲版.mp3"
        if not script.exists() or not mp3.exists():
            print(f"{no:02d} SKIP missing script/mp3")
            continue
        lrc = aud / f"{ch.stem}_多聲版.lrc"
        if lrc.exists() and not args.force and lrc.stat().st_mtime > max(script.stat().st_mtime, mp3.stat().st_mtime):
            print(f"{no:02d} skip {lrc.name}")
            continue
        try:
            segs, starts, ends = recover_frame(mp3, script, cfg["voices"], sig)
            mode = "frame"
        except Exception as e:
            segs, starts, ends = recover_manifest(mp3, script, cfg["voices"], root, ch.stem)
            mode = "manifest"
            print(f"  frame timing unavailable ({e}); using timing.json")
        lines = build_lines(cfg, segs, starts, ends, mp3)
        title = str(MP3(mp3).tags.get("TIT2", ch.stem)).replace("（多聲版）", "")
        n = write_lrc(lrc, title, lines)
        if not args.no_embed:
            embed(mp3, lines)
        print(f"{no:02d} {ch.stem}: {n} lines [{mode}]")


if __name__ == "__main__":
    main()
