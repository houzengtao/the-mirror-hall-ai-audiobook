from __future__ import annotations

import json
import re
from pathlib import Path

import imageio_ffmpeg
from opencc import OpenCC

CC = OpenCC("tw2sp")
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

SPEECH_VERBS = (
    "说道|問道|问道|答道|应道|應道|回道|笑道|哭道|怒道|叹道|嘆道|喝道|叫道|"
    "嚷道|骂道|罵道|低声道|低聲說|沉声道|沉聲道|冷冷道|缓缓道|緩緩道|"
    "说|道|问|問|答|喊|叫|笑|喃喃|自语|自語|补充|補充|解释|解釋"
)

CHONG_WORDS = [
    "重新", "重來", "重来", "重複", "重复", "重覆", "重疊", "重叠", "重建",
    "重組", "重组", "重整", "重演", "重審", "重审", "重啟", "重启", "重遊",
    "重游", "重聚", "重逢", "重婚", "重印", "重製", "重制", "重播", "重溫",
    "重温", "重考", "重讀", "重读", "重寫", "重写", "重做", "重說", "重说",
    "重提", "重估", "重算", "重登", "重現", "重现", "重返", "重回", "重投",
    "重拾", "重述", "重申", "重振", "重興", "重兴", "重圓", "重圆", "重歸",
    "重归", "重開", "重开", "重判", "重查", "重計", "重计", "重修", "重築",
    "重筑", "重奏", "重唱", "重編", "重编", "重陽", "重阳", "重慶", "重庆",
    "重圍", "重围", "重九", "重霄", "重蹈", "重見", "重见", "重光", "重出",
    "重臨", "重临",
]

ZHANG_WORDS = [
    "長大成人", "长大成人", "長知識", "长知识", "長見識", "长见识", "長本事",
    "长本事", "長力氣", "长力气", "長個子", "长个子", "長大", "长大", "長得",
    "长得", "長相", "长相", "長進", "长进", "長成", "长成", "長高", "长高",
    "長胖", "长胖", "長肉", "长肉", "長牙", "长牙", "長草", "长草", "長霉",
    "长霉", "長瘡", "长疮", "長鏽", "长锈", "增長", "增长", "成長", "成长",
    "生長", "生长", "滋長", "滋长", "助長", "助长", "家長", "家长", "長輩",
    "长辈", "長官", "长官", "長者", "长者", "長老", "长老", "長兄", "长兄",
    "長姐", "长姐", "長男", "长男", "長女", "长女", "長子", "长子", "長孫",
    "长孙", "長媳", "长媳", "長房", "长房", "長幼", "长幼", "長上", "长上",
    "長親", "长亲", "長公主", "长公主", "長史", "长史", "行長", "行长",
    "長吏", "长吏", "校長", "校长", "部長", "部长", "市長", "市长", "州長",
    "州长", "縣長", "县长", "院長", "院长", "會長", "会长", "社長", "社长",
    "船長", "船长", "機長", "机长", "連長", "连长", "排長", "排长", "班長",
    "班长", "組長", "组长", "科長", "科长", "處長", "处长", "局長", "局长",
    "廳長", "厅长", "署長", "署长", "館長", "馆长", "站長", "站长", "廠長",
    "厂长", "村長", "村长", "鎮長", "镇长", "鄉長", "乡长", "區長", "区长",
    "省長", "省长", "總長", "总长", "次長", "次长", "秘書長", "秘书长",
    "理事長", "理事长", "董事長", "董事长", "委員長", "委员长", "參謀長",
    "参谋长", "教長", "教长",
]

CHONG_WORDS = [CC.convert(w) for w in CHONG_WORDS]
ZHANG_WORDS = [CC.convert(w) for w in ZHANG_WORDS]


def load_project(root: str | Path) -> dict:
    p = Path(root)
    cfg = json.loads((p / "project.json").read_text(encoding="utf-8"))
    cfg["_root"] = str(p.resolve())
    return cfg


def save_project(cfg: dict) -> None:
    root = Path(cfg["_root"])
    data = {k: v for k, v in cfg.items() if not k.startswith("_")}
    (root / "project.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def safe_slug(text: str, limit: int = 28) -> str:
    s = re.sub(r'[\\/:*?"<>|\s]+', "-", text).strip("-")
    return (s or "novel")[:limit]


def chapter_files(root: str | Path) -> list[Path]:
    files = sorted((Path(root) / "小說").glob("*.md"))
    return [f for f in files if f.name not in {"全書.md"}]


def chapter_no_name(path: Path) -> tuple[int | None, str]:
    m = re.match(r"^(\d+)_(.+)$", path.stem)
    if not m:
        return None, path.stem
    return int(m.group(1)), m.group(2)


def chapter_title(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem


def book_title(cfg: dict) -> str:
    return (cfg.get("book_title") or cfg.get("title") or "無題").strip().strip("。")


def title_line(cfg: dict, chapter: Path) -> str:
    t = chapter_title(chapter).replace("　", "，").strip()
    t = t.rstrip("。")
    return f"{book_title(cfg)}。{t}。"


def character_name(cfg: dict, code: str) -> str:
    for name, info in (cfg.get("characters") or {}).items():
        if info.get("code") == code:
            return name
    return ""


def voice_name(cfg: dict, code: str) -> str:
    return character_name(cfg, code) or cfg.get("voices", {}).get(code, {}).get("name", code)


def parse_script(path: str | Path, voices: dict) -> list[dict]:
    segs = []
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line == "---":
            if segs:
                segs[-1]["gap"] = 0.9
            continue
        parts = line.split("|", 2)
        trim = False
        if len(parts) == 3 and re.fullmatch(r"\d+(?:\.\d+)?t?", parts[1].strip()):
            code, gap_s, text = parts[0].strip(), parts[1].strip(), parts[2].strip()
            if gap_s.endswith("t"):
                trim = True
                gap_s = gap_s[:-1]
            gap = float(gap_s)
        else:
            code, text = parts[0].strip(), parts[1].strip()
            gap = 0.25
        if code not in voices:
            raise ValueError(f"unknown speaker {code!r}: {line[:80]}")
        segs.append({"s": code, "t": text, "gap": gap, "trim": trim})
    return segs


def merge_segments(segs: list[dict]) -> list[dict]:
    merged = []
    for seg in segs:
        prev = merged[-1] if merged else None
        if prev and prev["s"] == seg["s"] and prev["gap"] == 0.25 and seg["gap"] == 0.25:
            prev["t"] += "\n" + seg["t"]
        else:
            merged.append(dict(seg))
    return merged


def fix_pronunciation(text: str) -> str:
    """Convert to Simplified for zh-CN TTS, then substitute polyphonic characters."""
    text = CC.convert(text)
    text = text.replace("幺", "麼").replace("么", "麼")
    text = text.replace("擡", "抬")

    for word in sorted(CHONG_WORDS, key=len, reverse=True):
        text = text.replace(word, word.replace("重", "崇"))
    text = text.replace("重", "仲")

    for word in sorted(ZHANG_WORDS, key=len, reverse=True):
        text = text.replace(word, word.replace("长", "掌"))
    text = text.replace("长", "常")
    return text


def ensure_dirs(root: str | Path) -> None:
    p = Path(root)
    for d in ("小說", "有聲書", "故事"):
        (p / d).mkdir(parents=True, exist_ok=True)
