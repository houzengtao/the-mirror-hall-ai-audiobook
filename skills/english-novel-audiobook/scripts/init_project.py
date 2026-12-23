# -*- coding: utf-8 -*-
"""Create the folder skeleton and project.json for an English novel audiobook."""

import argparse
import json
import re
import shutil
from datetime import date
from pathlib import Path

# Voice palette: every name here is a proven edge-tts voice. Main cast gets a
# distinct timbre; minor characters may reuse a voice at a different rate/pitch.
VOICES = {
    "n": {"voice": "en-US-AndrewNeural", "rate": "-4%", "pitch": "+0Hz", "label": "Narrator"},
    "D": {"voice": "en-US-GuyNeural", "rate": "-2%", "pitch": "-2Hz", "label": "Lead man, firm"},
    "d": {"voice": "en-US-BrianNeural", "rate": "+2%", "pitch": "+10Hz", "label": "Boy / young lead"},
    "F": {"voice": "en-US-ChristopherNeural", "rate": "-6%", "pitch": "-8Hz", "label": "Elder man, gravelly"},
    "B": {"voice": "en-US-RogerNeural", "rate": "-8%", "pitch": "-6Hz", "label": "Man, dry and slow"},
    "S": {"voice": "en-US-SteffanNeural", "rate": "-2%", "pitch": "+0Hz", "label": "Man, neutral"},
    "G": {"voice": "en-US-EricNeural", "rate": "+4%", "pitch": "+8Hz", "label": "Man, bright and edgy"},
    "Z": {"voice": "en-US-SteffanNeural", "rate": "-8%", "pitch": "-4Hz", "label": "Man, low and old"},
    "T": {"voice": "en-US-ChristopherNeural", "rate": "-2%", "pitch": "-2Hz", "label": "Man, hard-edged"},
    "W": {"voice": "en-US-RogerNeural", "rate": "-4%", "pitch": "+0Hz", "label": "Man, smooth"},
    "M": {"voice": "en-GB-SoniaNeural", "rate": "-2%", "pitch": "+0Hz", "label": "Woman, British"},
    "A": {"voice": "en-US-AriaNeural", "rate": "-2%", "pitch": "+2Hz", "label": "Woman, composed"},
    "L": {"voice": "en-US-MichelleNeural", "rate": "-4%", "pitch": "+0Hz", "label": "Woman, warm"},
    "C": {"voice": "en-US-JennyNeural", "rate": "+0%", "pitch": "+4Hz", "label": "Woman, casual"},
    "R": {"voice": "en-US-AvaNeural", "rate": "-4%", "pitch": "-2Hz", "label": "Woman, low"},
    "E": {"voice": "en-US-EmmaNeural", "rate": "+2%", "pitch": "+2Hz", "label": "Woman, brisk"},
    "X": {"voice": "en-US-AriaNeural", "rate": "-8%", "pitch": "-2Hz", "label": "Woman, guarded"},
    "N": {"voice": "en-US-AnaNeural", "rate": "+2%", "pitch": "+6Hz", "label": "Girl"},
    "Y": {"voice": "en-US-EricNeural", "rate": "+6%", "pitch": "+10Hz", "label": "Youth, eager"},
    "O": {"voice": "en-IE-EmilyNeural", "rate": "-4%", "pitch": "+0Hz", "label": "Woman, Irish"},
    "k": {"voice": "en-US-BrianNeural", "rate": "-2%", "pitch": "-2Hz", "label": "Young man"},
    "m": {"voice": "en-US-AriaNeural", "rate": "-4%", "pitch": "+4Hz", "label": "Woman, spare 1"},
    "t": {"voice": "en-US-MichelleNeural", "rate": "+2%", "pitch": "+4Hz", "label": "Woman, spare 2"},
    "e": {"voice": "en-US-JennyNeural", "rate": "-6%", "pitch": "+0Hz", "label": "Woman, spare 3"},
}

BIBLE = """# Story bible - {title}

## One-line story

## Theme

## Cast

| Name | Code | Age at start | Voice (label) | Who they are | What they want | Fate |
|---|---|---|---|---|---|---|

## Timeline

| Year | Age | Event | Chapters |
|---|---|---|---|

## Structure

Three turning points and the ending, decided before drafting:

1.
2.
3.
Ending:

## Foreshadowing

| Planted in | Payoff in | Detail |
|---|---|---|

## Style rules

- American English, past tense, concrete nouns, short declarative rhythm.
- No CJK characters, no straight quotes, no markdown inside prose.
- Chapter titles are two balanced clauses joined by an em dash.

## Do not write

- No author's notes inside chapters.
- No invented facts about real people presented as history.
"""

OUTLINE = """# Chapter outline - {title}

One row per unit. Fill every row before drafting prose.

| File | Spoken title | One-sentence summary | Hook at the end |
|---|---|---|---|
| 00_prologue.md | Prologue | | |
| 01_chapter_one.md | Chapter One | | |
"""


def slug(text):
    out = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return out[:48] or "novel"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--title", required=True)
    ap.add_argument("--theme", default="", help="一句話主題，寫進 bible")
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--chapters", type=int, default=24, help="正文章數（另加 prologue 與 epilogue）")
    ap.add_argument("--words", nargs=2, type=int, metavar=("MIN", "MAX"), default=[1300, 1800])
    ap.add_argument("--out", default=".", help="專案父目錄")
    ap.add_argument("--force", action="store_true", help="覆蓋已有 project.json")
    args = ap.parse_args()

    units = args.chapters + 2
    root = Path(args.out).resolve() / f"{slug(args.title)}-{date.today():%Y%m%d}"
    if (root / "project.json").exists() and not args.force:
        raise SystemExit(f"已存在 {root}/project.json；要重來加 --force，否則換個 --out")
    for sub in ("story", "chapters", "scripts", "audio/multi"):
        (root / sub).mkdir(parents=True, exist_ok=True)

    cfg = {
        "book_title": args.title,
        "subtitle": args.subtitle,
        "year": str(date.today().year),
        "units": units,
        "word_range": args.words,
        "disclaimer": (
            "This is a work of fiction. Characters, place names, and institutions have been "
            "altered, and much of the plot is invented; any resemblance to real persons or "
            "events is purely coincidental."
        ),
        "album_single": f"{args.title} - English Edition",
        "album_multi": f"{args.title} - English Edition (Multi-Voice)",
        "artist_single": args.title,
        "artist_multi": f"{args.title} - English Cast",
        "audio_layout": "subdir",
        "dirs": {"story": "story", "chapters": "chapters", "scripts": "scripts", "audio": "audio"},
        "gaps": {
            "segment": 0.28,
            "segment_single": 0.35,
            "section": 1.0,
            "first": 1.1,
            "last": 0.8,
            "chapter": 1.2,
        },
        "voices": VOICES,
    }
    (root / "project.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

    bible = root / "story" / "bible.md"
    if not bible.exists():
        bible.write_text(BIBLE.format(title=args.title), encoding="utf-8")
    outline = root / "story" / "outline.md"
    if not outline.exists():
        rows = ["| File | Spoken title | One-sentence summary | Hook at the end |", "|---|---|---|---|",
                "| 00_prologue.md | Prologue | | |"]
        for i in range(1, args.chapters + 1):
            num = WORD_NUMS.get(i, str(i))
            rows.append(f"| {i:02d}_chapter_{num}.md | Chapter {num.replace('_', ' ').title()} | | |")
        rows.append(f"| {units - 1:02d}_epilogue.md | Epilogue | | |")
        outline.write_text(
            f"# Chapter outline - {args.title}\n\nFill every row before drafting prose.\n\n"
            + "\n".join(rows)
            + "\n",
            encoding="utf-8",
        )
    if args.theme:
        with bible.open("a", encoding="utf-8") as fh:
            fh.write(f"\n## Brief\n\n{args.theme}\n")

    print(root)
    print(f"units={units} (prologue + {args.chapters} chapters + epilogue), {args.words[0]}-{args.words[1]} words each")
    print("先填 story/bible.md 與 story/outline.md，再寫 chapters/")


WORD_NUMS = {
    1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight",
    9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen",
    15: "fifteen", 16: "sixteen", 17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty",
    21: "twenty_one", 22: "twenty_two", 23: "twenty_three", 24: "twenty_four", 25: "twenty_five",
    26: "twenty_six", 27: "twenty_seven", 28: "twenty_eight", 29: "twenty_nine", 30: "thirty",
    31: "thirty_one", 32: "thirty_two", 33: "thirty_three", 34: "thirty_four", 35: "thirty_five",
    36: "thirty_six", 37: "thirty_seven", 38: "thirty_eight", 39: "thirty_nine", 40: "forty",
    41: "forty_one", 42: "forty_two", 43: "forty_three", 44: "forty_four", 45: "forty_five",
    46: "forty_six", 47: "forty_seven", 48: "forty_eight", 49: "forty_nine", 50: "fifty",
    51: "fifty_one", 52: "fifty_two", 53: "fifty_three", 54: "fifty_four", 55: "fifty_five",
    56: "fifty_six",
}


if __name__ == "__main__":
    main()
