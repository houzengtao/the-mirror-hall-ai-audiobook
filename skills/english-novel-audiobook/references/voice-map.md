# Voice Map

`init_project.py` 會把這些寫進 `project.json` 的 `voices`。按書改標籤（label），不要改 voice 名字——以下 voice 都在 edge-tts 實測可用。

| Code | Voice | Rate | Pitch | 用途 |
|---|---|---|---|---|
| `n` | en-US-AndrewNeural | -4% | +0Hz | 旁白，全書唯一 |
| `D` | en-US-GuyNeural | -2% | -2Hz | 男主角，成年 |
| `d` | en-US-BrianNeural | +2% | +10Hz | 男主角少年（抬音高代替男童聲） |
| `F` | en-US-ChristopherNeural | -6% | -8Hz | 年長男性，沙啞 |
| `B` | en-US-RogerNeural | -8% | -6Hz | 男性，乾澀慢 |
| `S` | en-US-SteffanNeural | -2% | +0Hz | 男性，中性 |
| `G` | en-US-EricNeural | +4% | +8Hz | 男性，尖銳 |
| `Z` | en-US-SteffanNeural | -8% | -4Hz | 老年男性（與 `S` 同聲不同速） |
| `T` | en-US-ChristopherNeural | -2% | -2Hz | 強硬男性 |
| `W` | en-US-RogerNeural | -4% | +0Hz | 圓滑男性 |
| `M` | en-GB-SoniaNeural | -2% | +0Hz | 英音女性（外來者／貴族） |
| `A` | en-US-AriaNeural | -2% | +2Hz | 女性，沉穩 |
| `L` | en-US-MichelleNeural | -4% | +0Hz | 女性，溫暖 |
| `C` | en-US-JennyNeural | +0% | +4Hz | 女性，日常 |
| `R` | en-US-AvaNeural | -4% | -2Hz | 女性，低沉 |
| `E` | en-US-EmmaNeural | +2% | +2Hz | 女性，俐落 |
| `X` | en-US-AriaNeural | -8% | -2Hz | 女性，戒備 |
| `N` | en-US-AnaNeural | +2% | +6Hz | 女孩 |
| `Y` | en-US-EricNeural | +6% | +10Hz | 少年男性 |
| `O` | en-IE-EmilyNeural | -4% | +0Hz | 愛爾蘭女性（口音辨識） |
| `k` | en-US-BrianNeural | -2% | -2Hz | 青年男性 |
| `m` | en-US-AriaNeural | -4% | +4Hz | 備用女性 |
| `t` | en-US-MichelleNeural | +2% | +4Hz | 備用女性 |
| `e` | en-US-JennyNeural | -6% | +0Hz | 備用女性 |

## 分配規則

1. **主角與主要對手各佔一個獨立 voice**，不許共用；同場兩個男性配角不許都用 `S`。
2. 次要角色可以復用同一 voice，但必須靠 rate/pitch 拉開（至少 6% 速率或 4Hz 音高差），並給不同 code。
3. 兒童：edge-tts 沒有美音男童，用 `en-US-BrianNeural` + `+10Hz`～`+18Hz`；女孩用 `en-US-AnaNeural`。
4. 需要地域口音時才用非美音：`en-GB-*`（英）、`en-IE-*`（愛）。整本書的口音角色不超過 3 個。
5. 少年／成年同一個人用兩個 code（如 `d`／`D`）時，在 `story/bible.md` 寫清切換年份，標註時按場景年份選碼。
6. code 只用單字符，`n` 保留給旁白，永遠不要用 `n` 標對白。

## 改表

角色多於 24 個時，往 `project.json` 的 `voices` 裡加行，復用上面 14 個 voice 名，改 rate/pitch 與 label。**不要**新增未經測試的 voice 名（`tts.py` 會在合成階段失敗，代價是整章重跑）。改完跑：

```bash
python -X utf8 scripts/check_scripts.py --project "<專案>" --mode multi
```

未知 code 會立刻報錯，不用等到合成。
