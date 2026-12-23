from pathlib import Path
import html
import json
import re

from mutagen.mp3 import MP3

ROOT = Path(__file__).resolve().parent.parent
AUDIO = ROOT / "audio"


def fmt(sec):
    sec = int(sec)
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def split_title(title):
    for sep in (" — ", " - "):
        if sep in title:
            return title.split(sep, 1)
    return title, ""


def main():
    multi = json.loads((AUDIO / "chapters_multi.json").read_text(encoding="utf-8"))
    single = json.loads((AUDIO / "chapters_single.json").read_text(encoding="utf-8"))
    by_num = {x["num"]: x for x in single}
    combined_multi = AUDIO / "The_Mirror_Hall_EN_MultiVoice.mp3"
    combined_single = AUDIO / "The_Mirror_Hall_EN.mp3"
    total_multi = MP3(combined_multi).info.length if combined_multi.exists() else sum(x["duration"] for x in multi)
    total_single = MP3(combined_single).info.length if combined_single.exists() else sum(x["duration"] for x in single)

    cards = []
    for m in multi:
        s = by_num[m["num"]]
        label, sub = split_title(m["title"])
        cards.append(f"""
    <article class="chapter">
      <div class="chapter-head">
        <div>
          <div class="num">{html.escape(label)}</div>
          <h2>{html.escape(sub)}</h2>
        </div>
        <div class="dur">{fmt(m['duration'])}</div>
      </div>
      <audio controls preload="metadata" src="{m['audio']}"></audio>
      <div class="links">
        <a href="chapters/{m['stem']}.md">Read</a>
        <a href="{m['lrc']}">LRC · full cast</a>
        <a href="{m['srt']}">SRT · full cast</a>
        <a href="{m['audio']}">MP3 · full cast</a>
        <a href="{s['audio']}">MP3 · single narrator</a>
        <a href="{s['lrc']}">LRC · single</a>
        <a href="{s['srt']}">SRT · single</a>
      </div>
    </article>""")

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Mirror Hall — English Edition</title>
<style>
  :root {{
    --ink: #17130f; --paper: #f4efe6; --gold: #b08a3e; --gold-soft: #d8c08a;
    --muted: #6f6457; --line: rgba(176, 138, 62, .28); --card: rgba(255, 252, 246, .78);
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; color: var(--ink);
    background:
      radial-gradient(1200px 600px at 15% -10%, rgba(216, 192, 138, .22), transparent 60%),
      radial-gradient(900px 500px at 100% 0%, rgba(176, 138, 62, .10), transparent 55%),
      var(--paper);
    font-family: Georgia, "Times New Roman", serif; line-height: 1.65;
  }}
  .wrap {{ max-width: 980px; margin: 0 auto; padding: 64px 24px 80px; }}
  header {{ border-bottom: 1px solid var(--line); padding-bottom: 34px; margin-bottom: 34px; }}
  .eyebrow {{ font: 600 12px/1.2 ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; letter-spacing: .18em; text-transform: uppercase; color: var(--gold); margin-bottom: 16px; }}
  h1 {{ font-size: clamp(42px, 7vw, 76px); line-height: .98; margin: 0 0 14px; font-weight: 500; letter-spacing: -.03em; }}
  .subtitle {{ font-size: clamp(18px, 2.4vw, 24px); color: var(--muted); font-style: italic; margin: 0; }}
  .meta {{ margin-top: 22px; font: 14px/1.5 ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; color: var(--muted); }}
  .meta span {{ display: inline-block; margin-right: 18px; }}
  .intro {{ font-size: 18px; max-width: 760px; margin: 0 0 34px; }}
  .notice {{ border-left: 3px solid var(--gold); background: rgba(176, 138, 62, .07); padding: 16px 20px; margin: 0 0 38px; font-size: 15.5px; color: #443a2e; }}
  .grid {{ display: grid; gap: 18px; }}
  .chapter {{ background: var(--card); border: 1px solid var(--line); border-radius: 16px; padding: 24px 24px 20px; box-shadow: 0 18px 50px rgba(40, 30, 16, .06); }}
  .chapter-head {{ display: flex; gap: 18px; align-items: baseline; justify-content: space-between; flex-wrap: wrap; }}
  .num {{ font: 600 12px/1.2 ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; letter-spacing: .16em; text-transform: uppercase; color: var(--gold); white-space: nowrap; }}
  h2 {{ font-size: clamp(22px, 3vw, 30px); line-height: 1.15; margin: 6px 0 4px; font-weight: 500; }}
  .dur {{ font: 13px/1.4 ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; color: var(--muted); }}
  audio {{ width: 100%; margin: 18px 0 12px; }}
  .links {{ display: flex; flex-wrap: wrap; gap: 8px 16px; font: 13px/1.4 ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; }}
  a {{ color: #7a5a1f; text-decoration: none; border-bottom: 1px solid rgba(122, 90, 31, .3); }}
  a:hover {{ border-bottom-color: #7a5a1f; }}
  .footer {{ margin-top: 44px; padding-top: 24px; border-top: 1px solid var(--line); color: var(--muted); font: 13px/1.6 ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; }}
  .footer strong {{ color: var(--ink); font-weight: 600; }}
  @media (max-width: 560px) {{ .wrap {{ padding: 40px 16px 56px; }} .chapter {{ padding: 20px 18px 16px; }} }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="eyebrow">English Edition · Complete</div>
    <h1>The Mirror Hall</h1>
    <p class="subtitle">A Novel of Names and Power</p>
    <div class="meta">
      <span>Prologue, 56 chapters, epilogue</span>
      <span>{fmt(total_multi)} full cast</span>
      <span>{fmt(total_single)} single narrator</span>
    </div>
  </header>

  <p class="intro">A New York builder's son learns that a name can borrow money, open doors, and erase a page from a ledger. The complete English edition follows the Trask family from a Queens construction site to the White House, and back to the golden lobby where the story began.</p>

  <div class="notice"><strong>Two mixes.</strong> The full-cast edition is the primary audiobook: Andrew narrates, with separate voices for Donald, Old Man Trask, Mary, the bankers, the family, and the political cast. The single-narrator alternate is preserved below and on every chapter card. The Chinese edition remains complete and untouched.</div>

  <article class="chapter" style="border-color: rgba(176,138,62,.6); margin-bottom: 18px;">
    <div class="chapter-head">
      <div>
        <div class="num">Complete Edition · Full Cast</div>
        <h2>Prologue through Epilogue</h2>
      </div>
      <div class="dur">{fmt(total_multi)}</div>
    </div>
    <audio controls preload="metadata" src="audio/The_Mirror_Hall_EN_MultiVoice.mp3"></audio>
    <div class="links">
      <a href="audio/The_Mirror_Hall_EN_MultiVoice.mp3">MP3</a>
      <a href="audio/The_Mirror_Hall_EN_MultiVoice.lrc">LRC</a>
      <a href="audio/The_Mirror_Hall_EN_MultiVoice.srt">SRT</a>
      <a href="The_Mirror_Hall_EN.md">Read the complete book</a>
    </div>
  </article>

  <article class="chapter" style="margin-bottom: 28px;">
    <div class="chapter-head">
      <div>
        <div class="num">Complete Edition · Single Narrator</div>
        <h2>Prologue through Epilogue</h2>
      </div>
      <div class="dur">{fmt(total_single)}</div>
    </div>
    <audio controls preload="metadata" src="audio/The_Mirror_Hall_EN.mp3"></audio>
    <div class="links">
      <a href="audio/The_Mirror_Hall_EN.mp3">MP3</a>
      <a href="audio/The_Mirror_Hall_EN.lrc">LRC</a>
      <a href="audio/The_Mirror_Hall_EN.srt">SRT</a>
      <a href="The_Mirror_Hall_EN.md">Read the complete book</a>
    </div>
  </article>

  <p class="meta" style="margin: 0 0 14px;">Chapter-by-chapter full-cast audio. Each card also links to the single-narrator MP3, LRC, and SRT for that chapter.</p>

  <div class="grid">{''.join(cards)}
  </div>

  <div class="footer">
    <p><strong>Reading copy:</strong> <a href="The_Mirror_Hall_EN.md">The_Mirror_Hall_EN.md</a> · <strong>Full-cast playlist:</strong> <a href="playlist.m3u">playlist.m3u</a> · <strong>Single-narrator playlist:</strong> <a href="playlist_single.m3u">playlist_single.m3u</a> · <strong>Style sheet:</strong> <a href="STYLE_SHEET.md">STYLE_SHEET.md</a></p>
    <p><strong>Full cast:</strong> Andrew (narrator) · Guy/Brian (Donald, adult/young) · Christopher (Old Man Trask) · Sonia (Mary) · Roger (Moore, Webb, Milken) · Aria (secretary, Melania, generic female) · Steffan (Old Han, White's office, bankers, officials) · Eric (Freddy, Luke, Arthur) · Jenny (Marianne, Ivanka) · Michelle (Miss Lin, Tiffany, Amy Chen) · Ava (Ivana, Ruth) · Christopher (Old Qian, Senator Roe, Harding) · Brian (young Donald, Eric, Barron) · and the supporting cast.</p>
    <p>Full-cast mix: {fmt(total_multi)}. Single-narrator mix: {fmt(total_single)}. Both mixes were assembled from WAV segments before MP3 encoding so subtitle timing does not drift. The Chinese edition remains the source text and is preserved separately.</p>
  </div>
</div>
</body>
</html>
"""
    (ROOT / "index.html").write_text(page, encoding="utf-8", newline="\n")
    (ROOT / "playlist.m3u").write_text(
        "#EXTM3U\n" + "\n".join(m["audio"] for m in multi) + "\n", encoding="utf-8", newline="\n"
    )
    (ROOT / "playlist_single.m3u").write_text(
        "#EXTM3U\n" + "\n".join(s["audio"] for s in single) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"wrote index.html, {len(multi)} chapter cards")


if __name__ == "__main__":
    main()
