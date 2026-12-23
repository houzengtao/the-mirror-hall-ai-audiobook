---
name: English WordPress Publish
description: 把本地英文 Markdown 文章或整本英文小說上傳到 WordPress（blog.hwzngroup.org 的英文分類 6 / Humanities），一篇一個帖子、用 <!--nextpage--> 自動分頁，含 Gutenberg 塊構建、逐字校驗、英文虛構聲明、CJK 語言攔截與發布後線上核對。當使用者說「上傳英文版到 WordPress」、「publish the English version」、「把這本書的英文版傳上去」「英文站發帖」時使用。中文稿請用 wordpress-book-publish（分類 10）。另可為中英對應文章寫入 hreflang 多語言 alternate 標籤（custom_hreflang_tags）；當使用者要求加 hreflang／多語言互鏈時使用。
---

# English WordPress Publish

把英文 `NN_*.md` 章節（或單一 md 檔）轉成一篇帶分頁的 WordPress 文章，發到**英文分類**。**構建與逐字校驗永遠先在本地跑完**，只有帶 `--yes` 才會碰伺服器。

與中文版的分工：同一台站、同一套憑據，只靠分類區分（英文 6／中文 10）。本 skill 預設 `--category 6`，並且會拦下中文稿。

## 腳本路徑

下面的命令都在 skill 目錄裡執行（先 `cd` 過去），因為工作目錄通常是書稿目錄：

- 全域：`<global-skills>\english-wordpress-publish`
- 專案鏡射：`<workspace>\.opencode\skills\english-wordpress-publish`

Qoder 端另有一份同內容的 skill（`<qoder-skills>\english-wordpress-publish`），那邊改用絕對路徑 `$SKILL/scripts/...`。`scripts/` 與 `references/` 各份必須逐字相同：

```bash
diff -rq "<qoder-skills>/english-wordpress-publish" "<global-skills>/english-wordpress-publish" -x SKILL.md -x __pycache__
```

## 使用方式

使用者給：章節目錄路徑（或單檔）、英文標題。缺語言時按目錄內容判斷：CJK 占比明顯就不是英文稿，改走 `wordpress-book-publish` 並在回報裡說明。

預設值：

- 一本書 = 一篇文章，章間 `<!--nextpage-->` 分頁；`--glob "[0-9][0-9]_*.md"`。
- 分類：`6`（Humanities，英文人文）。**只掛主題分類，不掛語言分類 23**。
- `--status publish`（但見「上線前要確認」）。
- 不注入虛構聲明（`--disclaimer` 預設空；《鏡廳》英文版的實際句子見 `references/english-markdown-pitfalls.md` 第 3 條）。
- 同名文章存在 → 更新它，不重複發帖；更新時不傳 categories，保留原分類。
- CJK 占比 >0.2% → `language_guard()` 中止。

## 環境需求

- Python 3.10 以上；Windows 一律 `python -X utf8`。
- `pip install -r requirements.txt`（`requests`、`markdown`）。
- 憑據不在本 skill 內，解析順序與「私有腳本能不能搬位置」見 `references/english-site-and-categories.md`。**不要把密鑰複製進 skill 或回報**。

## 流程

### 1. 連通與權限

```bash
python -X utf8 scripts/check_live.py --whoami
python -X utf8 scripts/check_live.py --categories
```

`--whoami` 失敗就不要往下走。`--categories` 用来确认分類 6 還活著、計數是否符合預期。

### 2. 本地構建 + 逐字校驗

```bash
python -X utf8 scripts/publish_book.py --root "<章節目錄>" --title "<English Title>" --dry-run --preview "<工作目錄>/_wp_preview.html"
```

印出 `逐字校驗 PASS｜章節檔 N｜分頁 N｜段落區塊 N｜bytes`；有少量中文引用會先印一行提示。任一頁與源文件不一致就中止，按 `references/english-markdown-pitfalls.md` 修構建或修正文，**不準放寬校驗**。第 1 條（年份段落變 `<ol>`）在英文稿最常見。

`--preview` 指到章節目錄以外（預設寫進 `<root>/_wp_preview.html` 會弄髒書稿目錄）；第 5 步要用同一路徑，核完刪掉。

要虛構聲明就加 `--disclaimer "<英文句子>"`，校驗會自動先剔掉聲明再比。

### 3. 上線前要確認

`--status publish` 對外人可見、可抓取。除非使用者在本輪已明確說過「發布／上線／publish／直接發」，否則先用 `--status draft` 上傳草稿並把 ID 與預覽報給使用者，或只交 `--dry-run` 結果等點頭。同名文章已存在時，更新會覆蓋線上內容，同樣屬於要確認的動作。

### 4. 上傳

```bash
python -X utf8 scripts/publish_book.py --root "<章節目錄>" --title "<English Title>" --status publish --yes --preview "<工作目錄>/_wp_preview.html"
```

腳本會：重建並複驗 → 語言攔截 → 找同名文章 → 命中則 `POST /posts/ID`（只改 content/status）→ 未命中則新建（帶 title 與 `categories:[6]`）→ 印 ID、狀態、分類、連結與第 2 頁 URL。

### 5. 發布後核對

```bash
python -X utf8 scripts/check_live.py --post <ID> --preview "<工作目錄>/_wp_preview.html"
```

必須看到：存庫分頁數 = 章數、上傳內容與站庫 `content.raw` **逐字一致**、渲染 `<ol>` 為 0、分類是 `[6]`、前端第 1／2／最後一頁**正文指紋 OK**。非 `publish` 狀態自動跳過前端抽檢。任一項不對就修重推，不要回報完成。

### 5.5 想實測寫入但不碰正式文章

用兩三章合成一篇草稿走完整條 POST 路徑，核完再刪：

```bash
python -X utf8 scripts/publish_book.py --root "<測試章節目錄>" --title "<可辨認的測試標題>" --status draft --yes
python -X utf8 scripts/check_live.py --post <ID> --preview "<測試章節目錄>/_wp_preview.html"
python -X utf8 scripts/delete_post.py --post <ID> --confirm-title "<可辨認的測試標題>"
```

`delete_post.py` 要標題逐字相符才動手，公開發布的文章還要額外加 `--yes`；刪完用 `check_live.py --find` 確認沒殘留，必要時 `--categories` 看 6 號計數有沒有回去。

不要用「探測性 POST」（例如改 `allow_redirects` 試端點）除錯——POST 到 `/posts` 一律會真的建出草稿。

### 6. 回報

- 站點、文章 ID、狀態、分類、連結、分頁 URL。
- 章數／分頁數／字節數／段落區塊數。
- 逐字校驗與線上複核結果（LOCAL==RAW、`<ol>`=0、分類 [6]）。
- 語言攔截有沒有觸發、是否更新了既有文章、憑據來源（路徑或 `env`，不含密鑰）。
- 未解問題照實說（限流、超時、分類疑慮）。


## hreflang（中英對應稿互鏈）

若本批文章在中文人文欄（分類 10 / Humanities-CN）有逐篇對應的版本，應為兩版加 hreflang，讓搜尋引擎辨識為同一篇的語言變體。站點已把 meta 鍵 `custom_hreflang_tags` 註冊為 REST 可寫，主題會將其輸出到文章 `<head>`。

本 skill 不產 manifest，直接用文章 ID 配對：

```bash
# pairs.json: {"pairs":[{"label":"01","zh-cn":<中文ID>,"en":<英文ID>}, ...]}
python -X utf8 scripts/set_hreflang.py --pairs-file pairs.json --dry-run
python -X utf8 scripts/set_hreflang.py --pairs-file pairs.json --apply --yes
python -X utf8 scripts/set_hreflang.py --pairs-file pairs.json --verify
```

ID 用 `check_live.py --find "<標題>"` 查回來，別用標題猜 slug。規則：每篇**只寫對方語言**的 alternate，不寫自身；再加一條 `x-default` 指向英文版——中文稿得到 `en` + `x-default`，英文稿得到 `zh-cn` + `x-default`。URL 取 REST `link` 欄位，兩篇互相指向才生效。只改 meta，不碰正文與分類。

`--verify` 同時比對存庫 meta**逐字一致**與前端 `<link rel="alternate">` **實際存在**，兩端都 OK 才算完成；「寫入成功」不代表主題已渲染。書稿分頁文章只指向第 1 頁的固定網址（REST `link` 欄位），不要在 hreflang 裡帶 `2/` 之類的分頁路徑。 完整規則與踩坑見 `references/english-site-and-categories.md`。

## 重要原則

- **源 markdown 零污染**：分頁塊、聲明、年份轉義只活在上傳字符串裡。改源文件會打破有聲書標註與全書匯總的逐字比對。
- **校驗不過就不上傳**：`verify` 中止是設計，不是故障。
- **冪等優先**：先查同名再決定更新或新建；標題要與線上逐字一致，否則會多出發帖。
- **未經同意不發布**，草稿是默認的安全姿態。
- **不跨語種亂掛分類**：中文稿走 `wordpress-book-publish`；語言判定結果要寫進回報。
- **不用代理解機構網路過濾**；連不上就說連不上，更不要關憑證驗證。

## 常見問題

- **`內文含 N 個中文字…這看起來是中文稿`**：語言攔截觸發。改用中文版 skill，或先翻成英文；別繞過檢查。
- **`--title` 打錯变成发了第二篇**：標題是精確匹配的依據。用 `check_live.py --find "<關鍵字>"` 找回兩篇 ID，留對的那篇，另一篇 `delete_post.py` 刪掉。
- **401／403**：憑據失效或應用密碼權限不足；`--whoami` 會先暴露。
- **`TLS 憑證驗證失敗…自簽名證書`**：網路側 TLS 攔截，不是代碼問題。**不要關驗證**，換出口或設 `WP_CA_BUNDLE=<ca.pem>`；本地 `--dry-run` 仍可用。
- **逐字校驗失敗，差異在 `&amp;`**：`plain()` 已有 `html.unescape`，改過就把 unescape 放回剝標籤之後。
- **站上少了整句、渲染多出 `<ol>`**：年份開頭段沒轉義，見 pitfall 1；重新 `--dry-run` 確認後 `--post ID` 重推。
- **上傳失敗且回帖是 HTML 404／5xx**：WordPress 自己會回 JSON 錯誤，回 HTML 代表請求沒進 WP——端點少寫 `/posts`，或被中間代理擋掉。先 `GET <base>` 看路由索引有沒有 `POST /wp/v2/posts`。
- **上傳 413／5xx**：先 `check_live.py --find` 確認寫入沒有再重推；不要循環重試。
- **第 2 頁開不出來**：確認存庫有 `<!--nextpage-->`、`link` 以 `/` 結尾（固定連結用 `<link>2/`，草稿是 `?p=ID&page=2`）。
