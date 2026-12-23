from pathlib import Path
import sys

specs = sys.argv[1:]
for spec in specs:
    name, nums = spec.split(":", 1)
    lines = Path("source", name).read_text(encoding="utf-8").splitlines()
    wanted = [int(x) for x in nums.split(",")]
    print("===", name)
    for n in wanted:
        for i in range(max(1, n - 2), min(len(lines), n + 2) + 1):
            print(f"{i}: {lines[i-1][:240]}")
        print("-")
