# Field glossary — `analysis.json` records (Bhagavad Gita)

One record per analysed word. 11,719 records in the export; 11,695 belong
to श्रीमद्भगवद्गीता (always filter `book = श्रीमद्भगवद्गीता` — the export
also carries 20 records of रघुवंश under key 07.006 and 4 records of
"1000 Sentences" under 07.302).

`-` is the source's own marker for "absent". It is preserved, never
replaced with a guess.

| Field | Meaning | Notes |
|---|---|---|
| `_id` | Source database id | Unique per record. |
| `chaptno` | Chapter number | `01`–`18`, plus one stray entry under `3` (which duplicates Gita 3.9 — use the padded `03` chapter). |
| `slokano` | Verse/entry number | Zero-padded (`001`); merged entries use ranges (`004-006`); two entries use sub-verse splits (`027_2-028`, `028_2-029`). |
| `sentno` | Sentence number within the entry | Almost always `1`; 3 records carry `2`. |
| `bgcolor` | Highlight colour of the word in the e-reader | 14 distinct values; presentation only. |
| `graph` | Relative path of the pre-rendered kāraka-graph SVG | `assets/graphs/<chapter>_<sloka>_1.svg`, or `-` where the source has no graph (422 Gita records). The paths are names only — no static graph files exist at any public URL; the e-reader draws graphs at runtime from the relation data. Draw yours the same way. |
| `anvaya_no` | Verse-order pada index | e.g. `7.1`, `7.1.1`. |
| `word` | Pada form | A trailing `-` marks the first part of a compound/sandhi split (e.g. `धर्म-`); parentheses mark words supplied by the analysis, e.g. `(सन्ति)`, which are NOT in the verse text. |
| `poem` | Prose/anvaya-order position | Integer parts run 1..N per verse with no gap. Sort by `poem` to get the anvaya (prose) order. |
| `sandhied_word` | Surface form as it appears in the verse | `-` for sub-words. The records with `sandhied_word != '-'`, in `anvaya_no` order, are the verse's surface words. |
| `morph_analysis` | Morphological analysis | All candidate analyses. Differs from `morph_in_context` in 4,330 records. |
| `morph_in_context` | Morphology as used in this verse | **The field the app displays.** Examples: `क्षेत्र{नपुं;7;एक}` (neuter, 7th case, singular), `कृ3{कर्तरि;लङ्;प्र;बहु;आत्मनेपदी;डुकृञ्;तनादिः}` (root कृ, kartari, laṅ, 3rd person, plural, ātmanepada, gaṇa). |
| `kaaraka_sambandha` | Kāraka relation + head index | e.g. `कर्ता,9.1`; `-` where absent. The displayed relation. Multiple relations are `;`-separated (e.g. `अभिहित_कर्ता,6.1;सकर्मकः.1`). |
| `possible_relations` | Other candidate relations | `#`-separated; `-` where none. |
| `hindi_meaning` | Hindi gloss | `_`-joined (underscores stand for spaces); `-` where absent. |
| `english_meaning` | English gloss | `-` for every record in this export (unpopulated). Any English text in your output is app-side, never source data. |
| `samAsa` | Compound (samāsa) analysis | `-` for every record (unpopulated). |
| `prayoga` | Prayoga (voice) | `-` for every record (unpopulated). |
| `sarvanAma` | Pronoun classification | `-` for every record (unpopulated). |
| `name_classification` | Name classification | `-` for every record (unpopulated). |
| `book` | Source book | Mostly `श्रीमद्भगवद्गीता`; 24 records belong to other books. Filter on this field. |
| `part1`, `part2` | Unused | `null` for every record. |
| `__v` | Source version key | `0` for every record. |
| `meanings` | Glosses by language | Object with a single key `ta` (Tamil); non-empty for 0 of 11,719 records. |

## The companion file — `slokas.json`

658 sloka entries, each with `chaptno`, `slokano`, `spart1`, `spart2`
(both always empty — legacy fields) and `sparts`, the array of verse
lines. The verse text is the `sparts` array joined in order. Speaker
labels (धृतराष्ट्र उवाच, सञ्जय उवाच) are not part of the verse text and
do not appear in the analysis tables. The 658 entries expand to the
standard 700 display verses via the 13 merged entries.

## Reading the morph strings

`morph_in_context` packs the analysis into braces. The generator
(`scripts/gen2.py`) decodes these tokens; the common ones:

- **Gender:** पुं (masculine), स्त्री (feminine), नपुं (neuter).
- **Case (vibhakti):** `1`–`7` (प्रथमा–सप्तमी), `8` सम्बोधनम्.
- **Number (vacana):** एक (singular), द्वि (dual), बहु (plural).
- **Person (puruṣa):** प्र (3rd), म (2nd), उ (1st).
- **Voice/pada:** परस्मैपदी, आत्मनेपदी, उभयपदी.
- **Lakāra (tense/mood):** लट्, लिट्, लुट्, लृट्, लेट्, लोट्, लङ्, लिङ्,
  विधिलिङ्, आशीर्लिङ्, लुङ्, लृङ्. A word is a finite verb (kriyāpada)
  only when its morph carries a lakāra with कर्तरि — see SKILL.md rule 6.
- **Kṛt suffixes:** क्त, क्त्वा, ल्यप्, शतृ, शानच्, तुमुन्, तव्यत्, यत्,
  ण्यत्, तृच्, ल्युट्, घञ्, क्तिन्, अनीयर् — these mark non-finite
  (kṛdanta) forms, which are never the kriyāpada answer.
- **Root and gaṇa:** e.g. `डुकृञ्;तनादिः` (dhātu कृ, Tanādi gaṇa),
  `ब्रूञ्;अदादिः` (dhātu ब्रू, Adādi gaṇa). The leading number after a
  root (e.g. `कृ3`, `दृश्1`) is the source's root numbering.
- **अव्य** marks an indeclinable (avyaya).
