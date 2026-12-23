# Markdown → Gutenberg: 實戰踩過的坑

這些都是這輪《鏡廳》/The Mirror Hall 58 章上線時真發生過的，不是推測。

## 1. 分頁塊只進上傳內容，源文件乾淨

`<!--nextpage-->` 必須包成 Gutenberg 塊：

```text
<!-- wp:nextpage -->
<!--nextpage-->
<!-- /wp:nextpage -->
```

寫回 `NN_*.md` 會污染有聲書標註與全書匯總（`compile_book.py`、`check_scripts.py` 的逐字比對全部會紅）。所以分頁塊只在 `build_pages.build()` 生成的上傳字符串裡存在，源 markdown 一個字符不動。

單頁文章（只有一個 md）不需要分頁塊，站上也只有一頁。

## 2. 年份開頭段落會被 markdown 吞掉

正文段落以 `1978. ` 這類「年份＋句點＋空格」開頭時，Python-Markdown 判成 `<ol start="1978">`，把年份連同整段語義一起吃掉，**站上看起來正常但少了字**。修法是在轉 HTML 前轉義：

```python
re.sub(r"^(\d{1,4})\.\s", r"\1\\. ", body, flags=re.M)
```

`build_pages.escape_year_lines()` 已做。上線後用 `check_live.py --post ID` 檢查渲染裡 `<ol>` 是否為 0。

注意：這個坑只在**轉 HTML** 時存在。標註稿、MP3、全書匯總 md 不受影響，不要在那裡轉義。

## 3. 逐字校驗要先反實體

比對時必須 `html.unescape()`，否則 `&` 在站庫裡存成 `&amp;`，會誤報不一致（當年 14 章全紅，根因就是這個）。`build_pages.plain()` 的順序是：去 HTML 註釋 → 去標籤 → `unescape` → 壓掉所有空白。

源文件比對時還要剔掉 `---` 場景線與 `#`、`**` 標記，它們在渲染裡變成了 `<hr>` 與 `<strong>`。

## 4. 段落要包成塊，漏的要兜住

Gutenberg 需要每個塊有 `<!-- wp:xxx -->` 註釋包裹。`html_to_blocks()` 用這一個正則掃全部頂層元素：

```python
r"<p>.*?</p>|<hr\s*/>|<h[1-6]>.*?</h[1-6]>|<blockquote>.*?</blockquote>"
```

- 匹配不到的殘留內容進 `<!-- wp:freeform -->`，寧可裸 HTML 也不可丟字（丟字會被第 3 條的逐字校驗抓出來，freeform 不會）。
- `<hr>` 一律包成帶 `has-alpha-channel-opacity` 的 separator 塊，與站上既有塊一致。
- 標題塊要寫成 `<!-- wp:heading {"level":2} -->` + `<h2 class="wp-block-heading">`，否則編輯器裡會被當自由 HTML，後續人工編輯容易崩。

## 5. 大請求

58 章約 295KB，`--dry-run` 生成 249 個段落塊。上傳 timeout 給到 600 秒；站上單次 413 或 5xx 時不要改成多頁循環重試（會在站上留半篇文章），先看 `check_live.py --find "<標題>"` 確認實際寫入狀態，再用 `--post ID` 精確重推。

若站點在機構網路後面被過濾，改用合規網路出口，**不要繞過機構過濾規則**。

## 6. 免責聲明

`--disclaimer` 預設為空，需要的語言自己傳。中文版：

```text
本書為虛構作品。人物、地名、機構皆經改寫，情節多有虛構，若有雷同，實屬巧合。
```

英文版（站庫 ID 3093 實際在用的句子，逐字抄回）：

```text
This is a work of fiction. Characters, place names, and institutions have been altered, and much of the plot is invented; any resemblance to real persons or events is purely coincidental.
```

聲明會進首頁、進逐字校驗（校驗時先剔掉再比），所以不會污染源文件比對結果。

## 7. 標題與狀態

- 標題裡的書名號、破折號原樣保留；站上搜索與精確比對都用純文字標題。
- 上傳後 `link` 是首頁，分頁 URL 是 `<link>2/`、`<link>3/`…；`check_live.py` 會自動抽首頁與第 2 頁，兩頁的 `page-links` 導航都要在。
