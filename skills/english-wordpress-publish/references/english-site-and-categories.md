# 英文版 WordPress：站點、分類與憑據

同一個站點（`blog.hwzngroup.org`）同時收中文與英文，英文版靠**分類**區分，不是靠另一台伺服器。本 skill 只往英文分類發。

## 端點與憑據

腳本不存任何密鑰。`wp_client.load_config()` 依序解析：

1. 環境變量 `WP_URL` / `WP_USER` / `WP_APP_PASSWORD`（三者齊備才生效，此時完全不讀私有腳本）。
2. 否則讀私有腳本（例：`<private-dir>/publish_to_wordpress_cn2.py`）裡的 `wp_url` / `wp_user` / `wp_password` / `category_id`。路徑可用環境變量 `WP_REF_SCRIPT` 覆寫。

**那個私有腳本要搬位置時**：改環境變量即可，別動 skill。兩條路都拿不到就直接報錯退出並印出它查找的路徑，不會用假憑據去試。要拆成獨立的憑據檔，必須湊齊四項：`wp_url` / `wp_user` / `wp_password` 得是**雙引號字串**（正則不認單引號），且 `category_id = <純數字>` 也要存在——少一項就被判「找不到憑據」，即使三個密鑰都在。

**不要把憑據複製進 skill、正文、日誌或回報裡**；需要說明來源時只印 `load_config()['source']`（它是路徑或 `env`，不含密鑰）。

先跑 `python -X utf8 <skill>/scripts/check_live.py --whoami`（`<skill>` 是 skill 目錄絕對路徑）確認連通與權限。主機名不寫死在 skill 裡，以 `--whoami` 印出的 API base 為準。

### TLS 攔截

`--whoami` 報「憑證鏈裡出現自簽名證書」時，是當前網路做了 TLS 攔截（校園網常見），不是站點或代碼壞了。合規做法只有兩條：換到不攔截的網路出口，或取得該網路的可信根證書並設 `WP_CA_BUNDLE` / `REQUESTS_CA_BUNDLE`。腳本**不提供** `verify=False`。攔截期間 `--dry-run` 照常可用。

## 分類（2026-11-03 實時抓取）

站上是「主題 × 語言」兩套分類並行：

| 用途 | ID | slug | 站內計數 |
|---|---|---|---|
| **英文主題分類：人文** | **6** | `humanities` | 1 |
| 英文主題分類：科技 | 5 | `technology` | 0 |
| 英文主題分類：新聞 | 7 | `news` | 0 |
| 語言分類：English | 23 | `en` | 0 |
| 中文主題分類：人文（本 skill 不用） | 10 | `humanities-cn` | 6 |
| 語言分類：Chinese（本 skill 不用） | 24 | `cn` | 44 |

慣例（取自既有英文文章 ID 3093）：**只掛主題分類 6，不掛語言分類 23**。這是使用者 2026-11-02 明確決定的，別自作主張補掛。要換主題就問使用者，別按字面猜。

其他語種另有 French 22 / German 25 / Spanish 26 與對應的 `*-france`／`*-german`／`*-span` 主題分類；那些語種不歸本 skill 管，先確認再發。

## 連結結構

- 英文文章落在 `/humanities/<slug>/`，中文在 `/cn/humanities-cn/<slug>/`。
- slug 由標題生成，全小寫連字號；`link` 以 `/` 結尾，所以分頁 URL 是 `<link>2/`。
- 草稿連結是 `?p=ID`，分頁只能 `&page=N`（`page_url()` 已處理，別手拼 `<link>2/`）。
- 分頁導航由主題端生成，REST 看不到；站上英文全本實測每頁印 57 條頁碼連結。

## 冪等與狀態

- `publish_book.py` 按標題**精確**匹配（覆蓋 `publish,draft,pending,private,future`），命中就更新那個 ID 的 content/status，不會重複發帖。新建時才帶 `title` 與 `categories`。
- 更新已有文章時**不傳 categories**，保留原分類——避免把英文文章誤掛到中文分類。
- `--status` 預設 `publish`，對外可見。**未經使用者本輪明確同意，先用 `--status draft` 或只跑 `--dry-run`**。

## 發布後核對

```bash
python -X utf8 <skill>/scripts/check_live.py --post <ID> --preview <工作目錄>/_wp_preview.html
```

會印：狀態、分類、存庫 `<!--nextpage-->` 數、渲染 `<p>/<h2>/<ol>` 數、上傳內容與站庫 `content.raw` 逐字比對；`publish` 的文章再抓前端第 1／2／最後一頁，用每頁正文前 60 字指紋確認內容真的落在對應頁。分頁導航由主題生成、部分主題不輸出 `page-links`，所以指紋才是可靠判據。

`<ol>` 不為 0 是危險信號：英文裡 `1978. The construction site.` 這類年份開頭段落被當成有序列表，整段已被吞掉。

## hreflang（中英雙語互鏈）

- meta 鍵：`custom_hreflang_tags`（伺服端已註冊為 REST 可寫 string），主題輸出到 `<head>`。
- 寫入端點：`POST /wp-json/wp/v2/posts/<id>`，body `{"meta":{"custom_hreflang_tags":"<link ...>\n<link ...>"}}`。
- 本站參考實作：`<private-dir>/Write_hreflang.py`（5 語版）；本 skill 只用中英兩語。
- 語言碼：中文 `zh-cn`、英文 `en`；`x-default` 固定指向英文版。
- 每篇只寫對方語言 + `x-default`，**不寫自身語言**；中文稿 `en`+`x-default`，英文稿 `zh-cn`+`x-default`。
- 對應欄位：中文人文欄（分類 10 / Humanities-CN）。ID 由本 skill 發布回報或 `check_live.py --find` 查得；URL 用 REST `link`，不要用標題拼 slug。
- `scripts/set_hreflang.py`：`--pairs-file pairs.json`（格式 `{"pairs":[{"label":"01","zh-cn":ID,"en":ID}, ...]}`）→ `--dry-run` → `--apply --yes` → `--verify`。
- 另一種來源 `--from-manifests <中文tag> <英文tag>` 只適用於會產 `manifest.json` 的 `wordpress-tech-publish`；本 skill 沒有 manifest，一律用 `--pairs-file`。
- 踩坑：manifest 在 `%TEMP%` 會被清理；配對鍵必須是 `zh-cn` / `en` 規範語言碼；書稿分頁只指向第 1 頁；寫入後必須查前端是否真的輸出 `<link>`；API 之間留 0.5 秒延時。
