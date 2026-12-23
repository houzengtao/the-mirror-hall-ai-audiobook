from pathlib import Path

for name in [
    "35_chapter_thirty_five.annotated.txt",
    "40_chapter_forty.annotated.txt",
    "54_chapter_fifty_four.annotated.txt",
    "30_chapter_thirty.annotated.txt",
]:
    print("===", name)
    for i, line in enumerate(Path("source", name).read_text(encoding="utf-8").splitlines(), 1):
        if line.strip() == "---" or "|" not in line:
            continue
        c, t = line.split("|", 1)
        if (c != "n" and (t.startswith('"') or t.startswith("\u201c"))) or (
            " she said" in t or " he said" in t or " said," in t
        ):
            print(i, line[:240])
