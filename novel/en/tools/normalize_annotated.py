# -*- coding: utf-8 -*-
"""Split annotated lines that accidentally contain several speaker segments."""
import re
import sys
from pathlib import Path

CODES = set("nDdFMCBAIJUkmetbcBHQWS LZREGVYKN OTPXhugasoqw y".replace(" ", ""))
SPLIT = re.compile(r"\|(?=(?:[" + re.escape("".join(sorted(CODES))) + r"])\|)")


def main(paths):
    for raw_path in paths:
        path = Path(raw_path)
        lines = path.read_text(encoding="utf-8").splitlines()
        out = []
        changed = 0
        for line in lines:
            if line.startswith("TITLE|") or line.strip() == "---":
                out.append(line)
                continue
            parts = SPLIT.split(line)
            if len(parts) > 1:
                changed += len(parts) - 1
            out.extend(p.strip() for p in parts if p.strip())
        path.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
        print(f"{path.name}: {changed} inline segments split")


if __name__ == "__main__":
    main(sys.argv[1:])
