import argparse
import json
import re
from datetime import datetime
from pathlib import Path

VOICES = {
    "n": {"name": "旁白", "voice": "zh-CN-YunjianNeural", "rate": "-4%", "pitch": "+0Hz"},
    "A": {"name": "男主角", "voice": "zh-CN-YunxiNeural", "rate": "-2%", "pitch": "+0Hz"},
    "B": {"name": "對手", "voice": "zh-CN-YunyangNeural", "rate": "-6%", "pitch": "-8Hz"},
    "F": {"name": "女主角", "voice": "zh-TW-HsiaoChenNeural", "rate": "+0%", "pitch": "+2Hz"},
    "M": {"name": "長輩", "voice": "zh-CN-YunyangNeural", "rate": "-10%", "pitch": "-10Hz"},
    "C": {"name": "同伴", "voice": "zh-CN-YunxiaNeural", "rate": "-2%", "pitch": "-2Hz"},
    "N": {"name": "女伴", "voice": "zh-CN-XiaoxiaoNeural", "rate": "-2%", "pitch": "+0Hz"},
    "X": {"name": "少年", "voice": "zh-CN-XiaoyiNeural", "rate": "+2%", "pitch": "+6Hz"},
    "Y": {"name": "年長女性", "voice": "zh-TW-HsiaoChenNeural", "rate": "-4%", "pitch": "-2Hz"},
    "G": {"name": "一般男性", "voice": "zh-CN-YunxiaNeural", "rate": "-2%", "pitch": "-2Hz"},
    "W": {"name": "一般女性", "voice": "zh-CN-XiaoxiaoNeural", "rate": "+2%", "pitch": "+2Hz"},
    "E": {"name": "年長男性", "voice": "zh-TW-YunJheNeural", "rate": "-2%", "pitch": "+0Hz"},
}

BIBLE = """# {title} 故事聖經

> 這是全書唯一設定來源。寫任何一回之前，先讀這份文件；寫完之後，不要把設定改掉。

## 一、一句話故事

（用一句話說清楚：誰，想要什麼，被什麼阻擋，付出什麼代價。）

## 二、主題與基調

- 主題：
- 基調：
- 說書人語氣：
- 時代與地域：
- 讀者應該記住的一句話：

## 三、人物表

| 人物 | 代號 | 別名／稱呼 | 性別 | 年齡 | 身份 | 目標 | 弱點 | 聲音 |
|---|---|---|---|---|---|---|---|---|
|  | A |  |  |  |  |  |  |  |
|  | B |  |  |  |  |  |  |  |
|  | F |  |  |  |  |  |  |  |
|  | M |  |  |  |  |  |  |  |

> 代號只能用 project.json 裡 voices 已有的鍵。主要人物一人一音；次要人物用 G／W／X／Y。

## 四、時間線

| 年份 | 主角年齡 | 事件 |
|---|---|---|
|  |  |  |

> 年齡、年份、季節、地點必須前後一致。每回開頭若寫明時間，要和這張表對得上。

## 五、章回大綱

| 回 | 標題（七字＋七字） | 主要事件 | 出場人物 | 結尾鉤子 |
|---|---|---|---|---|
| 楔子 |  |  |  |  |
| 第一回 |  |  |  |  |
| … |  |  |  |  |
| 尾聲 |  |  |  |  |

> 標題格式：`# 第一回　七字句　七字句`；楔子與尾聲只寫 `# 楔子`、`# 尾聲`。
> 每一回約 2,000～2,500 字，結尾要有一句讓人想翻下一回的鉤子。

## 六、伏筆與回收

| 伏筆 | 埋下 | 回收 |
|---|---|---|
|  |  |  |

## 七、語言與禁忌

- 繁體中文，全角標點。
- 章回體、說書人旁白；對白用「」。
- 不要寫作者按、章節工作註記、現代網絡用語。
- 同一件事不要用不同日期；同一人的年齡不要跳。
- 不要讓角色知道他們不該知道的事。
"""

OUTLINE = """# {title} 章節概要

> 與《故事聖經》搭配使用。每寫完一回，補上「實際結尾」與「下一回接點」，供後續章節銜接。

| 單元 | 檔名 | 標題 | 字數 | 一句話概要 | 結尾接點 |
|---|---|---|---|---|---|
| 楔子 | 00_楔子.md |  |  |  |  |
| 第一回 | 01_第一回.md |  |  |  |  |
| … |  |  |  |  |  |
| 尾聲 | {last}_尾聲.md |  |  |  |  |
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--chapters", type=int, default=24)
    ap.add_argument("--style", default="金庸說書體")
    ap.add_argument("--out", default="")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    title = args.title.strip() or "無題"
    if args.out:
        root = Path(args.out)
    else:
        slug = re.sub(r'[\\/:*?"<>|\s]+', "-", (title if title != "無題" else args.theme)).strip("-")[:26]
        root = Path("projects") / f"{slug or 'novel'}-{datetime.now():%Y%m%d-%H%M%S}"
    if (root / "project.json").exists() and not args.force:
        raise SystemExit(f"already exists: {root} (use --force to overwrite)")
    root.mkdir(parents=True, exist_ok=True)
    for d in ("小說", "有聲書", "故事"):
        (root / d).mkdir(exist_ok=True)

    cfg = {
        "book_title": title,
        "theme": args.theme,
        "style": args.style,
        "language": "zh-Hant",
        "chapter_count": args.chapters,
        "created": datetime.now().isoformat(timespec="seconds"),
        "voices": VOICES,
        "characters": {},
    }
    (root / "project.json").write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    last = f"{args.chapters + 1:02d}"
    (root / "故事" / "聖經.md").write_text(
        BIBLE.format(title=title), encoding="utf-8"
    )
    (root / "故事" / "章節概要.md").write_text(
        OUTLINE.format(title=title, last=last), encoding="utf-8"
    )
    (root / "故事" / "寫作進度.md").write_text(
        "# 寫作進度\n\n- [ ] 故事聖經\n- [ ] 章回大綱\n- [ ] 楔子\n- [ ] 正文\n- [ ] 尾聲\n- [ ] 全書彙編\n- [ ] 角色標註\n- [ ] 多角色配音\n- [ ] 同步歌詞\n- [ ] 索引與歌詞播放器\n- [ ] 驗證\n",
        encoding="utf-8",
    )
    print(root.resolve())


if __name__ == "__main__":
    main()
