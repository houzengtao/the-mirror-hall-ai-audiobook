from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent.parent
source = root / "source"
chapters = root / "chapters"
scripts = root / "scripts"
chapters.mkdir(exist_ok=True)
scripts.mkdir(exist_ok=True)

for src in sorted(source.glob("*.annotated.txt")):
    if src.name.startswith("_"):
        continue
    stem = src.name.replace(".annotated.txt", "")
    num = stem.split("_", 1)[0]
    md = chapters / f"{stem}.md"
    script = scripts / f"script_{num}.txt"
    multi = scripts / f"multi_{num}.txt"
    subprocess.run(
        [sys.executable, str(root / "tools" / "render_en.py"), str(src), str(md), str(script)],
        check=True,
    )
    # Units 00-03 have hand-annotated full-cast scripts; do not overwrite them
    # with the single-narrator script.
    if num not in {"00", "01", "02", "03"}:
        multi.write_text(script.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
print("rendered", len(list(source.glob("*.annotated.txt"))), "units")
