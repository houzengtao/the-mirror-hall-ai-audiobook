import argparse
import asyncio
import re
from pathlib import Path

import edge_tts


def clean_markdown(text: str) -> tuple[str, str]:
    lines = []
    title = ""
    for line in text.splitlines():
        s = line.strip()
        if not s:
            lines.append("")
            continue
        if re.fullmatch(r"-{3,}", s):
            continue
        if s.startswith("# "):
            title = s[2:].strip().replace("\u3000", "，")
            continue
        lines.append(s)
    body = "\n".join(lines)
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    return title, body


async def synth(text: str, voice: str, rate: str, out: Path) -> None:
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    await communicate.save(str(out))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("output")
    parser.add_argument("--voice", default="zh-CN-YunjianNeural")
    parser.add_argument("--rate", default="-4%")
    parser.add_argument("--no-intro", action="store_true")
    args = parser.parse_args()

    src = Path(args.source)
    out = Path(args.output)
    title, body = clean_markdown(src.read_text(encoding="utf-8"))
    text = body if args.no_intro else f"鏡廳。{title}。\n\n{body}"
    out.parent.mkdir(parents=True, exist_ok=True)
    asyncio.run(synth(text, args.voice, args.rate, out))
    print(f"done: {out} ({out.stat().st_size:,} bytes, {len(text):,} chars)")


if __name__ == "__main__":
    main()
