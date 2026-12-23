import sys
from pathlib import Path

sys.path.insert(0, "有聲書")
import make_multivoice as m
from recover_timing import frames, signatures, recover
import hashlib

sig = signatures()
SIG_MARKER = sig[0.25]["marker"]
SIG_MID = sig[0.25]["mid"]

root = Path("鏡廳")
aud = Path("有聲書")
for ch in sorted(root.glob("*.md")):
    no = int(ch.stem.split("_", 1)[0])
    name = ch.stem.split("_", 1)[1]
    mp3 = aud / f"{name}_多聲版.mp3"
    script = aud / f"script_{no:02d}.txt"
    if not mp3.exists() or not script.exists():
        print(no, "MISSING", mp3.name, script.name)
        continue
    segs = m.merge_segments(m.parse_script(script))
    data = mp3.read_bytes()
    fs = frames(data)
    hs = [hashlib.md5(f[2]).hexdigest() for f in fs]
    marks = [i for i, h in enumerate(hs) if h == SIG_MARKER]
    runs = []
    for mk in marks:
        k = 0
        j = mk + 1
        while j < len(hs) and hs[j] == SIG_MID:
            k += 1
            j += 1
        runs.append(k)
    exp = [38 if s["gap"] == 0.9 else 11 for s in segs]
    ok = len(marks) == len(segs) and runs == exp
    print(f"{no:02d} {name}: N={len(segs)} marks={len(marks)} runs={len(runs)} ok={ok}")
    if len(marks) == len(segs) and runs != exp:
        diffs = [(i, a, b, segs[i]["gap"]) for i, (a, b) in enumerate(zip(runs, exp)) if a != b]
        print("   gap diffs", diffs[:10], "total", len(diffs))
