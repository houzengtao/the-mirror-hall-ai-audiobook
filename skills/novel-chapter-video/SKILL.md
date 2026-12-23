---
name: Novel Chapter Video
description: 把有聲書的章節 MP3＋LRC 字幕＋封面燒成豎屏 MP4：封面置中、256 條對數頻帶的逐幀實時頻譜聲波、字幕在聲波下方 30px 且按中文禁則折行，附試片、批次續跑、時長／解碼／動差驗收。當使用者說「把章節做成 MP4」、「有聲書影片」、「封面＋字幕＋聲波的視頻」「燒字幕到 mp4」「章節視頻帶跳動聲波」時使用。英文版另用 english-novel-chapter-video。
---

# Novel Chapter Video

把 `NN_*.mp3` ＋ 同名 `.lrc` ＋ `NN_*.jpg` 封面合成一章一支豎屏 MP4。
純本地 ffmpeg＋numpy 管線，不碰網路、不改源文件。

輸入前提由 `novel-audiobook` 提供：每章一個 MP3 和一個帶 `[ti:]`／時間戳的 LRC。
本 skill 只做合成與驗收，不配音、不產字幕。

## 腳本路徑

下面的命令先在 skill 目錄裡執行（先 `cd` 過去，載入 skill 時會顯示 Base directory），
書稿目錄一律用絕對路徑傳進去：

- 全域：`<global-skills>\novel-chapter-video`
- 專案鏡射：`<workspace>\.opencode\skills\novel-chapter-video`

Qoder 端另有一份同內容的 skill（`<qoder-skills>\novel-chapter-video`），
那邊改用絕對路徑 `$SKILL/scripts/...`。三份的 `scripts/`、`references/`、
`requirements.txt` 必須一致：

```bash
diff -rq "<qoder-skills>/novel-chapter-video" "<global-skills>/novel-chapter-video" -x SKILL.md -x __pycache__
```

全篇範例變數（依實際專案改）：

```bash
SKILL="<global-skills>/novel-chapter-video"
BOOK="<workspace>/有聲書"       # 放 mp3 與 lrc
COVERS="<workspace>/MirrorHall_EN/covers"
cd "$SKILL"
```

## 使用方式

使用者給：音頻目錄（含 `*.mp3` 與 `*.lrc`）、封面目錄（`NN_*.jpg`）。輸出預設 `<BOOK>/視頻/`，
工作目錄預設 `<BOOK>/_video_work/`。缺封面目錄位置就直接問一次——這是唯一必須的路徑參數。

預設值（使用者說了才覆寫）：

- 1080×1920 豎屏，25 fps，`libx264 -crf 23 -preset fast`，音軌 AAC 96k。
- 聲波 256 條對數頻帶逐幀 FFT；字幕 56px、每行 ≤17 字。
- 輸出檔名 `NN_<LRC 的 [ti:]>.mp4`，例如 `00_楔子 六銀行夜圍金頂 三寸舌笑退債兵.mp4`。
- **先出 1–2 章試片等使用者點頭，再渲全書。** 一本書幾十章、幾個小時，跑錯方向很貴。

估算：一章 15 分鐘音頻約 5–8 分鐘渲染、150–190 MB。整本 58 章 ≈ 7 GB。
嫌大再談 `--crf`，**不要自己先降**；使用者要的是效果。

## 環境需求

```bash
python -X utf8 -m pip install -r requirements.txt
```

- Python 3.10 以上；Windows 一律 `python -X utf8`（中文輸出）。
- `imageio-ffmpeg` 帶來的 ffmpeg **不含 ffprobe**，見 `references/pitfalls.md`。
- 字型檔要放進 `<work>/fonts/`（例：`simhei.ttf`）。腳本啟動即檢查，缺了直接退出。

## 流程

### 1. 試片（必經，不可跳）

挑楔子與第一回，各渲前 45 秒，快速給使用者看：

```bash
python -X utf8 scripts/make_chapter_video.py \
  --audio-dir "$BOOK" --covers "$COVERS" --out "$BOOK/視頻" --work "$BOOK/_video_work" \
  --chapters 00,01 --duration 45
```

輸出帶 `_smoke` 後綴。另外出一章完整版（完整版才有真字幕折行與聲波長態）：

```bash
python -X utf8 scripts/make_chapter_video.py --audio-dir "$BOOK" --covers "$COVERS" --out "$BOOK/視頻" --work "$BOOK/_video_work" --chapters 00
```

**把檔案路徑報給使用者，停下等意見。** 使用者回「改聲波」「改字幕」時，
先讀 `references/layout-and-waveform.md` 再動常數；說「只改聲波」就只碰聲波那組常數。

### 2. 動過字幕就離線校折行

```bash
python -X utf8 scripts/check_wrap.py --audio-dir "$BOOK"
```

必須 `超寬 0｜禁則違規 0`。這版 libass 不幫中文折行，超寬就溢出畫面兩側，
這一步是唯一防線。

### 3. 全書渲染

```bash
python -X utf8 scripts/make_chapter_video.py \
  --audio-dir "$BOOK" --covers "$COVERS" --out "$BOOK/視頻" --work "$BOOK/_video_work" --skip-existing
```

幾個小時的批次**脫離執行**，否則 session 一斷就停：

```powershell
Start-Process -FilePath python -ArgumentList "-X","utf8","`"$SKILL/scripts/make_chapter_video.py`"","--audio-dir","`"$BOOK`"","--covers","`"$COVERS`"","--out","`"$BOOK\視頻`"","--work","`"$BOOK\_video_work`"","--skip-existing" `
  -WorkingDirectory "$SKILL" -PassThru `
  -RedirectStandardOutput "$BOOK\_video_work\batch.log" -RedirectStandardError "$BOOK\_video_work\batch.err"
```

進度看 `<BOOK>/_video_work/batch.log`（`[i/N]`、`完成 N 章：`）；`batch.err` 應為 0 位元組。
**脫離執行不會回完成通知**，要主動讀 log。
中斷後直接重跑同一條命令：`.part.mp4` 機制保證半成品不會被當成完成品跳過。

### 4. 驗收

```bash
python -X utf8 scripts/check_video.py --video-dir "$BOOK/視頻" --audio-dir "$BOOK" --decode
```

逐章檢查：LRC/MP3/MP4 齊不齊、視頻時長與 MP3 是否相等（容差 0.5s）、全量解碼有無錯誤行。
加 `--motion` 再抽兩幀比對，確認**聲波真的在動、字幕區幾乎為零**（這是「動態聲波」的驗收，
不能只用肉眼看一幀）：

```bash
python -X utf8 scripts/check_video.py --video-dir "$BOOK/視頻" --audio-dir "$BOOK" --chapters 00,01,57 --motion
```

必須 `BAD 0`。有錯就修、重渲該章，不要回報完成。

### 5. 回報

- `<BOOK>/視頻/` 絕對路徑、章數、總檔案大小。
- `check_video.py` 的 `BAD` 計數與抽樣動差數字。
- 缺封面的章、跳過的章、重渲過的章，如實列。
- 未解問題（ffmpeg 崩了、解碼報錯、體積超預期）。

## 單章重做

改了 `script`/字幕或聲波參數，只重跑那一章：

```bash
python -X utf8 scripts/make_chapter_video.py --audio-dir "$BOOK" --covers "$COVERS" --out "$BOOK/視頻" --work "$BOOK/_video_work" --chapters 07
```

同名輸出會被直接覆寫（`-y`）。重做後再跑一次 `check_video.py --chapters 07 --motion`。

## 重要原則

- **先試片再批次。** 幾個小時的作業不能靠猜。
- **字幕與聲波互不重疊**：間距由 `SUB_Y = WAVE_Y + WAVE_H + 30` 與 `Alignment 8` 鎖定，
  動版式只改 `WAVE_Y`，不要改成兩塊各自決位置。
- **聲波必須是真逐幀 FFT。** 靜態圖＋移動播放頭、整條包絡線慢慢掃過去都算不合格。
  驗收靠 `--motion` 的幀差，不靠目視。
- **不改源文件。** `*.md`、`*.mp3`、`*.lrc` 唯讀；所有產出進 `視頻/` 與 `_video_work/`。
- **一次只讓一個寫入者碰同一個輸出。**
- **頻帶寧多勿少**：256 條是使用者嫌 56 條太粗之後定的，往回降要使用者點頭。

## 常見問題

- **`_video_work/fonts 裡沒有字型檔`**：拷一個 `.ttf` 進去，`--font` 給字型名稱。
- **視頻比音頻長 2–3 秒**：`-t` 被拿掉了，見 `references/pitfalls.md`。
- **字幕兩側被裁**：繞過了 `wrap()`，或改了 `SUB_FONT`/`LINE_CHARS` 卻沒重跑 `check_wrap.py`。
- **聲波糊成一團**：`-tune stillimage` 又被加回來了。
- **聲波右半邊完全不動**：歸一化改成純全局 95 分位了；回到 `local**0.65 × global**0.35`。
- **`檢查 N 章｜BAD M`、缺視頻**：檔名是 `NN_[ti:].mp4`，`[ti:]` 缺了會退回用 LRC 檔名，
  對不上就刪掉舊檔名重渲。
- **批次中途死掉**：直接重跑 `--skip-existing`；`.part.mp4` 不會被誤判為完成。
- **Git Bash 啟動崩潰（exit 3221225477）**：shell 層偶發，重試；先確認沒有殘留 ffmpeg 行程。

## 與其他 skill 的關係

- 上游：`novel-audiobook`（繁中）／`english-novel-audiobook` 產出 MP3＋LRC；
  封面通常由該 skill 的專案目錄提供。
- 下游：`wordpress-book-publish` 只發文字，不碰影片。
- **中英文分成兩套 skill**（本專案的既定規則）。英文版要另建
  `english-novel-chapter-video`，可讀這一份作參考，但**不改本目錄、不復用本目錄腳本**：
  英文折行規則（按空格分詞、無中文禁則）、字型、`[ti:]` 語言都不同。
