from pathlib import Path

for num in ["00", "01", "02", "03"]:
    lines = Path("scripts", f"multi_{num}.txt").read_text(encoding="utf-8").splitlines()
    print("===", num)
    for i in range(1, len(lines)):
        if lines[i] == lines[i - 1] and lines[i].strip() and lines[i] != "---":
            print(i, lines[i][:160])
