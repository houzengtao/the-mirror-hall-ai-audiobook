from pathlib import Path
import re

total = 0
for p in sorted(Path("source").glob("*.annotated.txt")):
    n = 0
    for line in p.read_text(encoding="utf-8").splitlines():
        if re.match(r"^[A-Za-z]+\|\d+(?:\.\d+)?\|", line):
            n += 1
    if n:
        print(p.name, n)
        total += n
print("total", total)
