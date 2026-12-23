# YouTube upload samples / YouTube 上傳範例

This folder mirrors the two upload scripts used by the project:

- `en/` — `Book` channel (English edition)
- `zh-Hant/` — 讀書頻道 (Chinese edition)

Each folder has:

- `upload_all.py` — resumable uploader built on the YouTube Data API. It creates a playlist, uploads each row of `chapters.csv`, saves progress in `upload_state.json`, and handles quota/rate-limit errors.
- `chapters.csv` — **only the first two units**, with file paths rewritten to the repository's `media/video/...` layout.
- `client_secrets.json.example` — placeholder for your own Google Cloud OAuth desktop-client file.

## What is intentionally missing

- `client_secrets.json`, `token.json`, and `upload_state.json` — these are credentials/state and are excluded by `.gitignore`. Never commit them.
- The full 58-row upload tables and full summaries.
- The original `make_chapters.py` helpers, which depended on private local directories and the full 58-chapter summary files.

## Try the samples

The two sample MP4s for each language are attached to the GitHub Release **`v1.0-samples`** (they are larger than GitHub's 100 MB per-file Git limit). Download them into the repository root as:

```text
media/video/en/the-mirror-hall-en-00-prologue.mp4
media/video/en/the-mirror-hall-en-01-chapter-one.mp4
media/video/zh-Hant/the-mirror-hall-zh-hant-00-prologue.mp4
media/video/zh-Hant/the-mirror-hall-zh-hant-01-chapter-one.mp4
```

Then run from the repository root:

```bash
python -X utf8 automation/youtube/en/upload_all.py --check
python -X utf8 automation/youtube/en/upload_all.py
```

or, for Chinese:

```bash
python -X utf8 automation/youtube/zh-Hant/upload_all.py --check
python -X utf8 automation/youtube/zh-Hant/upload_all.py
```

The first real upload opens a browser for Google OAuth. Put your own `client_secrets.json` next to `upload_all.py` first. The scripts deliberately default to `unlisted`; review them before changing to public.

> 這兩個資料夾保留專案原本的 YouTube 上傳程式，只節錄前兩單元的 `chapters.csv`。`client_secrets.json`、`token.json` 與 `upload_state.json` 不隨倉庫分發。先將 Release 的 MP4 下載到 `media/video/...`，再從倉庫根目錄執行；第一次執行會開啟瀏覽器完成 Google OAuth。
