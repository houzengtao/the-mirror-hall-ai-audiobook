import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_multivoice_en as m

for k, v in m.VOICES.items():
    print(f'| `{k}` | {v["label"]} | `{v["voice"]}` | `{v["rate"]}` | `{v["pitch"]}` |')
