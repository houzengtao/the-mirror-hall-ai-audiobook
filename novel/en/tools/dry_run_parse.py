from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_audiobook_en as single
import make_multivoice_en as multi

for p in sorted(Path("scripts").glob("script_*.txt")):
    try:
        s = single.parse_script(p)
        m = multi.parse_script(p)
        print(f"{p.name}: single={len(s)} multi={len(m)}")
    except SystemExit as e:
        print(f"{p.name}: ERROR {e}")
