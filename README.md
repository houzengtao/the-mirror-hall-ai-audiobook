# The Mirror Hall / 鏡廳 — AI Novel, Audiobook & Chapter-Video Pipeline

**English** | [繁體中文](#繁體中文)

A public case study of **The Mirror Hall: A Novel of Names and Power**, written by **Tom Hou（侯增濤）**. It shows the working pipeline behind the book: Chinese source → speaker annotation → multi-voice TTS → LRC subtitles → chapter art → 1080×1920 chapter videos; then the English re-creation, a full-cast and a single-narrator audiobook, cover art, and the WordPress / YouTube publishing path.

This repository is deliberately **code-first**:

- **Code** — the agent skills and the actual production scripts are the main artifact.
- **Written text** — only the **first two units** of each edition are included.
- **Audio** — only the **first two units** (English single-narrator + full-cast, Chinese multi-voice, with subtitle files).
- **Video** — only the **first two units** of each language. The four full-quality MP4s are attached to the GitHub Release instead of committed, because each is larger than GitHub's 100 MB per-file limit for Git.
- **No credentials** — WordPress app passwords, Google OAuth secrets, tokens, and upload state are not included.

## Links

| What | Where |
|---|---|
| Full English novel (online) | [The Mirror Hall: A Novel of Names and Power — Prologue to Epilogue (Full Novel)](https://blog.hwzngroup.org/humanities/the-mirror-hall-a-novel-of-names-and-power-prologue-to-epilogue-full-novel/) |
| Sample chapter video (YouTube) | [00_Prologue — Six Bankers at the Golden Tower; A Silver Tongue Sends the Creditors Home](https://youtu.be/RvCpEIbyw7Y?si=ZexOnVNE2qrfPcuh) |
| First two units — MP4 release assets | [GitHub Release `v1.0-samples`](https://github.com/houzengtao/the-mirror-hall-ai-audiobook/releases/tag/v1.0-samples) |
| Repository | <https://github.com/houzengtao/the-mirror-hall-ai-audiobook> |

---

## English

### What this case is

The complete editions have **58 units each** — Chinese: 楔子, 56 chapters, 尾聲; English: Prologue, 56 chapters, Epilogue. The full English edition is about **80,000 words**. It was produced as a full-cast audiobook (primary mix, **10:03:33**), a single-narrator alternate (**9:24:16**), and a matching set of chapter covers and chapter videos. The book and selected media are published on WordPress and YouTube.

The source texts and most of the generated media stay outside this repository so the public case remains cloneable. This repo keeps the parts that are hardest to reconstruct from the outside:

1. **Agent skills** — reusable playbooks + scripts for Chinese/English novel audio, chapter video, and WordPress publishing.
2. **Project code** — the exact English and Chinese production tools used for this book.
3. **Samples** — first two units of text, subtitles, audio, art, and video, so every stage has a concrete input/output example.

### The two sample units

| Unit | Chinese | English |
|---|---|---|
| 00 | 楔子　六銀行夜圍金頂　三寸舌笑退債兵 | Prologue — Six Bankers at the Golden Tower; A Silver Tongue Sends the Creditors Home |
| 01 | 第一回　工地初聞水泥氣　搖籃已種帝王心 | Chapter One — The Smell of Cement; A King in the Cradle |

### Repository map

```text
.
├─ README.md                       # this file (English + Traditional Chinese)
├─ NOTICE.md                       # rights / fiction notice
├─ requirements.txt                # all Python dependencies
│
├─ novel/
│  ├─ en/                          # English edition sample + production tools
│  │  ├─ The_Mirror_Hall_EN_sample.md
│  │  ├─ chapters/                 # 00_prologue.md, 01_chapter_one.md
│  │  ├─ source/                   # 00/01 *.annotated.txt (speaker-coded sources)
│  │  ├─ scripts/                  # script_00/01.txt (single) + multi_00/01.txt (full cast)
│  │  ├─ audio/                    # single-narrator MP3 + LRC + SRT
│  │  │  └─ multi/                 # full-cast MP3 + LRC + SRT
│  │  ├─ covers/                   # book_cover.* + 00/01 chapter covers (PNG + JPG)
│  │  ├─ tools/                    # 53 Python scripts: render, TTS, LRC/SRT, covers, video, verification
│  │  └─ docs/                     # style sheet, translation brief, full-edition handoff
│  │
│  └─ zh-Hant/                     # Chinese source + original audiobook tools
│     ├─ 鏡廳/                     # 00_楔子.md, 01_第一回.md
│     ├─ 鏡廳_楔子與第一回.md
│     └─ 有聲書/                   # 16 Python tools, annotated scripts 00/01, MP3 + LRC, annotation guide
│
├─ skills/                         # generalized agent skills (docs + scripts)
│  ├─ novel-audiobook/             # Chinese novel -> multi-voice audiobook + lyrics player
│  ├─ english-novel-audiobook/     # English novel -> single/full-cast MP3 + LRC/SRT + combined book
│  ├─ novel-chapter-video/         # Chinese MP3 + LRC + cover -> vertical MP4
│  ├─ english-novel-chapter-video/ # English MP3 + LRC + cover -> vertical MP4
│  ├─ wordpress-book-publish/      # Chinese WordPress publisher, Gutenberg nextpage pagination
│  └─ english-wordpress-publish/   # English WordPress publisher, CJK language guard
│
└─ automation/
   └─ youtube/                     # resumable YouTube uploaders, first-two-unit sample CSVs
      ├─ en/
      └─ zh-Hant/
```

### How the pipeline works

- **Annotated source format.** Every line is `speaker_code|text`; optional pause syntax is `speaker_code|0.10|text`; `---` is a scene break. For English, a `TITLE|Chapter ...` line is first. Dialogue lines never carry outer quotation marks: the renderer adds curly quotes for reading and subtitles, while TTS receives bare text.
- **English re-creation.** The English edition is not a literal translation. Titles are rebuilt as English couplets, the family name 唐 becomes **Trask**, and 何掌櫃 becomes **Mr. Ho**. Narration stays on code `n` even in first-person/POV chapters; only spoken dialogue gets the character code. Young Donald uses `d` through age 17 and `D` from 18.
- **Voices.** Edge TTS is used, so there is no TTS API key. The narrator is `en-US-AndrewNeural` at rate `-4%`, pitch `+0Hz`. Full-cast main voices include `en-US-GuyNeural` (adult Donald), `en-US-BrianNeural` pitched up (young Donald), `en-US-ChristopherNeural` (Old Man Trask), `en-GB-SoniaNeural` (Mary), `en-US-RogerNeural` (Moore), and `en-US-SteffanNeural` (Mr. Ho). The complete voice table is in [`novel/en/docs/STYLE_SHEET.md`](novel/en/docs/STYLE_SHEET.md).
- **Drift-free audio assembly.** TTS returns MP3 segments, but the English builders first decode every segment to WAV, concatenate the WAVs with exact gaps, and encode each chapter MP3 once. That prevents MP3 encoder padding from accumulating and pushing LRC/SRT subtitles off the voice. The single-narrator and full-cast mixes use the same annotation/timing model.
- **Subtitles and tags.** `make_lrc_en.py` / `make_lrc.py` produce LRC and SRT with monotonic timings; MP3 files carry ID3 tags and embedded lyrics (`SYLT`/`USLT`). Chinese subtitles use line-length rules for Han characters; English uses measured font widths.
- **Chapter art.** Covers are 1600×2400 PNG/JPG. The full-book cover (`book_cover.*`) is a dark cement-and-gold corridor with a distant figure and a foreground brick; chapter 01 keeps its hand-made cover (`tools/make_cover_01.py`), the rest are generated by `tools/make_covers.py`.
- **Chapter videos.** 1080×1920 at 25 fps, H.264/AAC. The cover is centered, a 256-band log-frequency waveform is driven by per-frame FFT in real time, and subtitles sit 30 px below it, wrapped against real text width or Chinese line rules depending on language. The English video script is `tools/make_chapter_video_en.py`.
- **Publishing.** WordPress uses one post per book with Gutenberg `<!-- wp:nextpage -->` / `<!--nextpage-->` pagination. Chinese targets the Humanities-CN category (`10`); English targets Humanities (`6`) and rejects CJK-heavy manuscripts. The uploaders are in `skills/wordpress-*-publish/scripts/`. The YouTube uploaders use the Data API with resumable progress state; only their first-two-unit CSVs are mirrored here.

### What is included vs. not included

**Included**

- `skills/` — all six skills, with their scripts and references (65 files, portable paths, no credentials).
- `novel/en/tools/` — 53 Python scripts: renderer, audio builders, subtitle builders, cover generators, book/site builders, audits and verification.
- `novel/zh-Hant/有聲書/` — 16 original Chinese production scripts, annotation guide, scripts for units 00/01, and the two finished MP3/LRC tracks.
- English sample: text, annotated sources, both script modes, both audio mixes (MP3 + LRC + SRT), first two chapter covers + full-book cover, and the four corresponding MP4s in the Release.
- WordPress and YouTube upload code, with first-two-unit inputs.
- Bilingual README, dependency list, rights notice, and original design docs in `novel/en/docs/`.

**Not included**

- The other 56 units of either edition (full text is linked above).
- The full combined audiobooks (`The_Mirror_Hall_EN_MultiVoice.mp3`, `The_Mirror_Hall_EN.mp3`), the full cover contact sheet and manifest, the complete reading site `index.html`, full playlists, or the other 56 chapter videos.
- Credentials (`client_secrets.json`, `token.json`, WordPress app passwords, upload state) and font files.
- The long-form `summary_*.json` / full 58-row upload tables.

### Quick start

Requires Python 3.10+ and network access for Edge TTS. The original build ran on Windows; other operating systems may need to adjust a few Windows font paths.

```bash
python -m pip install -r requirements.txt
```

**Rebuild the English sample (from the annotated sources)**

```bash
cd novel/en
python -X utf8 tools/render_all.py
python -X utf8 tools/build_all_audio.py --mode both
python -X utf8 tools/make_book_cover.py
python -X utf8 tools/make_cover_01.py
python -X utf8 tools/make_covers.py --only 00
```

**Render the English chapter videos**

The video script needs Georgia fonts in `<work>/fonts/`:

```bash
mkdir _video_work\fonts
copy C:\Windows\Fonts\georgia.ttf  _video_work\fonts\
copy C:\Windows\Fonts\georgiaz.ttf _video_work\fonts\
python -X utf8 tools/make_chapter_video_en.py ^
  --audio-dir audio/multi --covers covers --out video --work _video_work ^
  --chapters 00,01
```

**Rebuild the Chinese sample**

The Chinese tools keep the original `鏡廳/` + `有聲書/` layout. The finished LRCs are included; regenerating Chinese LRC timing from scratch would need the original timing intermediates.

```bash
cd novel/zh-Hant/有聲書
python -X utf8 make_multivoice.py script_00_simp.txt 楔子_多聲版.mp3
python -X utf8 make_multivoice.py script_01_simp.txt 第一回_多聲版.mp3
python -X utf8 make_index.py
```

Chinese chapter video (needs `simhei.ttf` in `_video_work/fonts/`):

```bash
python -X utf8 make_chapter_video.py --audio-dir . --out 視頻 --work _video_work --chapters 00,01
```

> The repo only has the first two units, so these commands rebuild samples. To build all 58 units, restore the complete `source/` / `鏡廳/` chapters in the same layout and rerun; the scripts discover units from the directory.

**WordPress and YouTube**

```bash
# Credentials come from environment variables only.
# WP_URL / WP_USER / WP_APP_PASSWORD
python -X utf8 skills/wordpress-book-publish/scripts/publish_book.py --root novel/zh-Hant/鏡廳 --title "鏡廳" --category 10 --status draft --dry-run
python -X utf8 skills/english-wordpress-publish/scripts/publish_book.py --root novel/en/chapters --title "The Mirror Hall" --category 6 --status draft --dry-run

# YouTube: put the Release MP4s under media/video/en and media/video/zh-Hant,
# copy client_secrets.json.example to client_secrets.json with your own OAuth client, then:
python -X utf8 automation/youtube/en/upload_all.py --check
python -X utf8 automation/youtube/en/upload_all.py
```

The sample CSV has only the first two rows; the full edition's 58-row CSVs and upload state are intentionally not mirrored. See [`automation/youtube/README.md`](automation/youtube/README.md).

### Verification and provenance

The full edition's verification record — 58 units, full-cast and single-narrator combined lengths, subtitle line/block counts, cover counts, MP3 decode, and no-CJK checks — is in [`novel/en/docs/_HANDOFF_EN.md`](novel/en/docs/_HANDOFF_EN.md). The Chinese annotation rules that the original build followed are in [`novel/zh-Hant/有聲書/ANNOTATION_GUIDE.md`](novel/zh-Hant/有聲書/ANNOTATION_GUIDE.md), and the English translation/annotation brief is in [`novel/en/docs/TRANSLATION_BRIEF.md`](novel/en/docs/TRANSLATION_BRIEF.md).

This is a showcase repository, not a packaged release of the full book. Some original scripts retain Chinese comments and Windows-oriented assumptions; they are the real working code. See [`NOTICE.md`](NOTICE.md) for rights and the fiction notice.

---

<a id="繁體中文"></a>

## 繁體中文

### 這個案例是什麼

《鏡廳》完整版中英文各有 **58 個單元**：中文為楔子、56 回正文、尾聲；英文為 Prologue、56 章、Epilogue。英文版約 **80,000 字**，已完成全角色有聲書（主版本，全書 **10:03:33**）、單旁白替代版（全書 **9:24:16**），以及各章封面、LRC／SRT 字幕、1080×1920 直式章節影片，並走過 WordPress 自動分頁發布與 YouTube 上傳流程。

完整稿與大部分生成媒體不會全部放進倉庫，讓這個公開案例可以快速 clone。這裡保留的是最難從成品反推的部分：

1. **Agent skills**：中英文小說有聲書、章節影片、WordPress 發布的可重用流程與腳本。
2. **專案程式碼**：這本書實際使用的英文與中文製作工具。
3. **樣本**：中英文前兩個單元的正文、標註稿、字幕、音檔、封面與影片，讓每個階段都有具體的輸入／輸出例子。

### 收錄的兩個樣本單元

| 單元 | 中文 | 英文 |
|---|---|---|
| 00 | 楔子　六銀行夜圍金頂　三寸舌笑退債兵 | Prologue — Six Bankers at the Golden Tower; A Silver Tongue Sends the Creditors Home |
| 01 | 第一回　工地初聞水泥氣　搖籃已種帝王心 | Chapter One — The Smell of Cement; A King in the Cradle |

### 倉庫結構

中文版目錄沿用原專案的 `鏡廳/` 加 `有聲書/` 結構，所以原始腳本仍可直接找到對應檔案。完整樹狀圖可看上方英文段的 **Repository map**，重點如下：

- `novel/en/`：英文樣本與完整英文工具箱（`tools/` 共 53 支 Python 腳本）；`docs/` 有角色聲音表、翻譯標註規則與全書交接紀錄。
- `novel/zh-Hant/鏡廳/`：中文前兩回原文；`有聲書/` 有 16 支原始中文製作腳本、前兩回的標註稿 `script_00`／`script_01` 與 MP3＋LRC，以及標註規則。
- `skills/`：六套 agent skills，含 docs、references 與 scripts；WordPress 發布程式也在這裡（`skills/wordpress-*-publish/scripts/`）。
- `automation/youtube/`：英文 `Book` 頻道與中文「讀書頻道」的續傳上傳程式，只附前兩單元的 `chapters.csv`。

### 流程重點

- **標註稿格式**：一行 `角色代號|文字`；可選停頓 `角色代號|0.10|文字`；`---` 是場景分隔。英文第一行是 `TITLE|章名`。對白行不帶外層引號，閱讀版與字幕由渲染器加上彎引號，TTS 只吃裸文字。
- **英文再創作**：不是逐字直譯。章名改寫成英文對句，唐家姓 **Trask**，何掌櫃為 **Mr. Ho**；第一人稱或 POV 章的旁白仍用 `n`，只有真正說話的句子才換角色代號。童年唐納德 17 歲前用 `d`，18 歲起用 `D`。
- **聲音**：使用 Edge TTS，不需 TTS API key。旁白固定 `en-US-AndrewNeural`，rate `-4%`、pitch `+0Hz`。全角色主要聲音：成年唐納德 `en-US-GuyNeural`、童年唐納德 `en-US-BrianNeural` 提高音高、老唐公 `en-US-ChristopherNeural`、瑪麗 `en-GB-SoniaNeural`、摩爾 `en-US-RogerNeural`、何掌櫃 `en-US-SteffanNeural`。完整聲音表見 `novel/en/docs/STYLE_SHEET.md`。
- **避免字幕漂移的拼接**：Edge TTS 輸出是 MP3，但英文流程會把每一段先解成 WAV、以精確停頓串接，最後每章只編碼一次 MP3；這樣不會累積 MP3 編碼填充，字幕不會越走越歪。單旁白與全角色版共用同一套標註與時間模型。
- **字幕與標籤**：LRC／SRT 時間戳單調遞增，MP3 內嵌 ID3 與 `SYLT`／`USLT` 歌詞。中文依字數與標點規則折行，英文用字型實際像素寬度折行。
- **封面**：1600×2400 PNG／JPG。整本書封面是水泥與金色調的鏡廊、遠方人影與前景紅磚；第 01 章保留手工封面，其餘由 `tools/make_covers.py` 批次生成。
- **章節影片**：1080×1920、25 fps、H.264／AAC。封面置中，256 條對數頻帶聲波由逐幀 FFT 實時驅動，字幕固定在聲波下方 30px；英文影片腳本在 `novel/en/tools/make_chapter_video_en.py`。
- **發布**：WordPress 一本書一帖，用 Gutenberg `<!-- wp:nextpage -->`／`<!--nextpage-->` 分頁。中文分類為 Humanities-CN（`10`），英文為 Humanities（`6`），英文發布器會攔截 CJK 過多的稿件。YouTube 上傳器使用 Data API 與可續傳的狀態檔；倉庫只保留前兩單元的 CSV。

### 收錄與不包含

**包含**

- `skills/`：六套完整 skills（含 scripts、references、requirements；共 65 個檔案）。
- `novel/en/tools/`：53 支英文製作與驗證腳本。
- `novel/zh-Hant/有聲書/`：16 支中文原始腳本、標註規則、00／01 標註稿、兩個完成的 MP3＋LRC。
- 英文樣本：正文、annotated source、單旁白與全角色 scripts、兩種混音的 MP3＋LRC＋SRT、前兩章封面＋整本書封面，以及 Release 裡的四支 MP4。
- WordPress／YouTube 上傳程式與前兩單元輸入檔。
- 雙語 README、依賴清單、權利聲明、原始設計文件。

**不包含**

- 其餘 56 個單元的正文（完整版連結見上方）。
- 全書合併版有聲書（`The_Mirror_Hall_EN_MultiVoice.mp3`、`The_Mirror_Hall_EN.mp3`）、完整封面 contact sheet 與 manifest、完整閱讀站 `index.html`、完整播放清單，以及其他 56 支章節影片。
- 憑據（`client_secrets.json`、`token.json`、WordPress 應用密碼、上傳狀態）與字型檔。
- 完整的 58 列上傳表與全書摘要 JSON。

### 快速重跑

需要 Python 3.10 以上；TTS 需要網路連線。原專案在 Windows 開發，其他作業系統可能需調整少數 Windows 字型路徑。

```bash
python -m pip install -r requirements.txt
```

**重建英文樣本**（從 annotated source 開始）

```bash
cd novel/en
python -X utf8 tools/render_all.py
python -X utf8 tools/build_all_audio.py --mode both
python -X utf8 tools/make_book_cover.py
python -X utf8 tools/make_cover_01.py
python -X utf8 tools/make_covers.py --only 00
```

**渲染英文章節影片**：先準備 `<work>/fonts/` 內的 Georgia 字型。

```bash
mkdir _video_work\fonts
copy C:\Windows\Fonts\georgia.ttf  _video_work\fonts\
copy C:\Windows\Fonts\georgiaz.ttf _video_work\fonts\
python -X utf8 tools/make_chapter_video_en.py ^
  --audio-dir audio/multi --covers covers --out video --work _video_work ^
  --chapters 00,01
```

**重建中文樣本**

```bash
cd novel/zh-Hant/有聲書
python -X utf8 make_multivoice.py script_00_simp.txt 楔子_多聲版.mp3
python -X utf8 make_multivoice.py script_01_simp.txt 第一回_多聲版.mp3
python -X utf8 make_index.py
```

中文 LRC 已隨樣本附上；若要從零重算中文 LRC 時間，需要原專案的時間中間檔。

中文影片（`_video_work/fonts/` 內需有 `simhei.ttf`）：

```bash
python -X utf8 make_chapter_video.py --audio-dir . --out 視頻 --work _video_work --chapters 00,01
```

> 倉庫只有前兩個單元，以上指令重建的是樣本。要建全書，請把完整的 `source/`／`鏡廳/` 章節放回相同結構再跑；腳本會自動從目錄探索單元。

**WordPress 與 YouTube**

```bash
# 憑據只從環境變數讀取：WP_URL / WP_USER / WP_APP_PASSWORD
python -X utf8 skills/wordpress-book-publish/scripts/publish_book.py --root novel/zh-Hant/鏡廳 --title "鏡廳" --category 10 --status draft --dry-run
python -X utf8 skills/english-wordpress-publish/scripts/publish_book.py --root novel/en/chapters --title "The Mirror Hall" --category 6 --status draft --dry-run

# YouTube：把 Release 的 MP4 放到 media/video/en 與 media/video/zh-Hant，
# 用 client_secrets.json.example 建立自己的 client_secrets.json，再：
python -X utf8 automation/youtube/en/upload_all.py --check
python -X utf8 automation/youtube/en/upload_all.py
```

### 驗證與出處

完整版的驗證紀錄（58 單元、兩種英文混音時長、字幕行數／區塊數、封面數、MP3 解碼、無 CJK 檢查）在 `novel/en/docs/_HANDOFF_EN.md`；中文標註規則在 `novel/zh-Hant/有聲書/ANNOTATION_GUIDE.md`；英文翻譯與標註規則在 `novel/en/docs/TRANSLATION_BRIEF.md`。

這是展示案例的倉庫，不是完整書的封裝發行版。部分原始腳本保留中文註解與 Windows 路徑假設，它們是實際工作過的程式碼。權利與虛構聲明見 [`NOTICE.md`](NOTICE.md)。

---

**Author / 作者：** Tom Hou（侯增濤）  
**Repository / 倉庫：** <https://github.com/houzengtao/the-mirror-hall-ai-audiobook>
