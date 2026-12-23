# Project Layout

```text
<book-slug>-<YYYYMMDD>/
  project.json                 # 書名、units、字數區間、gap、voices、專輯名
  story/
    bible.md                   # 一句話故事、人物表（含 code）、時間線、伏筆、禁忌
    outline.md                 # 每單元一行：檔名、口播標題、一句話概要、結尾鉤子
  chapters/
    00_prologue.md
    01_chapter_one.md
    ...
    NN_epilogue.md
  scripts/
    multi_NN.txt               # 多角色標註稿
    single_NN.txt              # 單旁白標註稿（文字必與 multi 相同）
  audio/
    NN_slug.mp3                # single 版章檔
    timings_single_NN_slug.json
    NN_slug.lrc / .srt
    multi/NN_slug.mp3          # multi 版章檔（audio_layout=subdir）
    multi/timings_multi_NN_slug.json
    multi/NN_slug.lrc / .srt
    <Book_Slug>_EN.mp3         # 全書單旁白合併版
    <Book_Slug>_MultiVoice.mp3 # 全書多角色合併版
    timings_combined_single.json / timings_combined_multi.json
    chapters_single.json / chapters_multi.json
    playlist_single.m3u / playlist_multi.m3u
  <Book_Slug>_EN.md            # compile_book.py 生成的閱讀版
```

## 階段產物

| 階段 | 寫入 |
|---|---|
| `init_project.py` | 目錄骨架、`project.json`、`story/` 模板 |
| 主代理寫正文 | `chapters/*.md` |
| `check_book.py` | 只讀，退出碼 |
| `compile_book.py` | `<Book_Slug>_EN.md` |
| 標註 | `scripts/multi_NN.txt`、`single_NN.txt` |
| `tts.py` | `audio/**.mp3` + `timings_*.json` + ID3 |
| `subtitles.py` | `.lrc`、`.srt`、SYLT/USLT |
| `combine.py` | 合併 MP3、`chapters_*.json`、`timings_combined_*.json`、`.lrc/.srt`、`.m3u` |
| `verify.py` | 只讀 |

## 命名

- 章檔 `NN_english_slug.md`，slug 用底線：`26_chapter_twenty_six.md`、`57_epilogue.md`。
- 序號必須從 `00` 連續，`check_book.py` 會抓斷號。
- `audio_layout` 為 `subdir` 時 multi 版進 `audio/multi/`，flat 時靠檔名區分（不建議，會撞名）。

## Gap 默認值（`project.json` 的 `gaps`）

| key | 值 | 用在哪 |
|---|---|---|
| `segment` | 0.28 | multi 段與段之間 |
| `segment_single` | 0.35 | single 段與段之間 |
| `section` | 1.0 | `---` 場景後 |
| `first` | 1.1 | 每章開頭 |
| `last` | 0.8 | 每章結尾 |
| `chapter` | 1.2 | 合併版章節之間 |

全書時長估算：約 1,500 詞/unit × 26 units ≈ 4.5–5.5 小時（旁白 -4% 速率）。
