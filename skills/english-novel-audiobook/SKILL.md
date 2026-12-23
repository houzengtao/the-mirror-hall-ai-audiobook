---
name: English Novel Audiobook
description: 用一個主題從零生成英文長篇小說（章回體的英文再創作）、多角色與單旁白兩種 MP3 有聲書、LRC/SRT 雙字幕與全書合併版，含故事聖經、大綱、正文校驗、逐字標註、配音、字幕、合併與驗證。當使用者說「寫一本英文小說並做成有聲書」、「English novel audiobook」、「英文多角色有聲書」、「把這個主題做成英文 audiobook」時使用。繁體中文的章回小說請改用 novel-audiobook。
---

# English Novel Audiobook

把一個主題做成一本**可聽的英文長篇小說**：故事聖經 → 單元大綱 → 英文正文 → 逐字標註 → 多角色／單旁白配音 → LRC+SRT+內嵌歌詞 → 全書合併 → 驗證。

本 skill 與中文的 `novel-audiobook` 是兩套獨立流程。差異在於英文才有單旁白/多角色雙輸出、SRT、年份開頭段落與直引號等坑；兩套 skill 的腳本不可互換。

## 使用方式

使用者只給主題。也可以直接輸入 `/novel-en 主題`。預設值照下面，**不要反問**；主題或指令裡另有指定時才覆寫：

- 美式英語，章回體的英文再創作（每個標題是兩個均衡子句，用 em dash 連接）。
- Prologue + 24 章 + Epilogue，共 26 個單元（`--chapters 24`）。
- 每單元 1,300～1,800 詞。
- 兩種輸出：`multi`（多角色，一人一音）與 `single`（單旁白）。
- MP3 64 kbps、24 kHz 單聲道；段間 0.28s（multi）／0.35s（single）、場景 1.0s、章間 1.2s。
- 每章 `.lrc` 與 `.srt`，MP3 內嵌 SYLT／USLT 與 TIT2/TPE1/TALB/TRCK/TDRC。
- 全書各一條合併 MP3 與 `.m3u` 播放清單。

只要主題就直接開工。使用者說「40 章」「書名叫 X」「只要多角色版」時照做。

## 環境需求

- Python 3.10 以上；Windows 一律用 `python -X utf8` 執行腳本。
- `pip install -r requirements.txt`（`edge-tts`、`mutagen`、`imageio-ffmpeg`）。
- 合成需要網路；大量請求可能被 edge-tts 限流。
- 腳本都在本 skill 的 `scripts/`。執行前先 `cd` 到 skill 目錄（載入 skill 時會顯示 Base directory），或把命令中的 `scripts/...` 換成絕對路徑。

## 流程

### 0. 建立專案

```bash
python -X utf8 scripts/init_project.py --title "<Book Title>" --theme "<一句話主題>" --chapters 24 --out .
```

命令會印出專案絕對路徑，記下來，後續一律用 `--project "<路徑>"`。

### 1. 故事聖經與大綱

先讀 `references/style-guide.md` 與 `references/voice-map.md`，然後**完整填寫**：

- `story/bible.md`：一句話故事、主題、人物表（姓名、code、起始年齡、聲線、慾望、結局）、時間線表、三次重大轉折與結局、伏筆埋收表、寫作禁忌。
- `story/outline.md`：每個單元一行——檔名、口播標題、一句話概要、結尾鉤子。
- `project.json`：`book_title`、`subtitle`、`units`、`word_range`、專輯與藝人字串；人物多於表內 code 時擴充 `voices`（只改 rate/pitch/label，voice 名用表內的）。

規則：

- 先定結局與三次轉折，再排大綱。
- 時間線要寫年份、年齡、季節；後文不得矛盾。
- 每個單元必須有具體事件與代價，不接受「鋪墊」或「日常」獨立成單元。
- `story/bible.md` 是設定唯一來源；與正文衝突時改正文，不改聖經。

### 2. 寫英文正文

檔名固定 `chapters/00_prologue.md`、`01_chapter_one.md` … `NN_epilogue.md`，標題行格式：

```markdown
# Chapter One — The Smell of Cement; A King in the Cradle
```

主代理先寫 prologue、第一章、第二章與尾聲，定下語氣與結局收口。其餘用子代理分批，每批 4～6 章。每個子代理的提示必須包含：

- 專案路徑、`story/bible.md`、`story/outline.md`、`references/style-guide.md`。
- 要寫的章號與暫定標題；前一章的絕對路徑，要求先讀再寫。
- 本章主要事件、出場人物（含 code）、必須埋下／回收的伏筆、結尾鉤子。
- 1,300～1,800 詞、美式英語、彎引號、一段一行、場景分隔用獨立一行 `---`。
- 「不得改動聖經設定；不得寫作者按；不得留 TODO；寫完直接存到指定檔名。」

每批完成後主代理通讀一輪，修前後矛盾，並把實際結尾回填 `story/outline.md`。全書寫完：

```bash
python -X utf8 scripts/check_book.py --project "<專案>"
python -X utf8 scripts/compile_book.py --project "<專案>"
```

`check_book.py` 只抓命名、標題格式、字數、直引號、CJK、markdown 殘留、佔位詞、分隔線與換行；**年齡、日期、因果仍要自己讀**。`compile_book.py` 會逐字斷言每章完整出現在閱讀版裡。

### 3. 逐字標註

先讀 `references/annotation-guide.md`。產出 `scripts/multi_NN.txt` 與 `scripts/single_NN.txt`：

```bash
python -X utf8 scripts/check_scripts.py --project "<專案>" --mode both
```

標註由子代理分批做（每批 4 章），且**每個子代理必須自己跑到 BAD 0**。要點：

- 一個正文段落 = 一個標註段，不合併、不拆散、不改一字。
- 首行必須是 `TITLE|<目次>`。
- 對白段去掉外層 `“ ”`；對白內的引號保留；旁白段原樣。
- 敘述與對白混排的段落要**改正文**再標註。
- 逐字比對過了並不代表歸屬對了：每個 multi 檔仍要抽前後各 30 行人工複核說話者。

### 4. 配音

```bash
$env:TTS_CONCURRENCY="6"          # PowerShell；被限流就降到 2
python -X utf8 scripts/tts.py --project "<專案>" --mode both
```

- multi 走各角色聲線，single 全部走旁白聲。
- 已存在且 >10KB 的章檔會跳過（可中斷續跑）；重做加 `--force`，只重做一章加 `--chapter NN`。
- 每段先解碼成 WAV 再逐幀拼接，避免 MP3 padding 累積造成字幕漂移——這是本流程不可省的一步。
- 一章約 5～20 分鐘，全書可能數小時。**用背景命令跑**，不要卡住主對話。
- 完成後每章旁會有 `timings_<mode>_<章名>.json`，字幕全靠它。

### 5. 字幕

```bash
python -X utf8 scripts/subtitles.py --project "<專案>" --mode both
```

產出 `.lrc`（`[MM:SS.cc]`，帶 ti/ar/al/by/offset 頭）與 `.srt`，並把 SYLT／USLT 嵌回 MP3。行寬 86 字元，按句切、縮寫表保護、過短片段併入前行，時長按字元數加權分攤。

### 6. 全書合併

```bash
python -X utf8 scripts/combine.py --project "<專案>" --mode both
```

每種模式產出一條完整 MP3（章間 1.2s）、`chapters_<mode>.json`、`timings_combined_<mode>.json`、同名 `.lrc/.srt` 與 `playlist_<mode>.m3u`，並嵌上 ID3 與歌詞。

### 7. 收聽頁（可選）

若使用者要網頁，用 `chapters_<mode>.json`、`audio/` 與 `.lrc` 生成兩個檔案：`index.html`（每章一張卡片，`<audio>` 指向該模式音檔，單旁白／多角色可切換）與 `lyrics.html`（選章後依 `.lrc` 高亮並隨播放滾動，點某行 seek 過去）。清單與卡片數必須等於 `units`。不需要網頁時跳過。本 skill 未附網站腳本；中文 skill 的 `make_site.py` 是按繁體歌詞排版寫的，不要直接復用。

### 8. 驗證

```bash
python -X utf8 scripts/verify.py --project "<專案>" --mode both
```

必須 `BAD 0`。它檢查：標註稿與正文逐字一致、章檔存在且可解碼、`.lrc`/`.srt` 齊備、時間戳單調遞增且不超音長、字幕無 CJK、ID3 TIT2/TPE1/TALB 與 SYLT/USLT 都在、合併版章節索引數與章數相符。有錯就修，**不要回報完成**。

### 9. 回報

- 專案絕對路徑與閱讀版 `*.md` 路徑。
- 書名、單元數、總詞數、兩種模式各自行時長與檔案大小。
- 合併版 MP3、`.m3u`、`.lrc/.srt` 路徑。
- `check_book.py`、`check_scripts.py`、`verify.py` 的結果（BAD/WARN 數字如實報）。
- 若有限流、降速、重跑某章、人工判斷取捨（如某角色聲線替換），一併說明。

## 子代理提示模板

寫正文：

```text
You are writing chapter <N> of "<Book Title>". Read first:
- <project>/story/bible.md
- <project>/story/outline.md
- <skill>/references/style-guide.md
- the previous chapter: <project>/chapters/<NN-1>_*.md

Chapter title: <title>
Events: <...>
Characters present (codes): <...>
Plant: <...>
Pay off: <...>
Closing hook: <...>

Write 1,300-1,800 words of American English, past tense, curly quotes, one paragraph per
line, scene breaks as a lone `---`. No author's note, no TODO, no CJK characters.
Save directly to <project>/chapters/<NN>_<slug>.md starting with `# <Chapter Title> — Clause; Clause`.
```

標註：

```text
Read <project>/chapters/<NN>_*.md and write <project>/scripts/multi_<NN>.txt and
<project>/scripts/single_<NN>.txt. One source paragraph = one script line, verbatim.
First line must be `TITLE|<spoken title>`. Strip the outer curly quotes from spoken
paragraphs only. Use only codes present in project.json voices. Narration is `n`.
Then run: python -X utf8 <skill>/scripts/check_scripts.py --project "<project>" --chapter <NN> --mode both
Fix your own output until it prints `BAD 0`. Report which lines you had to judge by hand.
```

## 重要原則

- **先大綱與結局，再寫正文。** 世界觀不邊寫邊改。
- **年份、年齡、因果要對得上**，聖經時間線是唯一裁決。
- **標註一個字都不能動**，只去掉對白外層引號；比對不過就是標註錯了，不是比對錯了。
- **主角一人一音**，次要角色可共用聲線但必須拉開 rate/pitch；同場兩個男性配角不能同 code。
- **一定要先解碼成 WAV 再拼接**，直接串 MP3 會讓字幕越漂越遠。
- **字幕時間來自 timings JSON**（WAV 精確時長累加），不用「總長除以詞數」硬切。
- **最後必跑 verify**，`BAD 0` 才算交付。
- 正文與標註稿**不混入繁體中文**；若要中英對照版，另外輸出檔案。

## 常見問題

- **edge-tts 403／限流／0 位元組**：`TTS_CONCURRENCY` 降到 1～2，等幾分鐘重跑同一命令；已完成的章會跳過。腳本內建 7 次退避重試。
- **某章聲音不對**：改 `scripts/multi_NN.txt` 的 code，然後 `tts.py --chapter NN --mode multi --force` → `subtitles.py --chapter NN --mode multi --force` → `verify.py`。
- **字幕比聲音短一段**：標註漏了段落。`check_scripts.py` 的逐字比對會指出第一處差異；補段後重合成該章。
- **少年角色沒有男童聲**：用 `en-US-BrianNeural` 抬 `+10Hz`～`+18Hz`；不滿意就只重錄用到的那幾章。
- **`1978. The construction site.` 這類開頭**：標註稿與 MP3 沒問題；只有把章節轉成 HTML（例如發布到 WordPress）時會被 markdown 當成有序列表並吞掉年份，那種場合要轉義成 `1978\.`。
- **`只有 1 個說話者` WARN**：該章確實全無對白（純旁白章）時屬正常，回報裡註明即可；其餘情況是真錯——有人開口的段落被標成了 `n`。
- **直引號報 BAD**：正文必須是彎引號；不要放寬檢查，改正文。
- **字幕只吃 GBK 的播放器**：`.lrc` 目前是 UTF-8，需要時另存一份 GBK，MP3 內嵌的 SYLT 不受影響。
- **Windows 中文路徑／亂碼**：所有命令用 `python -X utf8`，並用絕對路徑傳 `--project`。
