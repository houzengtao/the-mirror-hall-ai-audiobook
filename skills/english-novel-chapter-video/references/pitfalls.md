# 踩過的坑

每條都是實際撞過、改掉之後才對的。改腳本前掃一遍。

## ffmpeg

- **這版 ffmpeg 不帶 ffprobe。** `imageio_ffmpeg` 的 essentials 建置只有 `ffmpeg`。
  時長從 `ffmpeg -hide_banner -i` 的 stderr 用 `Duration: (\d+):(\d+):(\d+\.\d+)` 摳出來，
  `check_video_en.py::probe_duration` 就是這樣寫的。別加 ffprobe 調用。
- **`-shortest` 留不住多餵的緩衝幀。** 管線是 Python 逐幀寫 stdin，ffmpeg 收到比音頻多的幀時
  不會在 `-shortest` 處停，實測視頻比音頻長 2–3 秒。必須同時給輸出側 `-t {limit}`。
- **`-tune stillimage` 會抹糊聲波。** 那是給純靜態圖的碼率調參，聲波是逐幀 FFT 的，
  加上它快速變化的細柱會糊成一團。
- **`crop` 的 `w`/`h` 只在 init 求值一次**，不支援 `t`。所以進度線、播放頭這類隨時間走的東西
  全在 Python 裡逐幀畫，不要用 ffmpeg filter 硬湊。
- **路徑要在 Windows 上跑：** ffmpeg 用 `cwd=<work>` 啟動，ASS 只傳**裸檔名**
  （`subtitles=sub_00.ass:fontsdir=fonts`），其它路徑一律 `.resolve()`。
  直接傳絕對路徑給 subtitles filter 會出問題。
- **一個輸出只能有一個寫入者。** 兩條 ffmpeg 同時寫同一個 mp4 會把檔案寫壞（發生過）。
  批次就是一個迴圈順序跑，不要並發同一章。

## libass / 字幕

- **斷點由 `wrap()` 用 `\N` 硬塞。** 先在 Python 裡按字寬算好每一行、用 `\N` 連接，
  libass 收到就不再自己折；行寬 ≤`MAX_LINE_W` 必須在渲染前自己保證。
- **`WrapStyle: 0` 留著當保險。** 萬一某行還是超寬，libass 會按空格再折一次——
  拉丁文它會折，不像中文那樣整串溢出畫面兩側。但那是應急，不是做法。
- **`Alignment 8`（頂部置中）** 才能讓字幕與聲波的間距恆定；用 2（底部置中）時
  `MarginV` 是距畫面底部的距離，多行字幕會往上長、頂穿聲波。
- **ASS 顏色是 `&HAABBGGRR`（BGR，反的）**，而且 alpha 是「透明度的反向」——`00` 全不透明、`FF` 全透。
  `&H78000000` 是 50% 透明度的黑邊。
- **`ScaledBorderAndShadow: yes` 要寫**，不然 `PlayResX/Y` 是豎屏 1080×1920 時
  描邊會按橫屏基準縮得看不見。
- **`<work>/fonts/` 裡要是 Georgia 本尊。** `load_font()` 按 TTF 的 `getname()` **系列名**匹配，
  不靠檔名猜（`georgiaz.ttf` 是粗體，系列名是 `Georgia Bold`）。Windows 自帶在
  `C:\Windows\Fonts\georgia.ttf`，拷一份進 `<work>/fonts/` 就能跑。
  換字型要連 `--font` 一起改，並重跑 `check_wrap_en.py`——字寬全變，罰分也該重看。

## 音頻 / 頻譜

- **歸一化不能只用全局 95 分位**，高頻會釘在地板上一整片不動；也不能只用每條自身，
  那會把頻譜傾斜抹平、看起來像一排整齊鋸齒。用 `local**0.65 × global**0.35`。
- **FFT 要分批**（腳本 `batch=512`）。十幾分鐘的音頻在 25fps 下是兩萬多幀 × 1025 個 bin，
  一次 `rfft` 全塞會把記憶體吃穿。
- **`np.add.reduceat` 之後要 `/ counts`**，否則寬頻帶（高頻那幾條）天生比窄頻帶響。
- **頻帶邊界必須嚴格遞增**：`band_edges()` 先把 `searchsorted` 的結果 `clip`，
  再強制往後推，避免低頻那頭出現寬度 0 的頻帶（除零 → NaN → 整條聲波變黑）。

## 批次與檔案

- **`.part.mp4` 再改名。** 幾小時的批次中途被殺，留下的半截檔案會被 `--skip-existing`
  誤當成完成品跳過。寫完 `tmp.replace(out)` 才算存在；非零退出先 `tmp.unlink()`。
- **章號只認 `NN_` 前綴。** 英文稿檔名一律 `00_prologue`、`07_chapter_seven` 這種數字開頭，
  `chapter_index()` 認不出前綴就回 -1、呼叫端跳過該檔。
  中文版那套「第N回／尾聲」的中文名回退**不屬於這個 skill**，別從中文腳本搬過來——
  兩套各自獨立是這個專案的既定規則。
- **音頻靠 `--audio-suffix` 配對。** LRC 是 `00_prologue.lrc`，多聲版 MP3 是 `00_prologue_multi.mp3`，
  預設 `_multi`。要渲單聲版就換 `--audio-dir` 並把後綴傳空字串。
  找不到同名 MP3 會印 `跳過 NN：找不到 …` 而不是崩掉整批。
- **文件名帶章節標題**：取 LRC 的 `[ti:]`，經 `safe_name()` 去掉 `\ / : * ? " < > |`
  與首尾的點和空格（Windows 會靜默吃掉，導致檔名對不上）。英文標題常有 `—`、`;`，
  這些合法，會原樣留在檔名裡。
- **Git Bash 在 Windows 上會偶發啟動崩潰**（`add_item (..., ...) failed, errno 1`，
  退出碼 3221225477），背景任務跑著時特別容易撞。這是 shell 啟動層的問題，不是腳本錯，
  **重試即可**；撞掉後先確認沒有殘留 ffmpeg 行程。
- **幾個小時的長批次用 `Start-Process` 脫離執行**，並把 stdout/stderr 重導到
  `<work>/batch.log`、`batch.err`。好處是不會跟著 session 一起死，
  代價是**不會有完成通知**，要靠讀 log 判斷進度。

## 驗收

- **`--motion` 報「字幕區在變」先別急著重渲。** 抽樣點原本固定在 20.0s，
  撞上該章 20.11s 的字幕切換時，兩幀分屬兩條字幕，就是假陽性（第 03 章撞過一次）。
  現行 `sample_time()` 從 LRC 挑一條夠長的字幕、取其開始後 1s 取樣。
- **動差的正常區間**：聲波 8–33、字幕 ≤0.05。聲波 <1.0 才是真不動。
  靜音段（兩句之間）抽到會偏低，多換幾個時間點再判。
- **全書跑 `--decode` 要幾個小時**，跟渲染一樣脫離執行、重導 log。
