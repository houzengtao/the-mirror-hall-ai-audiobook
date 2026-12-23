from pathlib import Path
import re

root = Path(__file__).resolve().parent.parent
zh_dir = root.parent / "鏡廳"


def zh_scenes(path):
    text = path.read_text(encoding="utf-8-sig")
    text = re.sub(r"(?m)^#.*$", "", text)
    parts = re.split(r"(?m)^\s*---\s*$", text)
    out = []
    for part in parts:
        paras = [x.strip() for x in part.splitlines() if x.strip()]
        out.append(len(paras))
    return out


def en_scenes(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    lines = [x for x in lines if x.strip() and not x.startswith("TITLE|")]
    out = []
    cur = 0
    for line in lines:
        if line.strip() == "---":
            out.append(cur)
            cur = 0
        else:
            cur += 1
    out.append(cur)
    return out


for p in sorted((root / "source").glob("*.annotated.txt")):
    if p.name.startswith("_"):
        continue
    num = p.name.split("_", 1)[0]
    zh = next(iter(sorted(zh_dir.glob(num + "_*.md"))), None)
    if not zh:
        continue
    zs = zh_scenes(zh)
    es = en_scenes(p)
    if len(zs) != len(es):
        print(f"{p.name}: SCENE COUNT zh={len(zs)} en={len(es)}")
        continue
    diffs = [(i + 1, z, e) for i, (z, e) in enumerate(zip(zs, es)) if abs(z - e) > 2]
    if diffs:
        print(f"{p.name}: " + ", ".join(f"s{i}:{z}->{e}" for i, z, e in diffs))
