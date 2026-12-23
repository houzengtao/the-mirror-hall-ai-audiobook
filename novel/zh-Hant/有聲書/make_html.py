from pathlib import Path
from mutagen.mp3 import MP3
from opencc import OpenCC
import html

cc = OpenCC("s2t")
root = Path("鏡廳")
aud = Path("有聲書")

rows = []
total = 0
for ch in sorted(root.glob("*.md")):
    if not ch.stem.split("_", 1)[0].isdigit():
        continue
    no = int(ch.stem.split("_", 1)[0])
    name = ch.stem.split("_", 1)[1]
    p = aud / f"{name}_多聲版.mp3"
    if not p.exists():
        continue
    a = MP3(p)
    total += a.info.length
    title = str(a.tags.get("TIT2", name)) if a.tags else name
    title = cc.convert(title).replace("（多聲版）", "").replace("籤", "簽")
    mm, ss = int(a.info.length // 60), int(a.info.length % 60)
    rows.append((no, html.escape(title), f"{mm}:{ss:02d}", html.escape(p.name)))

h = """<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>鏡廳 有聲書</title>
<style>
body{background:#12100d;color:#e8dcc4;font-family:"Noto Serif TC","PMingLiU",serif;margin:0;padding:32px}
h1{color:#d4af37;font-size:2.4em;letter-spacing:.2em;margin:0 0 8px}
.sub{color:#9a8f7a;margin-bottom:28px}
table{border-collapse:collapse;width:100%;max-width:1100px}
th,td{border-bottom:1px solid #3a3226;padding:10px 12px;text-align:left;vertical-align:middle}
th{color:#d4af37;font-weight:normal;letter-spacing:.1em}
tr:hover{background:#1c1812}
audio{height:32px;width:260px}
.no{color:#8a7a55;width:48px}
.len{color:#9a8f7a;width:70px;white-space:nowrap}
.lyr{width:56px;text-align:center;white-space:nowrap}
a{color:#d4af37;text-decoration:none}
a:hover{text-decoration:underline}
.note{color:#9a8f7a;font-size:.92em;margin:-16px 0 24px;line-height:1.7}
.note a{color:#d4af37}
</style></head><body>
<h1>鏡廳</h1>
<div class="sub">一部關於名字的江湖演義　·　有聲書 58 單元　·　總長 TOTAL</div>
<div class="note">每回 MP3 均已內嵌同步歌詞（SYLT），同名 .lrc 可給播放器讀取。按「詞」可開啟<a href="lyrics.html">同步歌詞播放器</a>，字幕會跟著聲音走。</div>
<table><tr><th class="no">回</th><th>回目</th><th class="len">時長</th><th>播放</th><th class="lyr">歌詞</th></tr>
""".replace("TOTAL", f"{int(total // 3600)} 小時 {int(total % 3600 // 60)} 分")

for no, title, length, name in rows:
    h += (
        f'<tr><td class="no">{no:02d}</td><td>{title}</td>'
        f'<td class="len">{length}</td>'
        f'<td><audio controls preload="none" src="{name}"></audio></td>'
        f'<td class="lyr"><a href="lyrics.html#{no:02d}">詞</a></td></tr>\n'
    )
h += "</table></body></html>\n"
(aud / "index.html").write_text(h, encoding="utf-8")
print("index.html", len(rows), "rows")
