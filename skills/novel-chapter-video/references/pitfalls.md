# 踩過的坑

每條都是實際撞過、改掉之後才對的。改腳本前掃一遍。

## ffmpeg

- **這版 ffmpeg 不帶 ffprobe。** `imageio_ffmpeg` 的 essentials 建置只有 `ffmpeg`。
  時長從 `ffmpeg -hide_banner -i` 的 stderr 用 `Duration: (\d+):(\d+):(\d+\.\d+)` 摳出來，
  `check_video.py::probe_duration` 就是這樣寫的。別加 ffprobe 調用。
- **`-shortest` 留不住多餵的緩衝幀。** 管線是 Python 逐幀寫 stdin，ffmpeg 收到比音頻多的幀時
  不會在 `-shortest` 處停，實測視頻比音頻長 2–3 秒。必須同時給輸出側 `-t {limit}`。
- **`-tune stillimage` 會抹糊聲波。** 那是給純靜態圖的碼率調參，聲波改成逐幀 FFT 後必須拿掉，
  否則快速變化的細柱糊成一團。
- **`crop` 的 `w`/`h` 只在 init 求值一次**，不支援 `t`。所以進度線、播放頭這類随時間走的東西
  全在 Python 裡逐幀畫，不要用 ffmpeg filter 硬湊。
- **中文路徑要在 Windows 上跑：** ffmpeg 用 `cwd=_video_work` 啟動，ASS 只傳**裸檔名**
  （`subtitles=sub_00.ass:fontsdir=fonts`），其它路徑一律 `.resolve()`。
  直接傳絕對中文路徑給 subtitles filter 會出問題。
- **一個輸出只能有一個寫入者。** 兩條 ffmpeg 同時寫同一個 mp4 會把檔案寫壞（發生過）。
  批次就是一個迴圈順序跑，不要並發同一章。

## libass / 字幕

- **不幫中文智慧折行。** 沒有空格的整串中文，libass 不拆行，超寬就往兩側溢出畫面。
  行長必須在 Python 的 `wrap()` 裡自己保證 ≤ `LINE_CHARS`。
- **`Alignment 8`（頂部置中）** 才能讓字幕與聲波的間距恆定；用 2（底部置中）時
  `MarginV` 是距畫面底部的距離，多行字幕會往上長、頂穿聲波。
- **ASS 顏色是 `&HAABBGGRR`（BGR，反的）**，而且 alpha 是「透明度的反向」——`00` 全不透明、`FF` 全透。
  `&H78000000` 是 50% 透明度的黑邊。
- **`ScaledBorderAndShadow: yes` 要寫**，不然 `PlayResX/Y` 是豎屏 1080×1920 時
  描邊會按橫屏基准縮得看不見。
- **字型要放進 `<work>/fonts/`。** 腳本啟動就檢查裡面有沒有 `*.ttf`，沒有直接退出。
  `--font` 傳的是字型**名稱**（SimHei），檔案名是 `simhei.ttf`，libass 靠 fontconfig 讀目錄。

## 音頻 / 頻譜

- **歸一化不能只用全局 95 分位**，高頻會釘在地板上一整片不動；也不能只用每條自身，
  那會把頻譜傾斜抹平、看起來像一排整齊鋸齒。用 `local**0.65 × global**0.35`。
- **FFT 要分批**（腳本 `batch=512`）。16 分鐘的音頻在 25fps 下是兩萬多幀 × 1025 個 bin，
  一次 `rfft` 全塞會把記憶體吃穿。
- **`np.add.reduceat` 之後要 `/ counts`**，否則寬頻帶（高頻那幾條）天生比窄頻帶響。
- **頻帶邊界必須嚴格遞增**：`band_edges()` 先把 `searchsorted` 的結果 `clip`，
  再強制往後推，避免低頻那頭出現寬度 0 的頻帶（除零 → NaN → 整條聲波變黑）。

## 批次與檔案

- **`.part.mp4` 再改名。** 幾小時的批次中途被殺，留下的半截檔案會被 `--skip-existing`
  誤當成完成品跳過。寫完 `tmp.replace(out)` 才算存在；非零退出先 `tmp.unlink()`。
- **回數不同，尾聲章號不同**（24 回是 25，56 回是 57）。`epilogue_slot()` 從這批 LRC 算，
  不要寫死。注意要**先算 slot 再排序**，否則「尾聲」回 -1 會被排到全書最前面。
- **文件名帶章節標題**：取 LRC 的 `[ti:]`，經 `safe_name()` 去掉 `\ / : * ? " < > |`
  與首尾的點和空格（Windows 會靜默吃掉，導致檔名對不上）。
- **Git Bash 在 Windows 上會偶發啟動崩潰**（`add_item ("\??\C:\Program Files\Git", ...) failed, errno 1`，
  退出碼 3221225477），背景任務跑著時特別容易撞。這是 shell 啟動層的問題，不是腳本錯，
  **重試即可**；撞掉後先確認沒有殘留 ffmpeg 行程。
- **幾個小時的長批次用 `Start-Process` 脫離執行**，並把 stdout/stderr 重導到
  `_video_work/batch.log`、`batch.err`。好處是不會跟著 session 一起死，
  代價是**不會有完成通知**，要靠讀 log 判斷進度。
