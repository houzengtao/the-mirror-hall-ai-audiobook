import sys
from pathlib import Path

from opencc import OpenCC


def convert_script(src: Path, dst: Path) -> None:
    cc = OpenCC("tw2sp")
    out = []
    for line in src.read_text(encoding="utf-8").splitlines():
        if line.strip() == "---":
            out.append(line)
        elif "|" in line:
            code, text = line.split("|", 1)
            out.append(f"{code}|{cc.convert(text)}")
        else:
            out.append(cc.convert(line))
    dst.write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    convert_script(Path(sys.argv[1]), Path(sys.argv[2]))
    print(f"done: {sys.argv[2]}")
