from pathlib import Path
import re
import json

root = Path(__file__).resolve().parent.parent
src_dir = root / "source"
zh_dir = root.parent / "鏡廳"

valid = set("nDdFMCBAIJUkmetbcBHQWSZREGVYKNOTPXhugasoqwy rjzlvf".replace(" ", ""))
rows = []
for p in sorted(src_dir.glob("*.annotated.txt")):
    if p.name.startswith("_"):
        continue
    txt = p.read_text(encoding="utf-8-sig")
    lines = [ln for ln in txt.splitlines() if ln.strip()]
    title = lines[0][6:].strip() if lines and lines[0].startswith("TITLE|") else ""
    body = [ln for ln in lines if not ln.startswith("TITLE|")]
    codes = {}
    han = 0
    fffd = 0
    outer_quote_dialogue = []
    bad_codes = set()
    multi = 0
    empty = 0
    for ln in body:
        if ln.strip() == "---":
            continue
        if "|" not in ln:
            empty += 1
            continue
        code, text = ln.split("|", 1)
        code = code.strip()
        text = text.strip()
        if not text:
            empty += 1
        codes[code] = codes.get(code, 0) + 1
        if code not in valid:
            bad_codes.add(code)
        han += len(re.findall(r"[\u3400-\u9fff]", text))
        fffd += text.count("\ufffd")
        if code != "n" and text[:1] in {'"', "\u201c"}:
            outer_quote_dialogue.append((code, text[:70]))
        if re.search(r"\|[A-Za-z]\|", text):
            multi += 1
    words = len(re.findall(r"[A-Za-z]+(?:['\u2019-][A-Za-z]+)*", txt))
    num = p.name.split("_", 1)[0]
    zh = next(iter(sorted(zh_dir.glob(num + "_*.md"))), None)
    zh_chars = 0
    if zh:
        zt = zh.read_text(encoding="utf-8-sig")
        zh_chars = len(re.findall(r"[\u3400-\u9fff]", zt))
    rows.append({
        "file": p.name,
        "title": title,
        "lines": len(body),
        "scenes": sum(1 for ln in body if ln.strip() == "---"),
        "words": words,
        "zh_chars": zh_chars,
        "ratio": round(words / zh_chars, 3) if zh_chars else 0,
        "speakers": "".join(sorted(codes, key=lambda c: (c != "n", c))),
        "han": han,
        "fffd": fffd,
        "empty": empty,
        "bad_codes": "".join(sorted(bad_codes)),
        "multi": multi,
        "quoted_dialogue": len(outer_quote_dialogue),
    })

for r in rows:
    flags = []
    if r["han"]:
        flags.append("HAN")
    if r["fffd"]:
        flags.append("FFFD")
    if r["empty"]:
        flags.append("EMPTY")
    if r["bad_codes"]:
        flags.append("BADCODE:" + r["bad_codes"])
    if r["multi"]:
        flags.append("MULTI")
    if r["quoted_dialogue"]:
        flags.append("QUOTED")
    if r["ratio"] < 0.55:
        flags.append("SHORT")
    print(
        f"{r['file'][:36]:36} words={r['words']:5} zh={r['zh_chars']:5} "
        f"ratio={r['ratio']:.2f} scenes={r['scenes']:2} spk={r['speakers']:20} "
        + " ".join(flags)
    )

print("\nTOTAL words", sum(r["words"] for r in rows))
print("TOTAL zh chars", sum(r["zh_chars"] for r in rows))
print("TOTAL ratio", round(sum(r["words"] for r in rows) / sum(r["zh_chars"] for r in rows), 3))
print("problem files", [r["file"] for r in rows if r["han"] or r["fffd"] or r["empty"] or r["bad_codes"] or r["multi"] or r["quoted_dialogue"]])
