import json
import re
from pathlib import Path

AUD = Path(__file__).resolve().parent
ROOT = AUD.parent


def parse_lrc(path: Path):
    title = ""
    lines = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\[ti:(.*)\]$", raw)
        if m:
            title = m.group(1)
            continue
        m = re.match(r"^\[(\d+):(\d+\.\d+)\](.*)$", raw)
        if m:
            t = int(m.group(1)) * 60 + float(m.group(2))
            lines.append([round(t, 2), m.group(3)])
    return title, lines


chapters = []
for ch in sorted((ROOT / "鏡廳").glob("*.md")):
    if not ch.stem.split("_", 1)[0].isdigit():
        continue
    no = int(ch.stem.split("_", 1)[0])
    name = ch.stem.split("_", 1)[1]
    mp3 = AUD / f"{name}_多聲版.mp3"
    lrc = AUD / f"{name}_多聲版.lrc"
    if not mp3.exists() or not lrc.exists():
        continue
    title, lines = parse_lrc(lrc)
    chapters.append({
        "no": f"{no:02d}",
        "name": name,
        "title": title,
        "mp3": mp3.name,
        "lrc": lrc.name,
        "lines": lines,
    })

data = json.dumps(chapters, ensure_ascii=False, separators=(",", ":"))
data = data.replace("<", "\\u003c").replace(">", "\\u003e")

html = """<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>鏡廳 有聲書 · 同步歌詞</title>
<style>
:root{--gold:#d4af37;--paper:#e8dcc4;--dim:#9a8f7a;--bg:#12100d;--panel:#1c1812;--line:#3a3226}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--paper);font-family:"Noto Serif TC","PMingLiU",serif;margin:0;padding:24px}
.wrap{max-width:860px;margin:0 auto}
h1{color:var(--gold);font-size:1.9em;letter-spacing:.18em;margin:0 0 6px}
.sub{color:var(--dim);font-size:.95em;margin-bottom:18px}
.controls{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:14px}
select{background:var(--panel);color:var(--paper);border:1px solid var(--line);padding:8px 10px;font:inherit;max-width:100%}
audio{width:100%;height:40px;filter:sepia(.25) saturate(.8)}
.meta{color:var(--dim);font-size:.9em;margin:10px 0 4px;display:flex;justify-content:space-between;gap:12px}
#lyrics{height:58vh;overflow-y:auto;padding:16px 18px;border:1px solid var(--line);background:linear-gradient(#15120e,#100e0b);scroll-behavior:smooth}
.line{padding:7px 10px;color:#8f846f;font-size:1.12em;line-height:1.65;border-left:2px solid transparent;cursor:pointer;transition:color .18s,background .18s,border-color .18s}
.line:hover{color:var(--paper);background:#1d1913}
.line.active{color:#fff6dd;background:#241f17;border-left-color:var(--gold);text-shadow:0 0 12px rgba(212,175,55,.18)}
.line .sp{color:var(--gold);font-size:.9em;margin-right:.2em}
.foot{color:#6f6554;font-size:.82em;margin-top:12px;line-height:1.7}
a{color:var(--gold);text-decoration:none}
</style></head><body>
<div class="wrap">
<h1>鏡廳 · 同步歌詞</h1>
<div class="sub">選一回，按播放；字幕會跟著聲音走。每回 MP3 也內嵌了 SYLT 歌詞，同名 .lrc 可給其他播放器讀取。</div>
<div class="controls">
<select id="sel"></select>
<a id="dl" href="#" download>下載本回 LRC</a>
</div>
<audio id="audio" controls preload="metadata"></audio>
<div class="meta"><span id="title"></span><span id="clock"></span></div>
<div id="lyrics"></div>
<div class="foot">點字幕可跳到該句。支援鍵盤：空白鍵播放／暫停，左右鍵前後五秒。</div>
</div>
<script>
const DATA = __DATA__;
const sel = document.getElementById('sel');
const audio = document.getElementById('audio');
const box = document.getElementById('lyrics');
const titleEl = document.getElementById('title');
const clock = document.getElementById('clock');
const dl = document.getElementById('dl');
let cur = null, times = [], active = -1;

for (const ch of DATA) {
  const o = document.createElement('option');
  o.value = ch.no;
  o.textContent = ch.no + '　' + ch.title;
  sel.appendChild(o);
}

function fmt(t) {
  if (!isFinite(t)) return '0:00';
  const m = Math.floor(t / 60), s = Math.floor(t % 60);
  return m + ':' + String(s).padStart(2, '0');
}

function load(no, push) {
  const ch = DATA.find(x => x.no === no) || DATA[0];
  if (!ch) return;
  cur = ch;
  sel.value = ch.no;
  if (push !== false) { try { history.replaceState(null, '', '#' + ch.no); } catch (e) {} }
  audio.src = ch.mp3;
  titleEl.textContent = ch.no + '　' + ch.title;
  dl.href = ch.lrc;
  dl.setAttribute('download', ch.lrc);
  box.innerHTML = '';
  times = [];
  active = -1;
  for (const [t, text] of ch.lines) {
    const d = document.createElement('div');
    d.className = 'line';
    d.dataset.t = t;
    const m = text.match(/^([^：]{1,6})：(.*)$/);
    if (m) {
      const s = document.createElement('span');
      s.className = 'sp';
      s.textContent = m[1] + '：';
      d.appendChild(s);
      d.appendChild(document.createTextNode(m[2]));
    } else {
      d.textContent = text;
    }
    d.onclick = () => { audio.currentTime = t; audio.play(); };
    box.appendChild(d);
    times.push(t);
  }
  audio.load();
}

sel.onchange = () => load(sel.value);
audio.onloadedmetadata = () => { clock.textContent = '0:00 / ' + fmt(audio.duration); };
audio.ontimeupdate = () => {
  clock.textContent = fmt(audio.currentTime) + ' / ' + fmt(audio.duration);
  if (!times.length) return;
  let lo = 0, hi = times.length;
  while (lo < hi) { const mid = (lo + hi) >> 1; if (times[mid] <= audio.currentTime + 0.05) lo = mid + 1; else hi = mid; }
  const idx = Math.max(0, lo - 1);
  if (idx !== active) {
    const old = box.querySelector('.line.active');
    if (old) old.classList.remove('active');
    const el = box.children[idx];
    if (el) { el.classList.add('active'); el.scrollIntoView({block:'center', behavior:'smooth'}); }
    active = idx;
  }
};
document.addEventListener('keydown', e => {
  if (e.target.tagName === 'SELECT') return;
  if (e.code === 'Space') { e.preventDefault(); audio.paused ? audio.play() : audio.pause(); }
  if (e.code === 'ArrowLeft') { e.preventDefault(); audio.currentTime = Math.max(0, audio.currentTime - 5); }
  if (e.code === 'ArrowRight') { e.preventDefault(); audio.currentTime = Math.min(audio.duration || 0, audio.currentTime + 5); }
});
const fromHash = location.hash.replace('#', '');
load(DATA.some(x => x.no === fromHash) ? fromHash : (DATA[0] && DATA[0].no));
</script>
</body></html>
"""

html = html.replace("__DATA__", data)
(AUD / "lyrics.html").write_text(html, encoding="utf-8")
print("lyrics.html", len(chapters), "chapters", len(html), "bytes")
