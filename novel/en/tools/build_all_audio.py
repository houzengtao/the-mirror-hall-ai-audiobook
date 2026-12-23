from pathlib import Path
import argparse
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
AUDIO = ROOT / "audio"
SCRIPTS = ROOT / "scripts"
SOURCE = ROOT / "source"


def units():
    out = []
    for p in sorted(SOURCE.glob("*.annotated.txt")):
        if p.name.startswith("_"):
            continue
        stem = p.name.replace(".annotated.txt", "")
        out.append((stem.split("_", 1)[0], stem))
    return out


def run(cmd, log):
    log.write("$ " + " ".join(str(x) for x in cmd) + "\n")
    log.flush()
    t0 = time.time()
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log.write(r.stdout)
    if r.stderr:
        log.write(r.stderr)
    log.write(f"[exit {r.returncode} in {time.time()-t0:.1f}s]\n")
    log.flush()
    return r.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["single", "multi", "both"], default="both")
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    AUDIO.mkdir(exist_ok=True)
    (AUDIO / "multi").mkdir(exist_ok=True)
    log_path = AUDIO / f"build_{args.mode}.log"
    failures = []
    with log_path.open("w", encoding="utf-8") as log:
        for num, stem in units():
            jobs = []
            if args.mode in ("single", "both"):
                out = AUDIO / f"{stem}.mp3"
                jobs.append((
                    "single", out,
                    [sys.executable, str(ROOT / "tools" / "make_audiobook_en.py"),
                     str(SCRIPTS / f"script_{num}.txt"), str(out), "--track", num],
                    [sys.executable, str(ROOT / "tools" / "make_lrc_en.py"),
                     str(AUDIO / f"timings_{num}.json"), str(out),
                     str(AUDIO / f"{stem}.lrc"), str(AUDIO / f"{stem}.srt")],
                ))
            if args.mode in ("multi", "both"):
                out = AUDIO / "multi" / f"{stem}_multi.mp3"
                jobs.append((
                    "multi", out,
                    [sys.executable, str(ROOT / "tools" / "make_multivoice_en.py"),
                     str(SCRIPTS / f"multi_{num}.txt"), str(out), "--track", num],
                    [sys.executable, str(ROOT / "tools" / "make_lrc_en.py"),
                     str(AUDIO / "multi" / f"timings_{num}.json"), str(out),
                     str(AUDIO / "multi" / f"{stem}.lrc"), str(AUDIO / "multi" / f"{stem}.srt")],
                ))
            for label, out, build_cmd, lrc_cmd in jobs:
                if args.resume and out.exists() and out.stat().st_size > 10000:
                    log.write(f"SKIP {label} {stem}\n")
                    log.flush()
                    continue
                log.write(f"\n=== {label} {stem} ===\n")
                log.flush()
                code = run(build_cmd, log)
                if code != 0:
                    log.write(f"RETRY {label} {stem}\n")
                    log.flush()
                    code = run(build_cmd, log)
                if code == 0:
                    code = run(lrc_cmd, log)
                if code != 0:
                    failures.append((label, stem))
                    log.write(f"FAILED {label} {stem}\n")
                    log.flush()
        log.write("\nSUMMARY failures=" + json.dumps(failures) + "\n")
        print("done; failures:", failures)
        print("log:", log_path)


if __name__ == "__main__":
    main()
