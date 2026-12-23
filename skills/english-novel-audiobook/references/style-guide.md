# English Style Guide

適用於本 skill 寫成的英文長篇（章回體的英文再創作，不是翻譯腔）。

## Voice and register

- American English, past tense, third person. Concrete nouns, measured rhythm, short declarative sentences for beats of tension.
- Narration stays restrained. It does not joke, does not editorialise, and does not address the reader except once, in the prologue, in the story-teller voice.
- No purple prose. One image per paragraph, and the image must come from the physical world of the scene (cement, marble, elevator mirrors, ledger paper).
- Avoid clichés of the genre: "little did he know", "time would tell", "in that moment", "a wave of emotion".
- Do not use the word "Reader" as a narrator persona more than twice in the whole book.

## Chapter titles

- Title Case, joined to its couplet by an em dash (`—`, U+2014), the two halves split by a semicolon:
  `# Chapter Four — First Half of the Clause; Second Half Answers It`
- Prologue and epilogue: `# Prologue — Clause; Clause`, `# Epilogue — Clause; Clause`.
- The couplet must describe events actually in the chapter. Do not invent a title that overpromises.
- Never transliterate a Chinese chapter title literally; re-create the parallelism in English idiom.

## Numbers, dates, money

- Dates in American order, spelled: `Friday, June 14, 1946`.
- Years in a scene-setting opener are figures: `1978. The construction site.` — see the annotation guide, this line needs escaping.
- Money: `$3.4 billion` in narration; when a character says it aloud, spell it: `three point four billion dollars`.
- Times of day: `3:04 a.m.`. Street numbers: `Fifty-Sixth Street` spelled when it carries rhythm, `56th Street` when it is data.

## Punctuation and typography

- Curly quotes only: “ ” for speech, ‘ ’ for a quote inside speech, ’ for apostrophes (`don’t`). Straight `"` or `'` is a check failure.
- Em dash for interruption and apposition, no spaces around it: `the tower—glass and limestone—rose above them`.
- One paragraph per line in the markdown file. Blank line between paragraphs. No hard line wrapping inside a paragraph.
- Scene breaks are a lone `---` with a blank line above and below.
- No markdown beyond `# ` title, paragraph breaks, and `---`. No bold, no italics inside prose, no lists, no links, no blockquotes.

## Dialogue

- Each spoken turn is its own paragraph, wrapped in curly quotes.
- Attribution is carried by action beats rather than `he said` on every line. Target density: fewer than 6 reporting tags per 1,000 words.
- No CJK punctuation (`「」『』（），。`) anywhere.

## Continuity

- The bible timeline wins. Any conflict between a draft sentence and `story/bible.md` is fixed in the draft.
- Ages must match years. If a character is 41 in 1990, they cannot be 41 in 1995.
- Keep a running list of proper nouns (buildings, firms, streets) in `story/bible.md`; reuse the exact same spelling.

## Length

- 1,300–1,800 words per unit unless `project.json` says otherwise. Roughly 8–11 minutes of audio per unit.
- Do not pad to reach the count. If a unit is short, add a concrete scene with a decision and a cost.
