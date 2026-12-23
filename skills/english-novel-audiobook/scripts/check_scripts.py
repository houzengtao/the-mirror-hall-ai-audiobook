# -*- coding: utf-8 -*-
"""Validate annotated scripts: syntax, speaker codes, attribution smells, verbatim parity."""

import argparse
import difflib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402

REPORTING = re.compile(r"\b(he|she|they|it|we|I|you|he\s+had|the\s+(nurse|secretary|man|woman))\s+"
                      r"(said|asked|replied|answered|shouted|whispered|muttered|told|called)\b", re.I)
QUOTED = re.compile("\u201c[^\u201d]*\u201d")


def chapter_for(cfg, index):
    for path in c.chapter_files(cfg):
        if path.stem.split("_", 1)[0] == index:
            return path
    return None


def expected_norm(cfg, chapter):
    lines = chapter.read_text(encoding="utf-8").splitlines()
    title = lines[0].lstrip("#").strip()
    body = "\n".join(lines[1:])
    spoken = f"{cfg['book_title'].rstrip('.')}. {title}."
    return c.normalize(spoken) + c.normalize(body)


def first_diff(a, b):
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b).get_opcodes():
        if tag != "equal":
            return tag, a[max(0, i1 - 30):i2 + 30], b[max(0, j1 - 30):j2 + 30]
    return None, "", ""


def check(cfg, path, bad, warn):
    mode = "multi" if path.name.startswith("multi") else "single"
    index = re.match(r"(multi|single)_(\d+)", path.name).group(2)
    chapter = chapter_for(cfg, index)
    try:
        segs = c.parse_script(path, cfg)
    except SystemExit as exc:
        bad.append(f"{path.name}: {exc}")
        return

    lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    if not lines[0].startswith("TITLE|"):
        bad.append(f"{path.name}: 首行必須是 TITLE|<目次>")
    if not lines[0].split("|", 1)[1].strip():
        bad.append(f"{path.name}: TITLE| 後面是空的")

    if mode == "multi" and len({s["s"] for s in segs}) < 2:
        warn.append(f"{path.name}: 只有 {len({s['s'] for s in segs})} 個說話者，疑似未標註對白")

    for n, line in enumerate(lines, 1):
        if line.startswith("TITLE|"):
            continue
        code, _, rest = line.partition("|")
        if rest.strip() == "---":
            bad.append(f"{path.name}:{n}: 場景線被寫成 {code}|---，應單獨成行 ---")
        if "\u201c" in rest and code == "n":
            warn.append(f"{path.name}:{n}: 旁白行內含成對引號，對白可能沒拆出來")
        if code != "n" and REPORTING.search(rest):
            warn.append(f"{path.name}:{n}: 角色行含報告語（he said 類），敘述可能混進對白")
        if code != "n" and rest.strip().startswith("\u201c"):
            warn.append(f"{path.name}:{n}: 角色行保留了外層引號，TTS 會讀出引號")
    if c.has_cjk(path.read_text(encoding="utf-8")):
        bad.append(f"{path.name}: 標註稿含中日韓字元")

    if mode == "multi":
        # single 模式全部是旁白聲，連續同聲不是漏標
        run_code, run_len = None, 0
        for seg in segs:
            run_len = run_len + 1 if seg["s"] == run_code else 1
            run_code = seg["s"]
            if run_len == 9:
                warn.append(f"{path.name}: 同一角色連續 9 段以上，檢查是否漏標對方")

    if chapter is None:
        warn.append(f"{path.name}: 找不到對應章節 {index}_*.md，跳過逐字比對")
        return

    got = c.normalize("".join(seg["t"] for seg in segs))
    want = expected_norm(cfg, chapter)
    if got != want:
        tag, a, b = first_diff(want, got)
        bad.append(f"{path.name}: 與正文不逐字一致（首處差異 {tag}）\n     正文 ...{a}...\n     標註 ...{b}...")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--chapter", default="all", help="章號，如 03；預設 all")
    ap.add_argument("--mode", choices=["multi", "single", "both"], default="both")
    args = ap.parse_args()

    cfg = c.load_project(args.project)
    wanted = None if args.chapter == "all" else args.chapter.zfill(2)
    modes = ["multi", "single"] if args.mode == "both" else [args.mode]
    bad = []
    warn = []
    checked = 0
    for mode in modes:
        for path in sorted(cfg["scripts_dir"].glob(f"{mode}_*.txt")):
            index = re.match(rf"{mode}_(\d+)", path.name).group(1)
            if wanted and index != wanted:
                continue
            checked += 1
            check(cfg, path, bad, warn)

    if not checked:
        sys.exit(f"{cfg['scripts_dir']} 裡沒有要檢查的標註稿")
    for line in bad:
        print("BAD  " + line)
    for line in warn:
        print("WARN " + line)
    print(f"checked {checked} scripts | BAD {len(bad)} / WARN {len(warn)}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
