from pathlib import Path
import sys

for spec in sys.argv[1:]:
    name, nums = spec.split(":", 1)
    lines = Path("source", name).read_text(encoding="utf-8").splitlines()
    for n in [int(x) for x in nums.split(",")]:
        print(f"{name}:{n}: {lines[n-1]!r}")
