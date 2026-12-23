from pathlib import Path
import re

root = Path(".")
problems = []
for p in sorted((root / "chapters").glob("*.md")):
    text = p.read_text(encoding="utf-8")
    if "\ufffd" in text:
        problems.append(f"{p.name}: replacement char")
    if re.search(r"(?m)^\d+(?:\.\d+)?\|", text):
        problems.append(f"{p.name}: gap artifact")
    if re.search(r"(?m)^[A-Za-z]\|", text):
        problems.append(f"{p.name}: code artifact")
    if "TITLE|" in text:
        problems.append(f"{p.name}: TITLE artifact")
    if re.search(r"(?m)^n\|", text):
        problems.append(f"{p.name}: n| artifact")
    if "\u3400" <= max(text, default=" ") <= "\u9fff":
        problems.append(f"{p.name}: Han char")

book = (root / "The_Mirror_Hall_EN.md").read_text(encoding="utf-8")
if "\ufffd" in book:
    problems.append("book: replacement char")
if re.search(r"(?m)^(?:n|[A-Za-z])\|", book):
    problems.append("book: code artifact")

for p in sorted((root / "scripts").glob("*.txt")):
    text = p.read_text(encoding="utf-8")
    if "\ufffd" in text:
        problems.append(f"{p.name}: replacement char")
    if "\u3400" <= max(text, default=" ") <= "\u9fff":
        problems.append(f"{p.name}: Han char")

print("problems", len(problems))
for x in problems:
    print(x)
