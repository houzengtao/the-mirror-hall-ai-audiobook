from pathlib import Path
import collections
import re
import sys

for num in sys.argv[1:]:
    s = next(Path("source").glob(f"{num}_*.annotated.txt")).read_text(encoding="utf-8")
    m = Path("scripts", f"multi_{num}.txt").read_text(encoding="utf-8")
    s = "\n".join(l.split("|", 1)[1] for l in s.splitlines() if "|" in l and not l.startswith("TITLE"))
    m = "\n".join(l.split("|", 1)[1] for l in m.splitlines() if "|" in l and not l.startswith("TITLE"))
    pat = re.compile(r"[A-Za-z]+(?:['\u2019-][A-Za-z]+)*")
    sw = collections.Counter(pat.findall(s))
    mw = collections.Counter(pat.findall(m))
    print("===", num, "missing", sum((sw - mw).values()), "extra", sum((mw - sw).values()))
    print("missing:", (sw - mw).most_common(60))
    print("extra:", (mw - sw).most_common(30))
