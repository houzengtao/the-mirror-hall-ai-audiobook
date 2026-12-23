---
name: English Novel Chapter Video
description: 把英文有聲書的章節 MP3＋LRC 字幕＋封面燒成豎屏 MP4：封面置中、256 條對數頻帶的逐幀實時頻譜聲波、字幕在聲波下方 30px 且按 Georgia 真實字寬折行（上限 980px）。預設渲多角色版（audio/multi＋*_multi.mp3），附試片、批次續跑、時長／解碼／動差驗收。當使用者說「把英文章節做成 MP4」、「English audiobook video」「英文版燒字幕」「multi-voice 版本轉視頻」時使用。中文稿另用 novel-chapter-video。
when_to_use: 使用者要求把英文稿的章節音頻（MP3＋LRC）與封面合成成帶字幕與動態聲波的影片，或要重做、抽驗英文影片中某幾章時。
---

# English Novel Chapter Video

把 `NN_*.lrc` ＋ 同名 `NN_*_multi.mp3` ＋ `NN_*.jpg` 封面合成一章一支豎屏 MP4。
純本地 ffmpeg＋numpy＋Pillow 管線，不碰網路、不改源文件。

輸入前提由 `english-novel-audiobook` 提供：每章一個 MP3 和一個帶 `[ti:]`／時間戳的 LRC。
本 skill 只做合成與驗收，不配音、不產字幕、不翻譯。

**這是英文版獨立的一套**，跟 `novel-chapter-video`（中文）不共用腳本：
英文按**詞**折行、用字型實測像素行寬，中文按字元定寬＋標點禁則；音頻還要多聲版後綴。

## 腳本路徑

下面的命令先在 skill 目錄裡執行（先 `cd` 過去，載入 skill 時會顯示 Base directory），
書稿目錄一律用絕對路徑傳進去：

- 全域：`<global-skills>\english-novel-chapter-video`
- 專案鏡射：`<workspace>\.opencode\skills\english-novel-chapter-video`

Qoder 端另有一份同內容的 skill（`<qoder-skills>\english-novel-chapter-video`），
那邊改用絕對路徑 `$SKILL/scripts/...`。三份的 `scripts/`、`references/`、
`requirements.txt` 必須一致：

```bash
diff -rq "<qoder-skills>/english-novel-chapter-video" "<global-skills>/english-novel-chapter-video" -x SKILL.md -x __pycache__
```

全篇範例變數（依實際專案改）：

```bash
SKILL="<global-skills>/english-novel-chapter-video"
BOOK="<workspace>/MirrorHall_EN"   # 有 audio/multi 與 covers
AUDIO="$BOOK/audio/multi"                                        # 放 lrc 與 *_multi.mp3
COVERS="$BOOK/covers"
cd "$SKILL"
```

## 使用方式

使用者給：音頻目錄（含 `*.lrc` 與 `NN_*_multi.mp3`）、封面目錄（`NN_*.jpg`）。
輸出預設 `<BOOK>/video/`，工作目錄預設 `<BOOK>/_video_work/`。缺音頻或封面目錄的位置就直接問一次，
不要猜——猜錯會整批跳過或渲到錯目錄。

預設值（使用者說了才覆寫）：

- 1080×1920 豎屏，25 fps，`libx264 -crf 23 -preset fast`，音軌 AAC 96k。
- 聲波 256 條對數頻帶逐幀 FFT；字幕 56px Georgia，每行 ≤980px。
- 音頻配對：`--audio-suffix _multi`（`00_prologue.lrc` ↔ `00_prologue_multi.mp3`）。
  要渲單聲版就換 `--audio-dir` 並把後綴傳空字串。
- 輸出檔名 `NN_<LRC 的 [ti:]>.mp4`，例如 `00_Prologue — Six Bankers at the Golden Tower; A Silver Tongue Sends the Creditors Home.mp4`。
- **先出 1–2 章試片等使用者點頭，再渲全書。** 一本書幾十章、幾個小時，跑錯方向很貴。

估算：一章 10–14 分鐘音頻約 4–6 分鐘渲染、100–170 MB。整本 58 章 ≈ 6.5–7 GB。
嫌大再談 `--crf`，**不要自己先降**；使用者要的是效果。

## 環境需求

```bash
python -X utf8 -m pip install -r requirements.txt
```

- Python 3.10 以上；Windows 一律 `python -X utf8`（中文輸出與 UTF-8 讀 LRC）。
- `imageio-ffmpeg` 帶來的 ffmpeg **不含 ffprobe**，見 `references/pitfalls.md`。
- 字型：把 Georgia 的 `.ttf` 放進 `<work>/fonts/`。Windows 自帶在 `C:\Windows\Fonts\georgia.ttf`：

```bash
mkdir -p "$BOOK/_video_work/fonts" && cp /c/Windows/Fonts/georgia.ttf "$BOOK/_video_work/fonts/"
```

  腳本啟動即檢查目錄裡有沒有 `*.ttf`，缺了直接退出；`load_font()` 再按**系列名**挑檔，
  系列名對不上 `--font` 也會退出。

## 流程

### 1. 試片（必經，不可跳）

挑第一章與中間一章，各渲前 45 秒快速給使用者看：

```bash
python -X utf8 scripts/make_chapter_video_en.py \
  --audio-dir "$AUDIO" --covers "$COVERS" --out "$BOOK/video" --work "$BOOK/_video_work" \
  --chapters 00,07 --duration 45
```

輸出帶 `_smoke` 後綴。另外出一章完整版（完整版才有真字幕折行與聲波長態）：

```bash
python -X utf8 scripts/make_chapter_video_en.py --audio-dir "$AUDIO" --covers "$COVERS" --out "$BOOK/video" --work "$BOOK/_video_work" --chapters 00
```

**把檔案路徑報給使用者，停下等意見。** 使用者回「改聲波」「改字幕」時，
先讀 `references/layout-and-wrap.md` 再動常數；說「只改聲波」就只碰聲波那組常數。

### 2. 動過字幕常數就離線校折行

```bash
python -X utf8 scripts/check_wrap_en.py --audio-dir "$AUDIO" --work "$BOOK/_video_work"
```

必須 `超寬 0｜單詞過寬 0`。斷行是 `wrap()` 用 `\N` 硬塞的，libass 不會替我們重排，
這一步是唯一防線。改了 `SUB_FONT`、`MAX_LINE_W` 或任一罰分而沒跑這步，不準開渲染。

### 3. 全書渲染

```bash
python -X utf8 scripts/make_chapter_video_en.py \
  --audio-dir "$AUDIO" --covers "$COVERS" --out "$BOOK/video" --work "$BOOK/_video_work" --skip-existing
```

幾個小時的批次**脫離執行**，否則 session 一斷就停：

```powershell
Start-Process -FilePath python -ArgumentList "-X","utf8","`"$SKILL/scripts/make_chapter_video_en.py`"","--audio-dir","`"$AUDIO`"","--covers","`"$COVERS`"","--out","`"$BOOK\video`"","--work","`"$BOOK\_video_work`"","--skip-existing" `
  -WorkingDirectory "$SKILL" -PassThru `
  -RedirectStandardOutput "$BOOK\_video_work\batch.log" -RedirectStandardError "$BOOK\_video_work\batch.err"
```

進度看 `<BOOK>/_video_work/batch.log`（`[i/N]`、`完成 N 章：`）；`batch.err` 應為 0 位元組。
**脫離執行不會回完成通知**，要主動讀 log。
中斷後直接重跑同一條命令：`.part.mp4` 機制保證半成品不會被當成完成品跳過。

### 4. 驗收

```bash
python -X utf8 scripts/check_video_en.py --video-dir "$BOOK/video" --audio-dir "$AUDIO" --decode
```

逐章檢查：LRC/MP3/MP4 齊不齊、視頻時長與 MP3 是否相等（容差 0.5s）、全量解碼有無錯誤行。
加 `--motion` 再抽兩幀比對，確認**聲波真的在動、字幕區幾乎為零**（這是「動態聲波」的驗收，
不能只用肉眼看一幀）：

```bash
python -X utf8 scripts/check_video_en.py --video-dir "$BOOK/video" --audio-dir "$AUDIO" --chapters 00,07,57 --motion
```

必須 `BAD 0`。有錯就修、重渲該章，不要回報完成。
報「字幕區在變」時先換時間點複測再下結論——取樣點撞上字幕切換點會假陽性，見 `references/pitfalls.md`。

### 5. 回報

- `<BOOK>/video/` 絕對路徑、章數、總檔案大小、視頻總時長。
- `check_video_en.py` 的 `BAD` 計數與抽樣動差數字。
- 缺音頻、缺封面的章、跳過的章、重渲過的章，如實列。
- 未解問題（ffmpeg 崩了、解碼報錯、體積超預期）。

## 單章重做

改了字幕或聲波參數，只重跑那一章：

```bash
python -X utf8 scripts/make_chapter_video_en.py --audio-dir "$AUDIO" --covers "$COVERS" --out "$BOOK/video" --work "$BOOK/_video_work" --chapters 07
```

同名輸出會被直接覆寫（`-y`）。重做後再跑一次 `check_video_en.py --chapters 07 --motion`。

## 重要原則

- **先試片再批次。** 幾個小時的作業不能靠猜。
- **字幕與聲波互不重疊**：間距由 `SUB_Y = WAVE_Y + WAVE_H + 30` 與 `Alignment 8` 鎖定，
  動版式只改 `WAVE_Y`，不要改成兩塊各自決位置。
- **聲波必須是真逐幀 FFT。** 靜態圖＋移動播放頭、整條包絡線慢慢掃過去都算不合格。
  驗收靠 `--motion` 的幀差，不靠目視。
- **行寬用字型實測，不用字元數。** 英文按 `getlength()` 算 ≤980px；把中文的「每行 ≤17 字」搬過來是錯的。
- **不改源文件。** `*.md`、`*.mp3`、`*.lrc`、`covers/*.jpg` 唯讀；所有產出進 `video/` 與 `_video_work/`。
- **一次只讓一個寫入者碰同一個輸出。**
- **頻帶寧多勿少**：256 條是使用者嫌 56 條太粗之後定的，往回降要使用者點頭。
- **不碰中文那套 skill。** 兩套獨立是既定規則，要改行寬模型只改這一份。

## 常見問題

- **`_video_work/fonts 裡沒有字型檔（需要 Georgia）`**：從 `C:\Windows\Fonts\georgia.ttf` 拷一份進去。
- **`… 裡沒有系列名為「Georgia」的 TTF`**：目錄裡的檔不是 Georgia 本尊（例如拷到 `georgiaz.ttf` 粗體，
  系列名是 `Georgia Bold`）。放 regular 那份，或把 `--font` 改成實際系列名。
- **整批 `待渲染 0 章`**：`--audio-dir` 指錯目錄，或 MP3 後綴對不上（預設 `_multi`，
  單聲版要傳空字串）；看 log 裡的 `跳過 NN：找不到 …`。
- **視頻比音頻長 2–3 秒**：`-t` 被拿掉了，見 `references/pitfalls.md`。
- **字幕兩側被裁**：繞過了 `wrap()`，或改了 `SUB_FONT`/`MAX_LINE_W` 卻沒重跑 `check_wrap_en.py`。
- **字幕從片語中間鋸開**：罰分被改回「像素平方」或行尾留白計價了，見 `references/layout-and-wrap.md`。
- **聲波糊成一團**：`-tune stillimage` 又被加回來了。
- **聲波右半邊完全不動**：歸一化改成純全局 95 分位了；回到 `local**0.65 × global**0.35`。
- **`檢查 N 章｜BAD M`、缺視頻**：檔名是 `NN_[ti:].mp4`，`[ti:]` 缺了會退回用 LRC 檔名，
  對不上就刪掉舊檔名重渲。
- **批次中途死掉**：直接重跑 `--skip-existing`；`.part.mp4` 不會被誤判為完成。
- **Git Bash 啟動崩潰（exit 3221225477）**：shell 層偶發，重試；先確認沒有殘留 ffmpeg 行程。

## 與其他 skill 的關係

- 上游：`english-novel-audiobook` 產出英文 MP3＋LRC；封面通常由該 skill 的專案目錄提供。
- 下游：`english-wordpress-publish` 只發文字，不碰影片。
- 中文版是另一套：`novel-chapter-video`（`<global-skills>\novel-chapter-video`）。
  可以讀它作參考，但**兩套腳本不共用、不互改**：折行模型、字型、音頻後綴都不同。
