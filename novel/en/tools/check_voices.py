from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_multivoice_en as mm

used = set()
for pattern in ("source/*.annotated.txt", "scripts/multi_*.txt"):
    for p in sorted(Path(".").glob(pattern)):
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip() == "---" or line.startswith("TITLE|") or "|" not in line:
                continue
            used.add(line.split("|", 1)[0].strip())
print("used", "".join(sorted(used)))
print("missing", sorted(used - set(mm.VOICES)))
print("unused", sorted(set(mm.VOICES) - used))
