from pathlib import Path
import re

patterns = [
    (r"\b(\w+)\s+\1\b", "repeated word"),
    (r"  +", "double space"),
    (r"\s+[,.;:!?]", "space before punctuation"),
    (r"\.\.(?!\.)", "double period"),
    (r"“\s*”", "empty quote"),
]
for p in sorted(Path("chapters").glob("*.md")):
    text = p.read_text(encoding="utf-8")
    for pat, label in patterns:
        for m in re.finditer(pat, text):
            s = max(0, m.start() - 40)
            e = min(len(text), m.end() + 40)
            print(f"{p.name}: {label}: ...{text[s:e]!r}...")
