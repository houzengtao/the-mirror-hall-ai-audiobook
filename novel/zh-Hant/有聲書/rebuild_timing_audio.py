import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUD = Path(__file__).resolve().parent
OUT = AUD / "_timing"
OUT.mkdir(exist_ok=True)

jobs = [("06", "第六回"), ("09", "第九回"), ("19", "第十九回"), ("28", "第二十八回"),
        ("29", "第二十九回"), ("32", "第三十二回"), ("45", "第四十五回"), ("49", "第四十九回")]

env = dict(os.environ, TTS_CONCURRENCY="2", PYTHONIOENCODING="utf-8")
log = open(AUD / "timing_rebuild.log", "a", encoding="utf-8")
for no, stem in jobs:
    out = OUT / f"{stem}.mp3"
    if out.exists() and out.stat().st_size > 100_000:
        print("skip", stem, flush=True)
        continue
    print("start", stem, flush=True)
    t = time.time()
    r = subprocess.run(
        [sys.executable, "-X", "utf8", str(AUD / "make_multivoice.py"),
         str(AUD / f"script_{no}_simp.txt"), str(out)],
        cwd=str(ROOT), env=env, capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    line = f"{stem} rc={r.returncode} {time.time()-t:.0f}s"
    print(line, flush=True)
    log.write(line + "\n")
    if r.returncode != 0:
        log.write(r.stderr[-1000:] + "\n")
    log.flush()
log.write("DONE\n")
log.close()
