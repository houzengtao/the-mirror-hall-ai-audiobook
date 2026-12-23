# -*- coding: utf-8 -*-
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
chapters = [
    "chapters/00_prologue.md",
    "chapters/01_chapter_one.md",
    "chapters/02_chapter_two.md",
    "chapters/03_chapter_three.md",
]

front = """# The Mirror Hall

### A Novel of Names and Power

#### English Edition — Pilot

*Translated from the Chinese*

---

## Contents

- Prologue — Six Bankers at the Golden Tower; A Silver Tongue Sends the Creditors Home
- Chapter One — The Smell of Cement; A King in the Cradle
- Chapter Two — A Tour of the Poor Streets; The Line Between People
- Chapter Three — Turned Away at the Club; Borders Drawn in the Ledger
"""

parts = [front]
for rel in chapters:
    text = (ROOT / rel).read_text(encoding="utf-8").strip()
    while text.endswith("---"):
        text = text[:-3].rstrip()
    parts.append(text)
(ROOT / "The_Mirror_Hall_Pilot.md").write_text(
    "\n\n---\n\n".join(parts) + "\n", encoding="utf-8", newline="\n"
)

m3u = ["#EXTM3U", "#PLAYLIST:The Mirror Hall — English Pilot (Full Cast)"]
for rel in [
    "audio/multi/00_prologue_multi.mp3",
    "audio/multi/01_chapter_one_multi.mp3",
    "audio/multi/02_chapter_two_multi.mp3",
    "audio/multi/03_chapter_three_multi.mp3",
]:
    m3u.append(rel)
(ROOT / "pilot.m3u").write_text("\n".join(m3u) + "\n", encoding="utf-8", newline="\n")

m3u_single = ["#EXTM3U", "#PLAYLIST:The Mirror Hall — English Pilot (Single Narrator)"]
for rel in [
    "audio/00_prologue.mp3",
    "audio/01_chapter_one.mp3",
    "audio/02_chapter_two.mp3",
    "audio/03_chapter_three.mp3",
]:
    m3u_single.append(rel)
(ROOT / "pilot_single.m3u").write_text("\n".join(m3u_single) + "\n", encoding="utf-8", newline="\n")
print("wrote The_Mirror_Hall_Pilot.md, pilot.m3u, and pilot_single.m3u")
