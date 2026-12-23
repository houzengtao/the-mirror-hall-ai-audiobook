# The Mirror Hall — Translation Brief for the Remaining Chapters

You are translating chapters of a completed Chinese novel into a natural English literary edition. The Chinese source is in `鏡廳/`; the English style sheet is `STYLE_SHEET.md`; the chapter summaries and timeline are in `../鏡廳_章節概要.md`.

## What to produce

For each assigned chapter, write exactly one annotated source file:

`source/NN_slug.annotated.txt`

Use the filename assigned in your task. Do not write markdown chapters, scripts, audio, or anything else. The renderer will create the reading text and TTS scripts from your annotated source.

## Annotated source format

```
TITLE|Chapter Four — The Brother Who Fell; The Boy Who Kept Silent
n|Narration paragraph.
C|Dialogue line without outer quotation marks.
n|0.06|he said.
C|0.12|The rest of the dialogue.
---
n|Next scene.
```

Rules:

1. The first line must be `TITLE|` followed by the English chapter title.
2. Every other content line must start with a valid speaker code, then `|`.
3. A line containing only `---` marks a scene break.
4. Do not use blank lines inside the file. Do not use markdown, headings, italics, or bullet points.
5. **Dialogue lines do not carry outer quotation marks.** The renderer adds curly double quotes automatically. If dialogue contains a quoted word or phrase inside it, use single curly quotes: `‘...’`.
6. Narration lines use `n` and do not carry outer quotation marks. Quoted words inside narration may use curly double quotes.
7. Split a paragraph into separate lines when it mixes narration and dialogue. Inline attributions should use short gaps:
   - `F|0.06|Business,`
   - `n|0.06|Old Man Trask said,`
   - `F|0.12|is making the other man think you don’t need it.`
   Use this only where it keeps the exchange natural. Standalone dialogue needs no gap.
8. Keep the source’s paragraphing and scene breaks. Do not merge scenes or omit transitional paragraphs.
9. Translate every sentence. Do not summarize, expand, or add scenes. Preserve all concrete details, numbers, dates, jokes, and recurring images.
10. The output must contain no Han characters.

## Voice and prose

- American English, American spelling and punctuation.
- Measured, concrete, slightly formal omniscient narration; spoken, contractions-friendly dialogue.
- Keep the original’s short declarative rhythm and dry irony. Prefer one clean image to two explanations.
- Do not explain Chinese customs or idioms in the text. Translate their dramatic function.
- Chapter titles are re-created as English couplets, not transliterated. Format: `Chapter Four — First Half; Second Half`. For the epilogue: `Epilogue — First Half; Second Half`.
- First-person and “other POV” chapters: narration is still `n` (the narrator reads the first person); only spoken dialogue receives the character’s code. This keeps the subtitle pipeline correct.
- Donald’s voice code: `d` through age 17; `D` from age 18 onward. If a chapter spans the change, use the age at the moment of speech.

## Names

Use these consistently:

| Chinese | English |
|---|---|
| 鏡廳 | The Mirror Hall |
| 唐納德·J·唐 | Donald J. Trask |
| 傅雷德·唐 / 老唐公 | Fred Trask / Old Man Trask |
| 唐瑪麗 | Mary Trask |
| 唐弗雷 / 弗雷迪 | Freddy Trask |
| 唐瑪麗安 | Marianne Trask |
| 伊婉娜·澤爾尼 | Ivana Zelníčková / Ivana Trask |
| 小唐 | Don Jr. |
| 伊凡卡 | Ivanka Trask |
| 艾瑞克 | Eric Trask |
| 瑪拉·梅波 | Marla Maples |
| 蒂芬妮 | Tiffany Trask |
| 梅蘭妮亞·克瑙斯 | Melania Knauss / Melania Trask |
| 巴倫 | Barron Trask |
| 柯恩 | Roy Cohn |
| 摩爾 / 鐵算盤 | Moore / the Iron Abacus |
| 老錢 | Old Qian |
| 施瓦茲 / 鬼手 | Schwartz / the Ghost Hand |
| 艾美·陳 / 一刀艾美 | Amy Chen / One-Cut Amy |
| 霍華·金 / 金口 | Howard King / Golden Mouth |
| 小陸 / 陸克 | Luke |
| 阿瑟 | Arthur |
| 柯蘭 / 毒舌 | Corran / the Viper |
| 魏斯 | Weiss |
| 老韓 | Old Han |
| 羅參議員 | Senator Roe |
| 林小姐 | Miss Lin |
| 老周 | Old Zhou |
| 露絲 | Ruth Walker |
| 以利亞 | Elijah Walker |
| 葛蕾絲 | Grace Walker |
| 韋伯先生 | Mr. Webb |
| 亨利 | Henry |
| 麥克 | Mike |

Places: Queens, Jamaica Estates, Wareham Street, Bay Harbor, the Bay Club, Pitkin Avenue, Queens Boulevard, Long Island, Brooklyn, Manhattan, Fifth Avenue, Fifty-Sixth Street, Central Park, Lewis, the Klondike. Use American money and date style.

## Speaker codes

Use only these codes. If a minor unnamed speaker does not fit, use `P` for a man and `X` for a woman.

| Code | Speaker |
|---|---|
| `n` | Narrator |
| `D` | Donald (adult, 18+) |
| `d` | Donald (young, through 17) |
| `F` | Old Man Trask |
| `M` | Mary Trask |
| `C` | Freddy |
| `A` | Marianne |
| `I` | Ivana |
| `J` | Don Jr. |
| `U` | Ivanka |
| `k` | Eric |
| `m` | Marla |
| `t` | Tiffany |
| `e` | Melania |
| `b` | Barron |
| `c` | Roy Cohn |
| `B` | Moore / the Iron Abacus |
| `H` | Mr. Ho |
| `Q` | Old Qian |
| `W` | other banker |
| `S` | secretary |
| `L` | Miss Lin |
| `Z` | Old Zhou |
| `R` | Ruth Walker |
| `E` | Elijah Walker |
| `G` | Grace Walker |
| `V` | Mr. Webb |
| `Y` | Henry |
| `K` | Mike |
| `N` | nurse |
| `O` | Irish woman |
| `T` | gatekeeper |
| `P` | generic male |
| `X` | generic female |
| `h` | Old Han |
| `u` | Luke |
| `g` | Howard King |
| `a` | Amy Chen |
| `s` | Schwartz |
| `o` | Corran |
| `q` | Senator Roe |
| `w` | Weiss |
| `y` | Arthur |

## Full-cast scripts for units 00–03

Units `00`–`03` use hand-annotated full-cast scripts in `scripts/multi_00.txt`–`multi_03.txt`. Their `source/` files remain single-narrator reading sources. `tools/render_all.py` deliberately preserves those four multi scripts; edit `tools/annotate_multi_0X.py` and regenerate if the full-cast segmentation needs to change.

## Quality check before you finish

- File starts with `TITLE|`.
- Every content line has a valid code and non-empty text.
- No Han characters anywhere.
- No outer quotation marks on dialogue lines.
- No missing scenes or summarized passages.
- The English reads like a novel, not a translation.
