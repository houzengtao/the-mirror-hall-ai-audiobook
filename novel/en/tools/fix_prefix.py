from pathlib import Path
import re

changed = []
for p in sorted(Path("source").glob("*.annotated.txt")):
    txt = p.read_text(encoding="utf-8-sig")
    new = re.sub(r"(?m)^n\|([A-Za-z])\|", r"\1|", txt)
    if new != txt:
        p.write_text(new, encoding="utf-8")
        changed.append(p.name)

print("fixed:", len(changed))
for name in changed:
    print(name)
