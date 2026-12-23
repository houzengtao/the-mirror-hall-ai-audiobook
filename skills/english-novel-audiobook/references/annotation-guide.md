# Annotation Guide（標註稿）

標註稿是把正文轉成多角色配音輸入的中間檔。它是**逐字轉寫**，不是改寫：除了拿掉對白的成對引號，一個字符都不許增刪。

## 檔案

- `scripts/multi_NN.txt` — 多角色版，每個角色用自己的聲線。
- `scripts/single_NN.txt` — 單旁白版，全部由 `n` 讀（`tts.py --mode single` 會忽略 code，但仍需要 code 來判斷是否加引號）。
- `NN` 必須與 `chapters/NN_*.md` 對齊。

## 行格式

```text
TITLE|Chapter One — The Smell of Cement; A King in the Cradle
n|The baby weighed a little over nine pounds and had a voice on him.
D|Sir, you can’t come in here in work boots.
n|He looked down at his boots. 0.06
D|These aren’t work boots. These are my feet.
---
n|Twenty years later, the same man stood in a glass lobby.
```

- `TITLE|<目次>`：必須是首行。合成時讀成 `"<Book Title>. <目次>."`，也就是每章開口的書名報號。
- `code|text`：一段一個 code。
- `code|0.06|text`：第二段之後的間隔秒數（會蓋掉預設 0.28s），只在需要停頓包袱時用。
- `---` 單獨成行：場景分隔。它會把**前一段**的尾部間隔改成 1.0s。不要寫成 `n|---`。
- 空行、markdown、註釋都不允許；解析器會直接報錯。

## 硬性規則

1. **一個正文段落 = 一個標註段**。順序一致，不合併、不拆散、不改順序。
2. 對白段去掉外層 `“ ”`，TTS 才不會讀出「引號」；字幕端由 `subtitles.py` 自動加回。對白**內部**的引號保留。
3. 旁白段原樣保留（包括標點、撇號、em dash）。
4. 敘述與對白不得混在同一段。若正文出現 `He turned. “Leave.”` 這種混排，**改正文**（拆成兩段）再標註，不要拆標註行——逐字比對靠的是一段對一段。
5. 只用 `project.json` 的 `voices` 裡存在的 code。大小寫敏感，`d` 和 `D` 是兩個人。
6. `n` 只給旁白。任何有人開口說話的段落都不能掛 `n`。

## 歸屬判斷（英文）

- 有倒裝標籤的（`said Moore`、`asked the nurse`）：說話者是標籤裡的名詞。
- 正裝標籤（`Moore said`）同理，但注意 `Moore told the nurse that…` 是間接引語，屬旁白。
- 無標籤對白：看緊接的動作 beat 的主語；再看交錯規則（同一場戲 A/B 輪流）。
- 代詞指代取**最近一個作主語的人名**，排除 `a young nurse`、`the voice on TV` 這種假主語。
- 否定句之後的 `he said` 常指對方（`White didn’t answer. “You don’t know either,” he said.` → 後者是 White 的話要留意，屬白名單式人工判斷）。
- 真的判斷不出來：用同場未用的中性 code，並在回報裡列出行號，讓主代理複核。

## 流程與複核

1. 主代理先標 2 章，跑 `check_scripts.py` 確認逐字比對通過，把格式錯覺排掉。
2. 其餘用子代理，每批 4 章。子代理必須：讀 `chapters/NN_*.md` 原文 → 讀 `story/bible.md` 人物表 → 產出 `scripts/multi_NN.txt` → **自己跑一次** `python scripts/check_scripts.py --project "<專案>" --chapter NN --mode multi`，BAD 不為 0 就自己改到 0。
3. 標註稿的 code 全錯也算「逐字一致」，所以**逐字比對通過後仍要人工讀一遍**：抽每章前 30 行與後 30 行看說話者有沒有亂跳。
4. 單旁白版用同一份分段：`single_NN.txt` 與 `multi_NN.txt` 的文字必須完全相同，只差 code 全變 `n`。

## 常見錯誤（來自實戰）

| 症狀 | 成因 | 修法 |
|---|---|---|
| `n|D|text` | 手滑雙 code | 只留真正的說話者 code |
| 角色行裡出現 `he said` | 敘述混進對白 | 把 beat 拆回上一個旁白段 |
| 某段沒有引號卻像對白 | 標成了 `n` | 改成角色 code |
| 字幕比音檔短一段 | 漏標了一個段落 | 補回該段，重跑 `tts.py --chapter NN --force` |
| `---` 讀出來了 | 寫成 `n|---` | 改成單獨一行 `---` |
| 年份開頭段（`1978. The site.`） | 標註稿沒事；轉 HTML 時會被當列表 | 只在渲染 HTML 時轉義，見 WordPress 發布 |

改完標註稿必須重跑：

```bash
python scripts/check_scripts.py --project "<專案>" --mode multi
python scripts/tts.py --project "<專案>" --chapter NN --mode multi --force
python scripts/subtitles.py --project "<專案>" --chapter NN --mode multi --force
python scripts/verify.py --project "<專案>" --mode multi
```
