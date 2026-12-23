# The Mirror Hall — English Edition

The complete English edition of **The Mirror Hall**: Prologue, fifty-six chapters, and epilogue. The Chinese edition in `../鏡廳/` and the Chinese audiobook are preserved and untouched.

## Two mixes

- **Full cast (primary):** `audio/The_Mirror_Hall_EN_MultiVoice.mp3` — 10:03:33. Andrew narrates; separate voices carry Donald, Old Man Trask, Mary, Moore, the bankers, the family, and the political cast.
- **Single narrator (alternate):** `audio/The_Mirror_Hall_EN.mp3` — 9:24:16. One American narrator, `en-US-AndrewNeural`, rate `-4%`, pitch `+0Hz`.

Both mixes were assembled from decoded WAV segments before MP3 encoding, so chapter joins do not accumulate encoder padding or push subtitles out of sync. Each chapter also has its own MP3, LRC, and SRT files.

## What is here

- `The_Mirror_Hall_EN.md` — the complete reading edition in one file.
- `chapters/` — one Markdown file per unit.
- `scripts/` — `script_XX.txt` single-narrator scripts and `multi_XX.txt` full-cast scripts.
- `audio/` — single-narrator chapter MP3s, LRC/SRT subtitles, and timing JSON.
- `audio/multi/` — full-cast chapter MP3s, subtitles, and timing JSON.
- `source/` — annotated English source files used to render the reading text and single-narrator scripts.
- `tools/` — renderer, TTS builders, subtitle builder, combined-file builders, site generator, and verification scripts.
- `index.html` — complete listening and reading page.
- `covers/` — the full book cover (`book_cover.png` / `.jpg`), all 58 chapter covers, `contact_sheet.jpg`, and `manifest.json`.
- `STYLE_SHEET.md` — names, places, register, and the full voice table.
- `TRANSLATION_BRIEF.md` — translation and annotation rules.
- `playlist.m3u` — full-cast playlist; `playlist_single.m3u` — single-narrator playlist.
- `_HANDOFF_EN.md` — verification record and rebuild notes.

## Full-cast voices

| Role | Voice |
|---|---|
| Narrator | `en-US-AndrewNeural` |
| Donald, adult | `en-US-GuyNeural` |
| Donald, young | `en-US-BrianNeural` (pitched up) |
| Old Man Trask | `en-US-ChristopherNeural` |
| Mary Trask | `en-GB-SoniaNeural` |
| Moore / Iron Abacus | `en-US-RogerNeural` |
| Old Han | `en-US-SteffanNeural` |
| Secretary / Melania / generic female | `en-US-AriaNeural` |
| Freddy / Luke / Arthur | `en-US-EricNeural` |
| Marianne / Ivanka | `en-US-JennyNeural` |
| Miss Lin / Tiffany / Amy Chen | `en-US-MichelleNeural` |
| Ivana / Ruth | `en-US-AvaNeural` |
| Old Qian / Senator Roe / Harding | `en-US-ChristopherNeural` |
| Young Donald / Eric / Barron | `en-US-BrianNeural` |

The full table, including every minor code, is in `STYLE_SHEET.md`.

## Reading edition

The English prose is a re-creation, not a literal translation: American English, concrete and slightly formal narration, spoken dialogue, and chapter titles rebuilt as English couplets. The family surname **唐** becomes **Trask**; **何掌櫃** becomes **Mr. Ho**.

## Cover art

The full book cover is `covers/book_cover.png` (also `.jpg`): a dark cement-and-gold mirror corridor, a distant figure, and a single brick in the foreground. Every unit also has a 1600 × 2400 cover in `covers/`, in both PNG and JPG. `covers/contact_sheet.jpg` shows all 58 chapter covers at once; `covers/manifest.json` records each title, motif, palette, and filename.

## Rebuild

```powershell
# Reading text and single-narrator scripts
python -X utf8 tools/render_all.py

# Single-narrator chapter audio and subtitles
python -X utf8 tools/build_all_audio.py --mode single

# Full-cast chapter audio and subtitles
python -X utf8 tools/build_all_audio.py --mode multi

# Combined files and chapter timing maps
python -X utf8 tools/make_combined_all.py --mode single
python -X utf8 tools/make_combined_all.py --mode multi

# Reading book, site, and playlists
python -X utf8 tools/make_book_en.py
python -X utf8 tools/make_site_en.py

# Cover art
# Full book cover
python -X utf8 tools/make_book_cover.py
# Unit 01 has a hand-made cover; full-series runs preserve it.
python -X utf8 tools/make_cover_01.py
python -X utf8 tools/make_covers.py --force
```

**Important:** units `00`–`03` have hand-annotated full-cast scripts in `scripts/multi_00.txt`–`multi_03.txt`. `render_all.py` deliberately does not overwrite those four files with the single-narrator scripts. Rebuild them only with `make_multivoice_en.py` after editing the corresponding `tools/annotate_multi_0X.py` script.

## Verification

Run:

```powershell
python -X utf8 tools/audit_sources.py
python -X utf8 tools/audit_rendered.py
python -X utf8 tools/verify_audio.py --mode single
python -X utf8 tools/verify_audio.py --mode multi
python -X utf8 tools/verify_combined.py --mode single
python -X utf8 tools/verify_combined.py --mode multi
```

The verification scripts check source format, missing scene breaks, Han characters, rendered-text artifacts, MP3 decode, subtitle monotonicity, tags, and embedded lyrics.

## Next step

The English edition is complete. The Chinese edition and Chinese audiobook remain the source of truth and are not modified by this directory.
