from pathlib import Path
import collections

seen = collections.defaultdict(list)
for p in sorted(Path("chapters").glob("*.md")):
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if len(line) > 80 and line != "---":
            seen[line].append((p.name, i))
for line, locs in seen.items():
    if len(locs) > 1:
        print(locs, line[:140])
