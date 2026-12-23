# Server, Credentials and Categories

## 端點與憑據

腳本不存任何密鑰。`wp_client.load_config()` 依序解析：

1. 環境變量 `WP_URL` / `WP_USER` / `WP_APP_PASSWORD`（三者齊備才生效）。
2. 否則讀私有腳本（例：`<private-dir>/publish_to_wordpress_cn2.py`）裡的 `wp_url` / `wp_user` / `wp_password` / `category_id`。路徑可用環境變量 `WP_REF_SCRIPT` 覆寫。

兩條路都拿不到就直接報錯退出，不會用假憑據去試。**不要把憑據複製進 skill、正文、日誌或回報裡**；需要說明來源時只印 `load_config()['source']`（它是路徑或 `env`，不含密鑰）。

先跑 `python -X utf8 <skill>/scripts/check_live.py --whoami`（`<skill>` 是 skill 目錄的絕對路徑，見 SKILL.md）確認連通與權限，再決定要不要上傳。主機名不寫死在 skill 裡，以 `--whoami` 印出的 API base 為準。主機名不寫死在 skill 裡，以 `--whoami` 印出的 API base 為準。

### TLS 攔截

`--whoami` 報「憑證鏈裡出現自簽名證書」時，是當前網路做了 TLS 攔截，不是站點或代碼壞了。合規做法只有兩條：換到不攔截的網路出口，或拿到該攔截網路的可信根證書並設 `WP_CA_BUNDLE` / `REQUESTS_CA_BUNDLE`。腳本**不提供** `verify=False`，那等於把應用密碼送給中間人。攔截期間 `--dry-run` 照常可用，上傳留到網路正常時再做。

## 分類

`category_id` 是按語言分的，不是按書分的。已知：

| 語言 | 分類 ID | 由來 |
|---|---|---|
| 繁體中文 | 10 | `publish_to_wordpress_cn2.py` 的默認值 |
| 英文 | 6 | 同一站點的英文人文分類 |

拿不準就查實時表：

```bash
python -X utf8 <skill>/scripts/check_live.py --categories
```

**上傳前先確認分類**：發錯語言的分類，讀者看到的是錯語種書單， corrections 要人工改。新建文章必須顯式給 `--category`；更新已有文章時不傳 `categories`，保留原分類。

## 冪等與狀態

- `publish_book.py` 預設按標題精確匹配站上的文章（覆蓋 `publish,draft,pending,private,future` 五種狀態），命中就 **更新該 ID 的內容與狀態**，不會重複發帖。
- 標題匹配是去標記後逐字比對，Gutenberg 會在 `title.rendered` 裡包標記，`search` 參數只做模糊召回，最終以精確比對裁決。
- 確定要另開一篇時才用 `--force-new`；要繞過查找直接指定目標用 `--post ID`。
- `--status` 預設 `publish`。上線內容對公眾可見，**未經使用者明確同意先用 `--status draft` 或只跑 `--dry-run`**。

## 發布後核對

```bash
python -X utf8 <skill>/scripts/check_live.py --post <ID> --preview <工作目錄>/_wp_preview.html
```

它會印：狀態、分類、存庫 `<!--nextpage-->` 數、渲染出的 `<p>/<h2>/<ol>` 數、上傳內容與站庫 `content.raw` 的逐字比對；對 `publish` 的文章再抓前端第 1／2／最後一頁，用每頁正文前 60 字的指紋確認「這一頁真的是這一頁」。分頁導航由主題生成、REST 看不到，而且部分主題根本不輸出 `page-links`，所以指紋才是可靠的判據。

`<ol>` 不為 0 是危險信號：年份開頭段落被當成有序列表，正文已被吞。

## hreflang（中英雙語互鏈）

- meta 鍵：`custom_hreflang_tags`（伺服端已註冊為 REST 可寫 string），主題輸出到 `<head>`。
- 寫入端點：`POST /wp-json/wp/v2/posts/<id>`，body `{"meta":{"custom_hreflang_tags":"<link ...>\n<link ...>"}}`。
- 本站參考實作：`<private-dir>/Write_hreflang.py`（5 語版）；本 skill 只用中英兩語。
- 語言碼：中文 `zh-cn`、英文 `en`；`x-default` 固定指向英文版。
- 每篇只寫對方語言 + `x-default`，**不寫自身語言**；中文稿 `en`+`x-default`，英文稿 `zh-cn`+`x-default`。
- 對應欄位：英文人文欄（分類 6 / Humanities）。ID 由本 skill 發布回報或 `check_live.py --find` 查得；URL 用 REST `link`，不要用標題拼 slug。
- `scripts/set_hreflang.py`：`--pairs-file pairs.json`（格式 `{"pairs":[{"label":"01","zh-cn":ID,"en":ID}, ...]}`）→ `--dry-run` → `--apply --yes` → `--verify`。
- 另一種來源 `--from-manifests <中文tag> <英文tag>` 只適用於會產 `manifest.json` 的 `wordpress-tech-publish`；本 skill 沒有 manifest，一律用 `--pairs-file`。
- 踩坑：manifest 在 `%TEMP%` 會被清理；配對鍵必須是 `zh-cn` / `en` 規範語言碼；書稿分頁只指向第 1 頁；寫入後必須查前端是否真的輸出 `<link>`；API 之間留 0.5 秒延時。
