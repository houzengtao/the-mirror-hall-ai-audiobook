from pathlib import Path

root = Path(__file__).resolve().parent.parent
style = root / "STYLE_SHEET.md"
text = style.read_text(encoding="utf-8")
head = text.split("## Chapter titles", 1)[0].rstrip()
lines = ["## Chapter titles", ""]
for p in sorted((root / "source").glob("*.annotated.txt")):
    if p.name.startswith("_"):
        continue
    title = p.read_text(encoding="utf-8").splitlines()[0][6:].strip()
    lines.append(f"- {title}")
style.write_text(head + "\n\n" + "\n".join(lines) + "\n", encoding="utf-8", newline="\n")
print("updated", style)
