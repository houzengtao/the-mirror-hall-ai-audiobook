# 聲音表與選音

## 一、預設聲音

| 代號 | 用途 | edge-tts 聲音 | 語速 | 音高 |
|---|---|---|---|---|
| `n` | 旁白 | `zh-CN-YunjianNeural` | -4% | +0Hz |
| `A` | 男主角 | `zh-CN-YunxiNeural` | -2% | +0Hz |
| `B` | 對手／反派 | `zh-CN-YunyangNeural` | -6% | -8Hz |
| `F` | 女主角 | `zh-TW-HsiaoChenNeural` | +0% | +2Hz |
| `M` | 長輩／導師 | `zh-CN-YunyangNeural` | -10% | -10Hz |
| `C` | 同伴 | `zh-CN-YunxiaNeural` | -2% | -2Hz |
| `N` | 女伴 | `zh-CN-XiaoxiaoNeural` | -2% | +0Hz |
| `X` | 少年／助手 | `zh-CN-XiaoyiNeural` | +2% | +6Hz |
| `Y` | 年長女性 | `zh-TW-HsiaoChenNeural` | -4% | -2Hz |
| `G` | 一般男性 | `zh-CN-YunxiaNeural` | -2% | -2Hz |
| `W` | 一般女性 | `zh-CN-XiaoxiaoNeural` | +2% | +2Hz |
| `E` | 年長男性 | `zh-TW-YunJheNeural` | -2% | +0Hz |

## 二、分配原則

- 旁白固定 `n`，不要換。
- 主要人物一人一音；不要讓兩個主要角色共用同一組聲音、語速、音高。
- 同場兩個次要男性，不要都用 `G`；可用 `E`（年長）或 `X`（年輕）區分。
- 同場兩個次要女性，不要都用 `W`；可用 `Y`（年長）或 `N`（女伴）區分。
- 角色年齡變化若很明顯，可以分成兩個代號（例如少年 `X`、成年 `A`），但要在人物表寫清楚。
- 不要用過多聲音；聽眾要能記住「這個聲音是誰」。

## 三、調整聲音

在 `project.json` 的 `voices` 裡改：

```json
"A": {"name": "男主角", "voice": "zh-CN-YunxiNeural", "rate": "-2%", "pitch": "+0Hz"}
```

- `voice` 必須是 edge-tts 支援的 voice id。
- `rate` 用 `+0%`、`-4%` 這種格式。
- `pitch` 用 `+0Hz`、`-8Hz` 這種格式。
- 改完只重做受影響的章節：

```bash
python scripts/tts.py --project "<專案>" --chapter 03 --force
python scripts/subtitles.py --project "<專案>" --chapter 03 --force
```

## 四、常見聲音

- 男旁白：`zh-CN-YunjianNeural`
- 男青年：`zh-CN-YunxiNeural`
- 男中年／反派：`zh-CN-YunyangNeural`
- 男一般：`zh-CN-YunxiaNeural`
- 少年：`zh-CN-XiaoyiNeural`
- 女一般：`zh-CN-XiaoxiaoNeural`
- 女台灣腔：`zh-TW-HsiaoChenNeural`
- 男台灣腔：`zh-TW-YunJheNeural`

若某個聲音在大量請求下失敗，先降低 `TTS_CONCURRENCY`，不要立刻換聲音。
