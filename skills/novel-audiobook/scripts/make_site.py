import argparse
import html
import json
import re
from pathlib import Path

from mutagen.mp3 import MP3

from common import book_title, chapter_files, chapter_no_name, load_project


def parse_lrc(path: Path):
    title, lines = "", []
    for raw in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\[ti:(.*)\]$", raw)
        if m:
            title = m.group(1)
            continue
        m = re.match(r"^\[(\d+):(\d+\.\d+)\](.*)$", raw)
        if m:
            lines.append([round(int(m.group(1)) * 60 + float(m.group(2)), 2), m.group(3)])
    return title, lines


def fmt_len(sec: float):
    mm, ss = int(sec // 60), int(sec % 60)
    return f"{mm}:{ss:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    args = ap.parse_args()
    cfg = load_project(args.project)
    root = Path(cfg["_root"])
    aud = root / "有聲書"
    title = book_title(cfg)

    rows = []
    data = []
    total = 0.0
    for ch in chapter_files(root):
        no, _ = chapter_no_name(ch)
        if no is None:
            continue
        mp3 = aud / f"{ch.stem}_多聲版.mp3"
        lrc = aud / f"{ch.stem}_多聲版.lrc"
        if not mp3.exists():
            continue
        dur = MP3(mp3).info.length
        total += dur
        if lrc.exists():
            t, lines = parse_lrc(lrc)
        else:
            t, lines = ch.stem, []
        t = t or ch.stem
        rows.append((no, t, fmt_len(dur), mp3.name, bool(lrc)))
        data.append({"no": f"{no:02d}", "title": t, "mp3": mp3.name,
                     "lrc": lrc.name if lrc.exists() else "", "lines": lines})

    data_json = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    data_json = data_json.replace("<", "\\u003c").replace(">", "\\u003e")

    index = f"""<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} 有聲書</title>
<style>
body{{background:#12100d;color:#e8dcc4;font-family:"Noto Serif TC","PMingLiU",serif;margin:0;padding:32px}}
h1{{color:#d4af37;font-size:2.2em;letter-spacing:.18em;margin:0 0 8px}}
.sub{{color:#9a8f7a;margin-bottom:12px}}
.note{{color:#9a8f7a;font-size:.92em;margin:0 0 22px;line-height:1.7}}
table{{border-collapse:collapse;width:100%;max-width:1100px}}
th,td{{border-bottom:1px solid #3a3226;padding:10px 12px;text-align:left;vertical-align:middle}}
th{{color:#d4af37;font-weight:normal;letter-spacing:.1em}}
tr:hover{{background:#1c1812}}
audio{{height:32px;width:260px}}
.no{{color:#8a7a55;width:48px}}.len{{color:#9a8f7a;width:70px;white-space:nowrap}}
.lyr{{width:56px;text-align:center}}a{{color:#d4af37;text-decoration:none}}a:hover{{text-decoration:underline}}
</style></head><body>
<h1>{html.escape(title)}</h1>
<div class="sub">多角色有聲書　·　{len(rows)} 單元　·　總長 {int(total//3600)} 小時 {int(total%3600//60)} 分</div>
<div class="note">每回 MP3 均內嵌同步歌詞（SYLT），同名 .lrc 可給播放器讀取。按「詞」開啟<a href="lyrics.html">同步歌詞播放器</a>。</div>
<table><tr><th class="no">回</th><th>回目</th><th class="len">時長</th><th>播放</th><th class="lyr">歌詞</th></tr>
"""
    for no, t, length, name, has_lrc in rows:
        link = f'<a href="lyrics.html#{no:02d}">詞</a>' if has_lrc else "—"
        index += (f'<tr><td class="no">{no:02d}</td><td>{html.escape(t)}</td>'
                  f'<td class="len">{length}</td><td><audio controls preload="none" src="{html.escape(name)}"></audio></td>'
                  f'<td class="lyr">{link}</td></tr>\n')
    index += "</table></body></html>\n"
    (aud / "index.html").write_text(index, encoding="utf-8")

    player = f"""<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} · 同步歌詞</title>
<style>
:root{{--gold:#d4af37;--paper:#e8dcc4;--dim:#9a8f7a;--bg:#12100d;--panel:#1c1812;--line:#3a3226}}
*{{box-sizing:border-box}}body{{background:var(--bg);color:var(--paper);font-family:"Noto Serif TC","PMingLiU",serif;margin:0;padding:24px}}
.wrap{{max-width:860px;margin:0 auto}}h1{{color:var(--gold);font-size:1.9em;letter-spacing:.18em;margin:0 0 6px}}
.sub{{color:var(--dim);font-size:.95em;margin-bottom:18px}}
.controls{{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:14px}}
select{{background:var(--panel);color:var(--paper);border:1px solid var(--line);padding:8px 10px;font:inherit;max-width:100%}}
audio{{width:100%;height:40px;filter:sepia(.25) saturate(.8)}}
.meta{{color:var(--dim);font-size:.9em;margin:10px 0 4px;display:flex;justify-content:space-between;gap:12px}}
#lyrics{{height:58vh;overflow-y:auto;padding:16px 18px;border:1px solid var(--line);background:linear-gradient(#15120e,#100e0b);scroll-behavior:smooth}}
.line{{padding:7px 10px;color:#8f846f;font-size:1.12em;line-height:1.65;border-left:2px solid transparent;cursor:pointer;transition:color .18s,background .18s,border-color .18s}}
.line:hover{{color:var(--paper);background:#1d1913}}.line.active{{color:#fff6dd;background:#241f17;border-left-color:var(--gold)}}
.line .sp{{color:var(--gold);font-size:.9em;margin-right:.2em}}
.foot{{color:#6f6554;font-size:.82em;margin-top:12px;line-height:1.7}}a{{color:var(--gold);text-decoration:none}}
</style></head><body><div class="wrap">
<h1>{html.escape(title)} · 同步歌詞</h1>
<div class="sub">選一回，按播放；字幕會跟著聲音走。</div>
<div class="controls"><select id="sel"></select><a id="dl" href="#" download>下載本回 LRC</a></div>
<audio id="audio" controls preload="metadata"></audio>
<div class="meta"><span id="title"></span><span id="clock"></span></div>
<div id="lyrics"></div>
<div class="foot">點字幕可跳到該句。空白鍵播放／暫停，左右鍵前後五秒。</div>
</div><script>
const DATA = {data_json};
const sel=document.getElementById('sel'),audio=document.getElementById('audio'),box=document.getElementById('lyrics');
const titleEl=document.getElementById('title'),clock=document.getElementById('clock'),dl=document.getElementById('dl');
let times=[],active=-1;
for(const ch of DATA){{const o=document.createElement('option');o.value=ch.no;o.textContent=ch.no+'　'+ch.title;sel.appendChild(o);}}
function fmt(t){{if(!isFinite(t))return '0:00';const m=Math.floor(t/60),s=Math.floor(t%60);return m+':'+String(s).padStart(2,'0');}}
function load(no,push){{const ch=DATA.find(x=>x.no===no)||DATA[0];if(!ch)return;sel.value=ch.no;if(push!==false){{try{{history.replaceState(null,'','#'+ch.no);}}catch(e){{}}}}
audio.src=ch.mp3;titleEl.textContent=ch.no+'　'+ch.title;dl.href=ch.lrc;dl.setAttribute('download',ch.lrc);box.innerHTML='';times=[];active=-1;
for(const [t,text] of ch.lines){{const d=document.createElement('div');d.className='line';const m=text.match(/^([^：]{{1,8}})：(.*)$/);
if(m){{const s=document.createElement('span');s.className='sp';s.textContent=m[1]+'：';d.appendChild(s);d.appendChild(document.createTextNode(m[2]));}}else{{d.textContent=text;}}
d.onclick=()=>{{audio.currentTime=t;audio.play();}};box.appendChild(d);times.push(t);}}
audio.load();}}
sel.onchange=()=>load(sel.value);audio.onloadedmetadata=()=>{{clock.textContent='0:00 / '+fmt(audio.duration);}};
audio.ontimeupdate=()=>{{clock.textContent=fmt(audio.currentTime)+' / '+fmt(audio.duration);if(!times.length)return;
let lo=0,hi=times.length;while(lo<hi){{const mid=(lo+hi)>>1;if(times[mid]<=audio.currentTime+0.05)lo=mid+1;else hi=mid;}}
const idx=Math.max(0,lo-1);if(idx!==active){{const old=box.querySelector('.line.active');if(old)old.classList.remove('active');const el=box.children[idx];
if(el){{el.classList.add('active');el.scrollIntoView({{block:'center',behavior:'smooth'}});}}active=idx;}}}};
document.addEventListener('keydown',e=>{{if(e.target.tagName==='SELECT')return;
if(e.code==='Space'){{e.preventDefault();audio.paused?audio.play():audio.pause();}}
if(e.code==='ArrowLeft'){{e.preventDefault();audio.currentTime=Math.max(0,audio.currentTime-5);}}
if(e.code==='ArrowRight'){{e.preventDefault();audio.currentTime=Math.min(audio.duration||0,audio.currentTime+5);}}}});
const h=location.hash.replace('#','');load(DATA.some(x=>x.no===h)?h:(DATA[0]&&DATA[0].no));
</script></body></html>"""
    (aud / "lyrics.html").write_text(player, encoding="utf-8")
    print(f"index.html + lyrics.html: {len(rows)} chapters, {total/3600:.1f} h")


if __name__ == "__main__":
    main()
