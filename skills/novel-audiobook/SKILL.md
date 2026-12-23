---
name: Novel Audiobook
description: 用一個主題從零生成繁體中文章回小說、多角色 MP3 有聲書與同步歌詞（LRC/SYLT），包含故事聖經、章回大綱、角色標註、配音、字幕、歌詞播放器與驗證。當使用者說「用這個主題寫一本小說並做成有聲書」、「novel audiobook」、「幫我生成章回小說＋有聲書」時使用。
---

# Novel Audiobook

把一個主題做成一本可聽的章回小說：故事聖經 → 章回大綱 → 全文 → 角色標註 → 多角色配音 → 同步歌詞 → 索引與歌詞播放器 → 驗證。

## 使用方式

使用者只要給主題。也可以直接輸入 `/novel 主題`。預設值如下，不要反問；主題裡有指定時才覆寫：

- 繁體中文，金庸說書體／章回體。
- 24 回正文 ＋ 楔子 ＋ 尾聲（共 26 單元）。
- 每回 2,000～2,500 字。
- 多角色 MP3，48 kbps，段間 0.25 秒、場景間 0.9 秒。
- 每回附 `.lrc`，MP3 內嵌 SYLT／USLT。
- 字幕：對白前加角色名，旁白不加，每行約 28 字。
- 產出 `index.html`、`lyrics.html`。

若使用者說「56 回」「12 回」或指定書名，照做。若只給主題，直接開工，不要停下來問。

## 環境需求

- Python 3.10 以上。
- 套件：`pip install -r requirements.txt`（`edge-tts`、`opencc-python-reimplemented`、`mutagen`、`imageio-ffmpeg`）。
- 需要網路才能使用 edge-tts；大量合成可能被限流。

## 專案位置

所有新專案放在目前工作區的 `projects/<書名或主題>-<時間>/`。技能腳本都在本 skill 的 `scripts/`。執行前先 `cd` 到本 skill 目錄（載入 skill 時會顯示 Base directory），或把命令中的 `scripts/...` 換成該目錄的絕對路徑。以下命令中的 `scripts/...` 都指這個資料夾。

## 流程

### 0. 建立專案

```bash
python scripts/init_project.py --theme "<主題>" --chapters 24
```

需要指定書名時加 `--title "<書名>"`；指定回數時改 `--chapters N`。命令會印出專案絕對路徑，記下來，後續用 `--project "<路徑>"`。

### 1. 寫故事聖經與大綱

先讀 `references/style-guide.md`。然後**完整填寫**：

- `故事/聖經.md`：一句話故事、主題、人物表、時間線、章回大綱、伏筆表、語言禁忌。
- `故事/章節概要.md`：每一單元的檔名、標題、一句話概要、結尾接點。
- `project.json` 的 `book_title` 與 `characters`。

人物表的 `代號` 只能使用 `project.json` 裡 `voices` 已有的鍵。主要人物一人一音；次要人物用 `G`／`W`／`X`／`Y`。`characters` 格式：

```json
"characters": {
  "人物名": {"code": "A", "aliases": ["別名", "稱呼"], "gender": "m"}
}
```

規則：

- 正文 24 回，加楔子、尾聲，共 26 個單元。
- 回目格式：`# 第一回　七字句　七字句`；楔子、尾聲只寫 `# 楔子`、`# 尾聲`。
- 時間線要寫出年份、年齡、季節；後文不得矛盾。
- 先決定結局與三個重大轉折，再排大綱。
- 每一回都要有具體事件，不要用「日常」或「鋪墊」單獨成回。

### 2. 寫全文

檔名固定：

```text
小說/00_楔子.md
小說/01_第一回.md
小說/02_第二回.md
...
小說/24_第二十四回.md
小說/25_尾聲.md
```

主代理先寫楔子、第一回、第二回與尾聲，確立語氣與結局。其餘章節用子代理分批寫，每批 4～6 回。每個子代理的提示必須包含：

- 專案路徑、`故事/聖經.md`、`故事/章節概要.md`、`references/style-guide.md`。
- 要寫的回數與暫定標題。
- 前兩回的檔案路徑，要求先讀再寫。
- 本回主要事件、出場人物、必須埋下／回收的伏筆、結尾鉤子。
- 2,000～2,500 字、繁體中文、全角標點、對白用「」。
- 「不要改聖經設定；不要寫作者按；寫完直接寫入指定檔名。」

每批完成後，主代理要讀一遍，修正前後矛盾，並把實際結尾補進 `故事/章節概要.md`。全部寫完後：

```bash
python scripts/check_novel.py --project "<專案>"
python scripts/compile_book.py --project "<專案>"
```

`check_novel.py` 只抓字數與標題格式；人物年齡、日期、因果仍要自己讀一遍。

### 3. 角色標註

先讀 `references/annotation-guide.md`。把 `project.json` 的人物與別名補齊，然後：

```bash
python scripts/auto_annotate.py --project "<專案>" --chapter all
python scripts/check_script.py --project "<專案>"
```

`auto_annotate.py` 會產生 `有聲書/script_NN.txt` 與 `script_NN.report.txt`。**不要直接跳過 report**：

- 先看 report 裡的「無提示」對白。
- 用子代理每批 4 回覆核：讀原章、script、report，**逐行對照原章**；report 只是提示，不是完整清單。
- 修正說話者代號。
- 只改代號，不改文字；對話外層「」去掉，敘述中的引號保留。
- 場景分隔線 `---` 要保留。
- 每批改完再跑 `check_script.py`，必須 `BAD 0`。

若人物多、對白密集，寧可多花一輪人工式覆核，也不要讓旁白和角色聲音亂跳。

### 4. 多角色配音

```bash
$env:TTS_CONCURRENCY="2"   # PowerShell
python scripts/tts.py --project "<專案>"
```

- 預設邊合成邊拼接，已存在的章節會跳過；要重做加 `--force`。
- 大量請求可能被 edge-tts 限流；保持併發 2，腳本已內建重試與退避。
- 一章約 5～20 分鐘，全書可能數小時。用背景命令跑，不要卡住主對話。
- 失敗後直接重跑；暫存檔會接續。
- 完成後看 `有聲書/manifest.json`。

### 5. 同步歌詞

```bash
python scripts/subtitles.py --project "<專案>"
```

- 預設直接從 MP3 音框與插入的靜音還原每段時間，不靠字數估算。
- 若音檔曾被重新編碼，會自動退回 `*_timing.json`（配音時寫下的時間表）。
- 產出同名 `.lrc`，並把 SYLT／USLT 嵌回 MP3。
- 要重做加 `--force`。

### 6. 索引與歌詞播放器

```bash
python scripts/make_site.py --project "<專案>"
```

產出 `有聲書/index.html` 與 `有聲書/lyrics.html`。`lyrics.html` 可直接選回播放，字幕自動高亮滾動，點字幕跳句。

### 7. 驗證

```bash
python scripts/verify.py --project "<專案>" --decode
```

必須看到 `BAD 0`。它會檢查：

- 每回 script、MP3、LRC 是否存在。
- MP3 標籤與能否解碼。
- LRC 時間戳是否遞增、是否超出音長。
- script 文字是否與原章一致（忽略引號與空白）。

有錯就修，不要回報完成。

### 8. 回報

回報以下內容：

- 專案絕對路徑。
- 書名、單元數、總字數、總時長。
- `小說/全書.md`、`有聲書/index.html`、`有聲書/lyrics.html` 的路徑。
- `verify.py` 的結果。
- 若有限流、重試或未解問題，如實說明。

## 子代理提示模板

寫章節：

```text
你在寫《<書名>》的第 <N> 回。先讀：
- <專案>/故事/聖經.md
- <專案>/故事/章節概要.md
- <專案>/references/style-guide.md（或 skill 內的 references/style-guide.md）
- 前兩回：<路徑1>、<路徑2>

本回標題：<標題>
主要事件：<...>
出場人物：<...>
必須埋下：<...>
必須回收：<...>
結尾鉤子：<...>

寫 2,000～2,500 字，繁體中文，全角標點，章回體，對白用「」。
不要改聖經設定，不要寫作者按。直接寫入 <專案>/小說/<檔名>.md。
```

覆核標註：

```text
讀 <專案>/小說/<章>.md 與 <專案>/有聲書/script_<NN>.txt、script_<NN>.report.txt。
只修說話者代號，不改任何文字。對話外層「」去掉，敘述中的引號保留。
不確定的對白依上下文判斷；真的無法判斷才用 G／W。
寫回 script_<NN>.txt，最後回報改了哪些行。
```

## 重要原則

- **先有大綱與結局，再寫正文。** 不要邊寫邊改世界觀。
- **時間、年齡、因果要能對上。** 每一回開頭的時間要與聖經時間線一致。
- **章回標題只在逗號處停頓。** 回目寫成 `書名。第X回，七字，七字。`。
- **標註一個字都不能增刪改。** 只去掉對話外層引號。
- **聲音不要撞。** 主要人物一人一音；同場兩個次要男性不要都用 `G`。
- **字幕時間要來自音檔。** 不要用「總長除以字數」硬切。
- **最後一定要跑 verify。** `BAD 0` 才算完成。

## 常見問題

- **edge-tts 回 403／限流**：把 `TTS_CONCURRENCY` 降到 1，等幾分鐘重跑；已完成的章節會跳過。
- **字幕對不上**：先確認 MP3 沒有被外部重新編碼；若重整過，確認 `*_timing.json` 還在，`subtitles.py` 會自動退回。
- **某回聲音不對**：改 `script_NN.txt` 的代號，再 `tts.py --chapter NN --force`，最後 `subtitles.py --chapter NN --force`。
- **字數不足**：不要灌水；補一個具體場景、衝突或選擇，讓人物付出代價。
- **回目太長**：保持兩個七字句；必要時換事件，不要硬塞。
- **播放器只吃 GBK**：`.lrc` 目前是 UTF-8；另存一份 GBK 給該播放器，MP3 內的 SYLT 不受影響。
