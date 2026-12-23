import subprocess
import sys
import time
from pathlib import Path

from mutagen.mp3 import MP3
from mutagen.id3 import TIT2, TALB, TPE1, TPE2, TRCK

ROOT = Path(__file__).resolve().parent.parent
AUD = ROOT / "有聲書"


def tag(mp3: Path, no: int):
    script = AUD / f"script_{no:02d}_simp.txt"
    first = script.read_text(encoding="utf-8").splitlines()[0]
    title = first.split("|", 1)[1].rstrip("。") + "（多聲版）"
    a = MP3(mp3)
    try:
        a.add_tags()
    except Exception:
        pass
    a.tags.add(TIT2(encoding=3, text=title))
    a.tags.add(TALB(encoding=3, text="鏡廳"))
    a.tags.add(TPE1(encoding=3, text="鏡廳有聲書"))
    a.tags.add(TPE2(encoding=3, text="鏡廳有聲書"))
    a.tags.add(TRCK(encoding=3, text=str(no)))
    a.save()
    return title, a.info.length


def main():
    log = open(AUD / "batch_generate.log", "a", encoding="utf-8")
    done = failed = 0
    t0 = time.time()
    for no in range(3, 58):
        srcs = list((ROOT / "鏡廳").glob(f"{no:02d}_*.md"))
        if not srcs:
            print(f"[skip] no chapter {no:02d}", flush=True)
            continue
        stem = srcs[0].stem.split("_", 1)[1]
        out = AUD / f"{stem}_多聲版.mp3"
        if out.exists() and out.stat().st_size > 500_000:
            print(f"[skip] {out.name} exists", flush=True)
            continue
        script = AUD / f"script_{no:02d}_simp.txt"
        msg = f"[{time.strftime('%H:%M:%S')}] {no:02d} {stem} start"
        print(msg, flush=True)
        log.write(msg + "\n")
        log.flush()
        ok = False
        for attempt in (1, 2):
            t = time.time()
            r = subprocess.run(
                [sys.executable, "-X", "utf8", str(AUD / "make_multivoice.py"),
                 str(script), str(out)],
                cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8",
                errors="replace",
            )
            if r.returncode == 0 and out.exists() and out.stat().st_size > 100_000:
                title, dur = tag(out, no)
                line = (f"[{time.strftime('%H:%M:%S')}] {no:02d} OK "
                        f"{dur/60:.1f}min {out.stat().st_size/1e6:.1f}MB "
                        f"{time.time()-t:.0f}s | {title}")
                print(line, flush=True)
                log.write(line + "\n")
                log.flush()
                ok = True
                done += 1
                break
            line = (f"[{time.strftime('%H:%M:%S')}] {no:02d} FAIL attempt{attempt} "
                    f"rc={r.returncode} {r.stderr[-500:]}")
            print(line, flush=True)
            log.write(line + "\n")
            log.flush()
            time.sleep(3)
        if not ok:
            failed += 1
    summary = (f"DONE {done} ok, {failed} failed, "
               f"{(time.time()-t0)/60:.1f} min total")
    print(summary, flush=True)
    log.write(summary + "\n")
    log.close()


if __name__ == "__main__":
    main()
