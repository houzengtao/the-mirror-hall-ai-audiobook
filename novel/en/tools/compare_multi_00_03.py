from pathlib import Path
import collections
import re

root = Path(".")
for num in ["00", "01", "02", "03"]:
    src = next(root.glob(f"source/{num}_*.annotated.txt"))
    mul = root / "scripts" / f"multi_{num}.txt"
    sw = collections.Counter(re.findall(r"[A-Za-z]+(?:['\u2019-][A-Za-z]+)*", src.read_text(encoding="utf-8")))
    mw = collections.Counter(re.findall(r"[A-Za-z]+(?:['\u2019-][A-Za-z]+)*", mul.read_text(encoding="utf-8")))
    print(num, sum(sw.values()), sum(mw.values()), "missing", sum((sw - mw).values()), "extra", sum((mw - sw).values()))
    print("  missing top", (sw - mw).most_common(12))
    print("  extra top", (mw - sw).most_common(12))
