# 專案結構與指令

```text
projects/<書名>-<時間>/
├── project.json               # 書名、主題、回數、人物、聲音表
├── 故事/
│   ├── 聖經.md                # 唯一設定來源
│   ├── 章節概要.md            # 每回概要與結尾接點
│   └── 寫作進度.md
├── 小說/
│   ├── 00_楔子.md
│   ├── 01_第一回.md
│   ├── ...
│   ├── 25_尾聲.md
│   └── 全書.md
└── 有聲書/
    ├── script_00.txt          # 角色標註稿
    ├── script_00.report.txt   # 自動標註不確定的行
    ├── 00_楔子_多聲版.mp3
    ├── 00_楔子_多聲版.lrc
    ├── 00_楔子_timing.json    # 配音時寫下的時間表（備援）
    ├── manifest.json
    ├── index.html
    └── lyrics.html
```

## 指令順序

```bash
# 1. 建專案
python scripts/init_project.py --theme "<主題>" --chapters 24

# 2. 寫完小說後檢查、彙編
python scripts/check_novel.py --project "<專案>"
python scripts/compile_book.py --project "<專案>"

# 3. 角色標註
python scripts/auto_annotate.py --project "<專案>" --chapter all
python scripts/check_script.py --project "<專案>"

# 4. 配音（建議背景執行）
$env:TTS_CONCURRENCY="2"
python scripts/tts.py --project "<專案>"

# 5. 同步歌詞
python scripts/subtitles.py --project "<專案>"

# 6. 索引與歌詞播放器
python scripts/make_site.py --project "<專案>"

# 7. 驗證
python scripts/verify.py --project "<專案>" --decode
```

## 重做單章

```bash
python scripts/tts.py --project "<專案>" --chapter 03 --force
python scripts/subtitles.py --project "<專案>" --chapter 03 --force
python scripts/make_site.py --project "<專案>"
```

## 檔案命名

- 小說：`NN_第X回.md`，`00_楔子.md`，最後 `NN_尾聲.md`。
- 標註：`script_NN.txt`，編號與小說檔名前兩位一致。
- 音檔：`NN_第X回_多聲版.mp3`。
- 歌詞：與音檔同名 `.lrc`。

## 進度

`故事/寫作進度.md` 是給人看的勾選表；真正的完成標準是 `verify.py` 的 `BAD 0`。
