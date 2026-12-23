from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
CHAPTERS = ROOT / "chapters"
OUT = ROOT / "The_Mirror_Hall_EN.md"


def main():
    files = sorted(CHAPTERS.glob("*.md"))
    parts = [
        "# The Mirror Hall",
        "",
        "*A Novel of Names and Power*",
        "",
        "English edition",
        "",
        "---",
        "",
        "## Contents",
        "",
    ]
    for p in files:
        first = p.read_text(encoding="utf-8").splitlines()[0]
        title = first[2:].strip() if first.startswith("# ") else p.stem
        anchor = re.sub(r"[^a-z0-9 -]", "", title.lower()).replace(" ", "-")
        parts.append(f"- [{title}](#{anchor})")
    parts.extend(["", "---", ""])
    for p in files:
        parts.append(p.read_text(encoding="utf-8").rstrip())
        parts.extend(["", "---", ""])
    if parts[-1] == "---":
        parts.pop()
    OUT.write_text("\n".join(parts).rstrip() + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({OUT.stat().st_size:,} bytes, {len(files)} units)")


if __name__ == "__main__":
    main()
