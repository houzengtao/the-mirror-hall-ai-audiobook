from pathlib import Path
import re

pat = re.compile(r"\b(paused|looked|stood|nodded|shrugged|smiled|laughed|turned|sat|rose|walked|glanced|sighed|hesitated|continued|went on)\b", re.I)
for p in sorted(Path("source").glob("*.annotated.txt")):
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip() == "---" or "|" not in line:
            continue
        c, t = line.split("|", 1)
        if c == "n":
            continue
        if pat.search(t):
            print(f"{p.name}:{i}: {c}|{t[:200]}")
