from pathlib import Path
import re

root = Path(".")
text = (root / "index.html").read_text(encoding="utf-8")
links = re.findall(r'href="([^"]+)"', text)
missing = []
for link in links:
    if link.startswith(("http:", "https:", "#")):
        continue
    if not (root / link).exists():
        missing.append(link)
print("cards", text.count('<article class="chapter"'))
print("audio tags", text.count("<audio"))
print("links", len(links), "missing", missing)

for name in ("playlist.m3u", "playlist_single.m3u"):
    lines = [x for x in (root / name).read_text(encoding="utf-8").splitlines() if x and not x.startswith("#")]
    print(name, len(lines), "missing", [x for x in lines if not (root / x).exists()])
