from pathlib import Path
import re

pat = re.compile(r"\b(said|asked|replied|answered|whispered|shouted|called|added|murmured|repeated|told)\b", re.I)
for p in sorted(Path("source").glob("*.annotated.txt")):
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip() == "---" or "|" not in line:
            continue
        c, t = line.split("|", 1)
        if c == "n" or c == "TITLE":
            continue
        if pat.search(t):
            print(f"{p.name}:{i}: {c}|{t[:180]}")
