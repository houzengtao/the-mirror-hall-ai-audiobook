---
name: WordPress Book Publish
description: 把本地 Markdown 文章或整本小說上傳到 WordPress 服務器（中文／繁體稿，分類 10），一篇一個帖子、用 <!--nextpage--> 自動分頁，含 Gutenberg 塊構建、逐字校驗、虛構聲明與發布後線上核對。當使用者說「上傳到 WordPress」、「發布到伺服器」、「把這本書傳上去」、「wordpress publish」「分頁上傳」時使用。英文稿請改用 english-wordpress-publish（分類 6）。有聲書生成請用 novel-audiobook / english-novel-audiobook。另可為中英對應文章寫入 hreflang 多語言 alternate 標籤（custom_hreflang_tags）；當使用者要求加 hreflang／多語言互鏈時使用。
---

# WordPress Book Publish

把 `NN_*.md` 章節（或單一 md 檔案）轉成一篇帶分頁的 WordPress 文章並上傳。**構建與逐字校驗永遠先在本地跑完**，只有帶 `--yes` 才會碰伺服器。

## 腳本路徑

下面的命令都在 skill 目錄裡執行（先 `cd` 過去），因為工作目錄通常是書稿目錄：

- 全域：`<global-skills>\wordpress-book-publish`
- 專案鏡射：`<workspace>\.opencode\skills\wordpress-book-publish`

Qoder 端另有一份同內容的 skill（`<qoder-skills>\wordpress-book-publish`），那邊改用絕對路徑 `$SKILL/scripts/...`。三份的 `scripts/` 與 `references/` 必須一致：

```bash
diff -rq "<qoder-skills>/wordpress-book-publish" "<global-skills>/wordpress-book-publish" -x SKILL.md -x __pycache__
```

## 使用方式

使用者給：章節目錄路徑（或單檔）、文章標題、語言。缺語言時按目錄內容判斷（含 CJK → 中文，否則英文），判斷結果要在回報裡寫明。

預設值：

- 一本書 = 一篇文章，章間用 `<!--nextpage-->` 分頁；`--glob "[0-9][0-9]_*.md"`。
- 分類：繁體中文 `10`。英文稿不該由本 skill 發，改用 `english-wordpress-publish`（分類 `6`）；只在使用者明確要求時才用 `--category 6` 發英文。
- `--status publish`（但見下面「上線前要確認」）。
- 不注入虛構聲明（`--disclaimer` 預設空）。
- 同名文章存在 → 更新它，不重複發帖。

## 環境需求

- Python 3.10 以上；Windows 一律 `python -X utf8`。
- `pip install -r requirements.txt`（`requests`、`markdown`）。
- 憑據不在本 skill 內，解析順序見 `references/server-and-categories.md`。拿不到就照腳本提示補環境變量或 `WP_REF_SCRIPT`，**不要把密鑰複製進 skill 或回報**。

## 流程

### 1. 連通與權限

```bash
python -X utf8 scripts/check_live.py --whoami
python -X utf8 scripts/check_live.py --categories
```

`--whoami` 失敗就不要往下走。分類表用来确认语言对应的 ID 還活著。

### 2. 本地構建 + 逐字校驗

```bash
python -X utf8 scripts/publish_book.py --root "<章節目錄>" --title "<文章標題>" --category 10 --dry-run
```

印出 `逐字校驗 PASS｜章節檔 N｜分頁 N｜段落區塊 N｜bytes` 與預覽檔路徑。任一頁與源文件不一致就直接中止，這時按 `references/markdown-pitfalls.md` 修構建或修正文，**不準放寬校驗**。

`--preview` 指到章節目錄以外（預設寫進 `<root>/_wp_preview.html` 會弄髒書稿目錄）；第 5 步要用同一路徑，核完刪掉。

要虛構聲明就加 `--disclaimer "<句子>"`；校驗會自動先剔掉聲明再比。

### 3. 上線前要確認

`--status publish` 是對外可見、他人可抓取的動作。除非使用者在本輪已明確說過「發布／上線／publish／直接發」，否則：

- 先用 `--status draft` 上傳草稿，把預覽與 ID 報給使用者；或
- 只交 `--dry-run` 結果，等使用者點頭。

同名文章已存在時，更新會覆蓋線上內容，同樣屬於要確認的動作。

### 4. 上傳

```bash
python -X utf8 scripts/publish_book.py --root "<章節目錄>" --title "<文章標題>" --category 10 --status publish --yes
```

腳本會：重建並複驗 → 找同名文章 → 命中則 `POST /posts/ID`（只改 content/status）→ 未命中則新建（帶 title/categories）→ 印 ID、狀態、分類、連結與第 2 頁 URL。

### 5. 發布後核對

```bash
python -X utf8 scripts/check_live.py --post <ID> --preview "<章節目錄>/_wp_preview.html"
```

必須看到：存庫分頁數 = 章數、上傳內容與站庫 `content.raw` **逐字一致**、渲染 `<ol>` 為 0、前端第 1／2／最後一頁的**正文指紋 OK**（腳本把 raw 按 nextpage 切頁，取每頁前 60 字比對，能抓出「導航在但內容是錯頁」）。非 `publish` 狀態會自動跳過前端抽檢。任一項不對就修重推，不要回報完成。

### 5.5 想實測寫入但不碰正式文章

用兩三章合成一篇草稿走完整條 POST 路徑，核完再刪：

```bash
python -X utf8 scripts/publish_book.py --root "<測試章節目錄>" --title "<可辨認的測試標題>" --category 10 --status draft --yes
python -X utf8 scripts/check_live.py --post <ID> --preview "<測試章節目錄>/_wp_preview.html"
python -X utf8 scripts/delete_post.py --post <ID> --confirm-title "<可辨認的測試標題>"
```

`delete_post.py` 一定要標題逐字相符才動手，公開發布的文章還要額外加 `--yes`；刪完用 `check_live.py --find` 確認站上沒殘留，必要時 `--categories` 看計數有沒有回去。

不要用「探測性 POST」（例如改 `allow_redirects` 試端點）來除錯——POST 到 `/posts` 一律會真的建出草稿。除錯寫入路徑只走上面這三行。

### 6. 回報

- 站點、文章 ID、狀態、分類、連結、分頁 URL。
- 章數／分頁數／字節數／段落區塊數。
- 逐字校驗與線上複核結果（LOCAL==RAW、`<ol>`=0）。
- 是否更新了既有文章、憑據來源（路徑或 `env`，不含密鑰）。
- 未解問題照實說（限流、超時、分類疑慮）。


## hreflang（中英對應稿互鏈）

若本批文章在英文人文欄（分類 6 / Humanities）有逐篇對應的版本，應為兩版加 hreflang，讓搜尋引擎辨識為同一篇的語言變體。站點已把 meta 鍵 `custom_hreflang_tags` 註冊為 REST 可寫，主題會將其輸出到文章 `<head>`。

本 skill 不產 manifest，直接用文章 ID 配對：

```bash
# pairs.json: {"pairs":[{"label":"01","zh-cn":<中文ID>,"en":<英文ID>}, ...]}
python -X utf8 scripts/set_hreflang.py --pairs-file pairs.json --dry-run
python -X utf8 scripts/set_hreflang.py --pairs-file pairs.json --apply --yes
python -X utf8 scripts/set_hreflang.py --pairs-file pairs.json --verify
```

ID 用 `check_live.py --find "<標題>"` 查回來，別用標題猜 slug。規則：每篇**只寫對方語言**的 alternate，不寫自身；再加一條 `x-default` 指向英文版——中文稿得到 `en` + `x-default`，英文稿得到 `zh-cn` + `x-default`。URL 取 REST `link` 欄位，兩篇互相指向才生效。只改 meta，不碰正文與分類。

`--verify` 同時比對存庫 meta**逐字一致**與前端 `<link rel="alternate">` **實際存在**，兩端都 OK 才算完成；「寫入成功」不代表主題已渲染。書稿分頁文章只指向第 1 頁的固定網址（REST `link` 欄位），不要在 hreflang 裡帶 `2/` 之類的分頁路徑。 完整規則與踩坑見 `references/server-and-categories.md`。

## 重要原則

- **源 markdown 零污染**：分頁塊、聲明、年份轉義只活在上傳字符串裡。改源文件會打破有聲書標註與全書匯總的逐字比對。
- **校驗不過就不上傳**：`verify` 中止是設計，不是故障。
- **冪等優先**：先查同名再決定更新或新建，避免站上出現兩本一樣的書。
- **未經同意不發布**，草稿是默認的安全姿態。
- **不用代理解機構網路過濾**；連不上就說連不上。

## 常見問題

- **401／403**：憑據失效或應用密碼權限不足；`--whoami` 會先暴露這個問題。
- **`TLS 憑證驗證失敗…自簽名證書`**：當前網路在做 TLS 攔截（校園網／代理常見），不是代碼問題。**不要關驗證**，換出口或設 `WP_CA_BUNDLE=<ca.pem>`。全站只有這一處會中斷，本地 `--dry-run` 仍可用。
- **`--find` 查得到但 `--post` 讀不到**：權限或 ID 打錯，用 `check_live.py --find "<標題>"` 取回正確 ID。
- **逐字校驗失敗，差異在 `&amp;`**：`plain()` 已有 `html.unescape`；若自己改過，把 unescape 放回去標籤之後。
- **站上少了整句、渲染多出 `<ol>`**：年份開頭段沒轉義，見 pitfall 2；重新 `--dry-run` 確認後 `--post ID` 重推。
- **上傳失敗且回帖是一段 HTML 404／5xx 頁**：WordPress 自己會回 JSON 錯誤，回 HTML 代表請求沒進 WP——要嘛端點少寫了 `/posts`（POST 目標是 `<base>/posts`），要嘛被中間代理擋掉。先 `GET <base>` 看路由索引裡 `/wp/v2/posts` 的 methods 有沒有 POST，再決定修哪裡。
- **上傳 413／5xx**：先看 `check_live.py --find` 確認寫入沒有，再重推；不要盲目循環重試。
- **想一本書發成多篇**：把 `--glob` 收窄到一個檔案（`--root <dir> --glob "07_*.md"`，或 `--root` 直接指到該 md），就是單篇文章發布，仍建議加 `--yes` 前的 dry-run。
- **中文亂碼**：Windows 用 `python -X utf8`，預覽檔以 UTF-8 寫入；站上 editor 用 `context=edit` 取回的應是原文。
