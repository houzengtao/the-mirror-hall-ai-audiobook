# 英文稿上傳的坑（都是真實踩過的）

按踩過的順序排，前兩條會真的吃字。

## 1. 年份開頭的段落被吞成有序列表

英文稿裡 `1978. The construction site.`、`1990. Manhattan…` 這類「年份 + 句點 + 空格」開頭的段落，Python-Markdown 會解析成 `<ol start="1978">`，正文裡的年份句子整段消失。《鏡廳》英文版一次中了 14 章。

`build_pages.escape_year_lines()` 把句點轉義成 `\.` 來避免，構建期才生效，源文件不動。驗收看兩處：`check_live.py` 印出的 `<ol>` 必須是 0，而且逐字比對要一致——**只看不見 `<ol>` 不夠，正文少字才是實質損害**。

同型問題：行首 `1.` `2.` 手打編號段（真列表要用 markdown 列表語法，別靠手打數字）。

## 2. 逐字校驗的差異常在 `&amp;`

`plain()` 的順序是「去註解 → 去標籤 → `html.unescape` → 折空白」。少了 unescape，`&` 在站庫 raw 裡是 `&amp;`，比對會假性失敗。自己改過 `plain()` 就把 unescape 放回剝標籤之後。

## 3. 英文免責聲明要逐字沿用

`--disclaimer` 預設空。《鏡廳》英文版首段實際線上文本是：

```text
This is a work of fiction. Characters, place names, and institutions have been altered, and much of the plot is invented; any resemblance to real persons or events is purely coincidental.
```

重推 3093 必須逐字用這串（連字符、分號都在），否則校驗先剔聲明會剔不掉、判成不一致。書的英文標題也是：`The Mirror Hall: A Novel of Names and Power (Prologue to Epilogue, Full Novel)`——`--title` 打錯就變成新建第二篇，冪等靠標題精確匹配。

通用版英文聲明（新書可用）：

```text
This is a work of fiction. Names, characters, places and incidents are products of the author's imagination or are used fictitiously.
```

## 4. 排版字符本身不是問題

彎引號 `’ “ ”`、破折號 `—`、省略號 `…` 在 `<p>` 裡是普通字元，逐字比對（走 `plain()`）不會因為它們報差異。真出差異時先懷疑第 1、2 條，再懷疑源文件被改過。

## 5. 區塊切分只認四種外殼

`build_pages.PART` 的正則是 `<p>.*?</p>|<hr\s*/>|<h[1-6]>.*?</h[1-6]>|<blockquote>.*?</blockquote>`。落在外面的內容進 `<!-- wp:freeform -->` 兜底，仍會原樣上站但不會被 Gutenberg 當區塊編輯。英文稿常見觸發者：手寫 `<div>`、`<figure>`、行內註解。看到 freeform 區塊數在漲就回头查源文件。

## 6. 章標題與序號

章節目錄用 `NN_*.md`，`--glob "[0-9][0-9]_*.md"`；`00_` 是 prologue／楔子、`57_` 之類結尾是 epilogue，都算正常章。文件第一行 `# ...` 會變成 `<h2>` 章題（站上 58 頁對應 58 個 `<h2>`）。沒有一級標題的檔也能發，只是那頁沒有章題。

一本書發多篇時把 glob 收窄到單檔：`--glob "07_*.md"`。

## 7. 大請求

全本英文 58 章上傳是 ~1 MB 內容、近萬區塊，腳本用 `timeout=600`。413／5xx 先跑 `check_live.py --find "<標題>"` 確認有沒有寫進去，再決定重推；**不要循環重試**，也不要拿探測性 POST 除錯（POST 到 `/posts` 一律真的建草稿）。

## 8. 中文稿誤闖英文分類

`publish_book.py` 的 `language_guard()` 在 build+verify 之後攔：正文 CJK 占比 >0.2% 就中止並指回中文版 skill（實測中文全本 76.9% 被拦下、退出碼 1）。英文稿裡引用少量中文（人名的中文寫法、引文）會印提示後放行。這是攔「發錯語種書單」的，不是語言警察——要真發混語種的文章，用 `wordpress-book-publish` 並自己指定 `--category`。
