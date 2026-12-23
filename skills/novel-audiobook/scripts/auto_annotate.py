import argparse
import re
from pathlib import Path

from common import (
    SPEECH_VERBS,
    chapter_files,
    chapter_no_name,
    chapter_title,
    load_project,
    title_line,
)

OPEN_QUOTES = {"「": "」", "“": "”"}
NON_SPEECH = (
    "寫著", "写着", "寫道", "写道", "所謂", "所谓", "叫做", "稱為", "称为",
    "標語", "标语", "口號", "口号", "四個字", "四个字", "這三個字", "这三个字",
    "註明", "注明", "刻著", "刻着", "印著", "印着", "題著", "题着",
)
VERB_RE = re.compile("(?:" + SPEECH_VERBS + ")")


def quote_spans(text: str):
    spans = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch not in OPEN_QUOTES:
            i += 1
            continue
        close = OPEN_QUOTES[ch]
        depth = 1
        j = i + 1
        while j < len(text):
            if text[j] == ch:
                depth += 1
            elif text[j] == close:
                depth -= 1
                if depth == 0:
                    break
            j += 1
        if depth == 0:
            spans.append((i, j + 1, text[i + 1:j]))
            i = j + 1
        else:
            i += 1
    return spans


def aliases(cfg: dict):
    out = []
    for name, info in (cfg.get("characters") or {}).items():
        code = info.get("code")
        if not code:
            continue
        for a in [name] + list(info.get("aliases") or []):
            a = str(a).strip()
            if len(a) >= 2:
                out.append((a, name, code))
    out.sort(key=lambda x: len(x[0]), reverse=True)
    return out


def explicit_speaker(before: str, after: str, alist):
    """Look for 'name + speech verb' near the quote. Return (code, name, score)."""
    best = None
    for alias, name, code in alist:
        for ctx, side in ((before, "before"), (after, "after")):
            start = 0
            while True:
                pos = ctx.find(alias, start)
                if pos < 0:
                    break
                start = pos + 1
                if side == "before":
                    tail = ctx[pos + len(alias): pos + len(alias) + 18]
                    # 名字後面接「說／道／問……」才算是說話提示
                    if VERB_RE.search(tail) or re.search(r"[：:]\s*$", tail):
                        score = len(ctx) - pos
                        if best is None or score < best[2]:
                            best = (code, name, score)
                else:
                    head = ctx[max(0, pos - 18):pos]
                    tail = ctx[pos + len(alias): pos + len(alias) + 8]
                    if VERB_RE.search(head) or re.match(r"\s*(?:說|说|道|問|问|答|喊|叫|笑)", tail):
                        score = pos
                        if best is None or score < best[2]:
                            best = (code, name, score)
    return best


def pronoun_speaker(before: str, after: str, cfg: dict):
    text = after[:14] + " " + before[-14:]
    for pronoun, gender in (("她", "f"), ("他", "m")):
        if re.search(pronoun + r"\s*(?:說|说|道|問|问|答|喊|叫|笑)", text):
            codes = []
            for info in (cfg.get("characters") or {}).values():
                g = str(info.get("gender", "")).lower()
                if gender == "f" and g in ("f", "female", "女"):
                    codes.append(info.get("code"))
                if gender == "m" and g in ("m", "male", "男"):
                    codes.append(info.get("code"))
            codes = sorted({c for c in codes if c})
            if len(codes) == 1:
                return codes[0]
    return None


def is_nonspeech(text: str, start: int, end: int, content: str) -> bool:
    before = text[max(0, start - 14):start]
    after = text[end:end + 12]
    if any(w in before for w in NON_SPEECH):
        return True
    if any(w in after for w in ("四個字", "四个字", "這三個字", "这三个字", "幾個字", "几个字")):
        return True
    # 「『周』字」這類是在說字形，不是對白
    tail = after.lstrip()
    if tail.startswith(("字", "個字", "个字")):
        return True
    return False


def annotate_chapter(cfg: dict, chapter: Path):
    title = title_line(cfg, chapter)
    out = [f"n|{title}"]
    report = []
    alist = aliases(cfg)
    recent = []
    last_code = None
    para_no = 0

    def add(speaker: str, text: str):
        text = text.strip()
        if text:
            out.append(f"{speaker}|{text}")

    for raw in chapter.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("# "):
            continue
        if re.fullmatch(r"-{3,}", line):
            out.append("---")
            recent = []
            last_code = None
            continue
        para_no += 1
        spans = quote_spans(line)
        if not spans:
            add("n", line)
            continue

        buf = []
        pos = 0
        for start, end, content in spans:
            buf.append(line[pos:start])
            before = line[max(0, start - 55):start]
            after = line[end:end + 55]
            if is_nonspeech(line, start, end, content):
                buf.append(line[start:end])
                pos = end
                continue

            found = explicit_speaker(before, after, alist)
            if found:
                code, name, _ = found
                reason = f"提示：{name}"
            elif pronoun_speaker(before, after, cfg):
                code = pronoun_speaker(before, after, cfg)
                reason = "提示：他／她說"
            elif last_code:
                code = last_code
                reason = "無提示，沿用上一位說話者"
                report.append((para_no, content, reason))
            else:
                code = "W" if re.search(r"(?:姑娘|小姐|夫人|太太|她)", before[-12:]) else "G"
                reason = "無提示，用一般聲"
                report.append((para_no, content, reason))

            add("n", "".join(buf))
            buf = []
            add(code, content)
            last_code = code
            if code not in recent:
                recent.append(code)
                recent = recent[-4:]
            pos = end
        buf.append(line[pos:])
        add("n", "".join(buf))

    return "\n".join(out) + "\n", report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--chapter", default="all", help="chapter number like 03, or all")
    args = ap.parse_args()
    cfg = load_project(args.project)
    root = Path(cfg["_root"])
    files = chapter_files(root)
    if args.chapter != "all":
        want = int(args.chapter)
        files = [f for f in files if chapter_no_name(f)[0] == want]
    if not files:
        raise SystemExit("no chapter files")

    for ch in files:
        no, _ = chapter_no_name(ch)
        if no is None:
            continue
        script, report = annotate_chapter(cfg, ch)
        dst = root / "有聲書" / f"script_{no:02d}.txt"
        dst.write_text(script, encoding="utf-8")
        rep = root / "有聲書" / f"script_{no:02d}.report.txt"
        if report:
            rep.write_text(
                "\n".join(f"第{p}段：{t[:50]}　→ {r}" for p, t, r in report) + "\n",
                encoding="utf-8",
            )
        elif rep.exists():
            rep.unlink()
        print(f"{no:02d} {ch.stem}: {len(script.splitlines())} lines, uncertain {len(report)}")

    print("提醒：無提示的對白已先沿用上一位或一般聲，請看 report.txt 覆核。")


if __name__ == "__main__":
    main()
