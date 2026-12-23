from pathlib import Path
import re

for p in sorted(Path("source").glob("*.annotated.txt")):
    txt = p.read_text(encoding="utf-8-sig")
    bad = []
    for i, line in enumerate(txt.splitlines(), 1):
        if re.match(r"^n\|[A-Za-z]\|", line):
            bad.append((i, line[:100]))
    if bad:
        print(p.name, len(bad))
        for x in bad[:8]:
            print(" ", x)
