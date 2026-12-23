from pathlib import Path
import re

changed = []
for p in sorted(Path("source").glob("*.annotated.txt")):
    txt = p.read_text(encoding="utf-8-sig")
    new = re.sub(r"(?m)^n\|---\s*$", "---", txt)
    if new != txt:
        p.write_text(new, encoding="utf-8")
        changed.append((p.name, txt.count("n|---")))
print("fixed:", len(changed))
for name, n in changed:
    print(name, n)
