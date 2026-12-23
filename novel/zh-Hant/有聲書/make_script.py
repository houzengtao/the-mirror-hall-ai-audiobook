import re
import sys
from pathlib import Path

from opencc import OpenCC


def main() -> None:
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    cc = OpenCC("tw2sp")
    lines = []
    for line in src.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or re.fullmatch(r"-{3,}", s) or s.startswith("# "):
            continue
        lines.append("n|" + cc.convert(s))
    dst.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"done: {dst} ({len(lines)} paragraphs)")


if __name__ == "__main__":
    main()
