# Bhagavad Gita Learning Skill

A skill for agents that build Bhagavad Gita learning practice and tutors —
guided readers, word-form tables, anvaya and kāraka graphs, quizzes, and
recitation tutors — from the Samsaadhanii e-reader's grammatical analysis
of the Gita.

**Scope: the Bhagavad Gita only.** No other book. The skill never bundles
the raw analysis data and never bundles audio. Every user fetches the data
from Samsaadhanii's own public directory (step 1 below).

**Attribution (say it in every output you build with this skill):**
verse analysis is from the Samsaadhanii e-reader, Computational Linguistics
Group, University of Hyderabad, developed under the guidance of
Prof. Amba Kulkarni — https://sanskrit.uohyd.ac.in/scl/ — e-reader:
https://ereaders.samsaadhanii.in/books/ereaders/

## When to use this skill

Use it when the user asks for any of these, for the Bhagavad Gita:

- a guided reader / learning path for one or more chapters (the BG-1 pattern)
- a verse lookup: padaccheda, anvaya, kāraka graph, word forms for a verse
- a word or root search across the Gita ("every verse where कृ appears as
  the kartā", "all occurrences of धर्म")
- a kāraka-role search ("verses where the karma is a river")
- a quiz: translation multiple-choice, or the kriyāpada quiz (identify the
  finite verb)
- a recitation tutor for a chapter: listen / record / timing feedback /
  baseline comparison (Chapter 1 pattern; see `SPEC.md` §6)
- a study aid built from one chapter's analysis (worksheets, flashcards,
  practice lists)

Do NOT use it for other books, for translation work, for composing new
Sanskrit, or for analysing text that has no Samsaadhanii analysis. If the
user wants another Samsaadhanii book, say so plainly: this skill is Gita
only by design, and the same pipeline generalises only with a new fetch
and new verification — it is out of scope here.

## Hard rules (never break these)

1. **Stick to the source.** Reproduce the Samsaadhanii analysis verbatim:
   verse text, pada words, morph analyses, kāraka relations and head
   indices, anvaya order, graph structure. Your contribution is interface
   and presentation only. Never "correct" the source's tagging, never
   recompose anvaya, never invent analysis to fill a gap. Where the source
   has no analysis (verses 7.30 and 13.27), show verse text only.
2. **`-` means absent.** The source's own marker for a missing value.
   Preserve it everywhere; never replace it with a guess. Five fields are
   `-` for every record (`english_meaning`, `samAsa`, `prayoga`,
   `sarvanAma`, `name_classification`); `part1`/`part2` are `null`
   throughout. The source's `english_meaning` is empty for every record —
   any English verse translation in your output is app-side text you must
   write and label as such, never presented as source data.
3. **Filter by book.** Only 11,695 of the 11,719 records in
   `analysis.json` belong to श्रीमद्भगवद्गीता. The export also carries 20
   records of रघुवंश (under key 07.006) and 4 records of "1000 Sentences"
   (under 07.302). Always filter `book = श्रीमद्भगवद्गीता`.
4. **Merged entries are verified against `analysis.json` directly.**
   13 entries cover several verses each (`slokano` like `004-006`,
   including two sub-verse splits `027_2-028` and `028_2-029`). The
   per-chapter Markdown extracts can DROP records for merged entries (one
   chapter file listed 12 of 31 records for a merged entry). Never trust
   an extract's record count for a merged entry; count against
   `analysis.json`. The 658 sloka entries expand to the standard 700
   display verses.
5. **Gray dyotaka relations; never hide them, never change the data.**
   Relations whose label contains द्योतक are indicators: in graph
   drawings, render that edge and its label in muted gray, keeping the
   text readable; the word node stays normal. The pada tables list the
   relation as source data, unchanged. (443 dyotaka tokens in the Gita
   data, 24 distinct labels, across 314 of 700 verses.)
6. **Finite verbs only, decided by lakāra.** In the kriyāpada quiz, a
   word is the kriyāpada only if its `morph_in_context` carries a lakāra
   (लट्, लिट्, लुट्, लृट्, लेट्, लोट्, लङ्, लिङ्, विधिलिङ्, आशीर्लिङ्,
   लुङ्, लृङ्) with कर्तरि. Never decide from the graph hub: the hub can
   hold non-finite forms (ktvā, lyap, and other kṛdanta). Kṛdanta words
   such as दृष्ट्वा (क्त्वा) and उपसङ्गम्य (ल्यप्) are distractors, not
   answers.
7. **Attribute on every screen.** Every output carries the attribution
   line at the top of this file, and a thank-you sentence where a home
   screen exists: "With gratitude, all verse analysis here is from the
   Samsaadhanii e-reader (Computational Linguistics Group, University of
   Hyderabad)."
8. **Non-commercial.** Everything built with this skill stays
   non-commercial and open source. No paywall, no account wall, no ads
   around the analysis.
9. **No audio is bundled, ever.** Reference audio is linked (e.g. a
   YouTube embed with per-verse segments), never downloaded, embedded as
   a file, or re-hosted. If no permission exists for a recording, link
   out or leave it out — do not substitute another recording silently.
10. **Disclose the two authorised adjustments.** The BG-1 build carries
    exactly two app-side additions to source data, both explicitly
    authorised and labelled in the app: a विधीयते row added to the merged
    2.42–44 entry, and an implied (इति) row added to 1.20–21, marked
    अध्याहृतम् (supplied). If you reproduce them, label them the same
    way. Any further exception needs an explicit human call, recorded
    where it is shown.

## Workflow

### Step 1 — Fetch the data yourself

Download from the public data directory of the Samsaadhanii e-reader (a
plain Apache listing — no login, no API key, no scraping of rendered
pages):

```
https://ereaders.samsaadhanii.in/books/data/books/श्रीमद्भगवद्गीता/
```

Three files:

| File | Contents |
|---|---|
| `slokas.json` | 658 sloka entries: `chaptno`, `slokano`, `sparts` (verse lines; the legacy `spart1`/`spart2` fields are always empty). |
| `analysis.json` | 11,719 word records, 25 fields each (see `docs/field-glossary.md`). |
| `chapters.json` | The chapter list `01`–`18` (plus a stray trailing `"3"` entry, preserved as retrieved). |

Put them in a `data/` folder. Never commit these files to a repo that
redistributes them: the fetch-it-yourself model is what keeps this skill
inside the permission (see `SPEC.md` §2). Verify the fetch: 11,719
records, 658 sloka entries, 18 chapters.

Known quirks to handle (all verified against the retrieved files):

- Chapter `3` (unpadded) duplicates Gita 3.9: entry 3.009 carries
  padaccheda-style text with 16 records, alongside the canonical 03.009
  with 17 records. Use the padded `03` chapter.
- 422 Gita records carry `graph: "-"` (no graph in the source; 442 across
  the whole export). The `graph` field names
  `assets/graphs/<chapter>_<sloka>_1.svg`, but no static graph files
  exist at any public URL — the e-reader draws graphs at runtime from the
  relation data. Draw yours the same way, from `kaaraka_sambandha`.
- Speaker labels (धृतराष्ट्र उवाच, सञ्जय उवाच) are not part of the verse
  text and do not appear in the analysis tables.
- Record order within each entry follows the source file order.

### Step 2 — Extract per-chapter tables (with match checks)

```
GITA_DATA_DIR=./data python3 scripts/extract_gita_tables.py --chapter 01 --verses 1-10
GITA_DATA_DIR=./data python3 scripts/extract_gita_tables.py --all   # whole corpus
```

This writes per-chapter Markdown tables (`gita-ch*.md`) plus a full
corpus file, with four match checks per verse:

1. **Surface reconstruction:** the records whose `sandhied_word != '-'`
   are the verse's surface words, in `anvaya_no` order. Joined, they must
   equal the verse text from `slokas.json` (after normalising spaces,
   dandas and verse numbers). A mismatch lists the differing tokens.
2. **Implied words:** records whose `word` is in parentheses, e.g.
   `(सन्ति)`, are supplied by the analysis and are NOT in the verse text.
   Count them; do not treat them as mismatches.
3. **Field completeness:** how many words lack a morph / kāraka / Hindi
   gloss (shown as `-` in the source).
4. **Prose-order check:** the integer parts of `poem` must run 1..N with
   no gap.

Merged entries (`slokano` like `004-006`) group several verses in one
entry. Each spart ends with a verse marker (॥N॥); the entry's word
records are split across the verses by surface-word count, in order.
**Re-check every merged entry against `analysis.json` directly (rule 4
above) — the Markdown is a working file, not the authority.**

### Step 3 — Emit app data

`scripts/gen2.py` is the shared generator core: it parses a chapter
Markdown table and emits the three app data structures per verse — anvaya
(prose order), kāraka graph (verb hubs with relation nodes), and pada
table (word / form / morph triples). Its `parse_md()` is chapter-2
specific (verse-header regex `## Verse 02.<n>`); every other chapter
defines its own parse function with the same record shape — see
`scripts/emit_ch5.py`, which defines `parse_md5()` and is the template
for the emit step:

```
GITA_DATA_DIR=./data python3 scripts/emit_ch5.py
```

For another chapter, copy `emit_ch5.py`, rename the chapter number in the
docstring, the parse function, and the output variable names
(`ANVAYA5` → `ANVAYA<n>`). The emit scripts validate the generated data
against already-built chapters where they exist. Per-chapter verse
counts (standard, as rendered by BG-1): 1:47, 2:72, 3:43, 4:42, 5:29,
6:47, 7:30, 8:28, 9:34, 10:42, 11:55, 12:20, 13:34, 14:27, 15:20, 16:24,
17:28, 18:78 — 700 verses total.

Output shapes (per verse `n`, per chapter `C`):

- `VERSES<n>` — verse records: number, speaker, verse text, app-side
  English translation (labelled as app-side), and `words` triples for
  the reader view.
- `ANVAYA<n>[n]` — `{ t, n }`: `t` is the anvaya text (surface words in
  `poem` order, speaker line prepended, punctuation added — app-side
  presentation of the source order); `n` is an app-side Sanskrit note.
- `KARAKA<n>[n]` — `{ note, hubs: [{ kriya, sub, nodes: [[relation,
  word, sub, class, depth], …] }] }`. `note` is app-side. The verb is
  the hub; each related word hangs below with its relation label.
  `depth` drives the tree layout. Merged entries share one KARAKA block
  across their verses, exactly as in the source.
- `PADA<n>[n]` — rows of `[word, form, morph]`: word form (नामपदम् /
  क्रियापदम् / अव्ययम्), each word's form in Sanskrit. One row per source
  record; repeated words get one row per record (no dedup).

### Step 4 — Splice into the app

`scripts/splice_ch5.py` is the template: it inserts the emitted JS into
the app's `index.html` at the chapter's data block, adds the `CHAPTERS`
registry entry, the live tile, the reader tab, and the footer coverage
line. It asserts each anchor occurs exactly once, so a failed splice
fails loudly instead of silently duplicating. Set `BG1_INDEX` to the app
file to splice into.

### Step 5 — Verify

`scripts/verify_ch5.js` is the template (run with Node):

```
BG1_INDEX=./index.html node scripts/verify_ch5.js
```

It syntax-checks every inline script in the page, then runs structural
checks on the spliced chapter: record counts, merged-entry anvaya
identity across display verses, and graph/hub structure. Also run the
merged-entry check from rule 4 (counts against `analysis.json`, not the
Markdown). Do not call a chapter done until its verify script passes.

### Step 6 — Publish

GitHub Pages serves the repo root; `index.html` is the entry point. After
a deploy, allow ~15 minutes for CDN cache lag before concluding the
deploy is stale — verify with a cache-busting `?v=<commit>` URL, and
compare bytes (uploaded file vs. served file) before diagnosing a stale
export.

## Tool surface (what to build on top)

These are the operations this skill enables. Implement them as functions
over the fetched data, not by loading the whole corpus into context:

| Operation | Input | Output |
|---|---|---|
| Verse lookup | chapter, verse | Verse text, pada table, anvaya, kāraka graph, graph path or `-` |
| Word search | Devanagari word or surface form | Every record matching, with chapter:verse and its relation |
| Root search | dhātu / lemma from `morph_in_context` | Every occurrence, grouped by verse |
| Kāraka-role search | relation name (e.g. कर्ता, कर्म, अधिकरणम्) | Verses where a word carries that relation, with the word and its head |
| Anvaya | chapter, verse | Prose-order word sequence from the `poem` field |
| Quiz — translation | chapter, verse | The verse translation plus two distractors from other verses in the same chapter, shuffled deterministically (seeded by verse number) |
| Quiz — kriyāpada | chapter, verse range | The verse shown with word chips; the answer is the finite verb (rule 6). Covers Chapter 1, verses 1–10 in the BG-1 build |
| Practice list | chapter | Words grouped by practice need (see the tutor pattern in `SPEC.md` §6) |
| Recitation tutor | chapter | Listen / record / timing feedback / baseline comparison (see `SPEC.md` §6 and `examples/`) |

## Recitation tutor (Chapter 1 pattern)

The tutor pattern is specified in full in `SPEC.md` §6 and summarised
here. It is a static shell (one HTML page, no server, no account) built
on a measured baseline, not a scoring engine:

- **Data input:** one file, `tutor-data.json` (47 verses, 400 tokens for
  Chapter 1). Build it with the pipeline in `SPEC.md` §6.3 — do not
  hand-write it, and do not copy the author's file: its learner baseline
  is one person's measured take.
- **Reference audio:** a YouTube embed with per-verse segments
  (`yt_start`/`yt_end`), never a hosted audio file. Chapter 1 uses the
  Vyoma Labs recitation by Smt. Brunda Karanam (video `g-kZ7ZZvg_0`).
  Segments are approximate to ±2 s; the verse screen carries fine-tune
  controls (±2 s, 0.5 s steps). Segments for verses 1, 2 and 47 include
  the chanted speaker line (uvāca).
- **Phase 1 gives timing only.** A new recording gets four timing
  measures (duration ratio vs the golden, pauses, approximate pace in
  syllables per second, a steadiness sentence) and no pronunciation
  score. Pronunciation verdicts are only ever the labelled baseline, or
  a plain "cannot judge".
- **Honesty rules (part of the product):** the five blind spots are
  always "cannot judge" (retroflex sounds, aspiration, vowel duration,
  visarga before kṣ, ṇa vs na); the baseline is always labelled with its
  date and method; calibration is shown, not hidden (Chapter 1: precision
  13/15 decisive flags, 87%; recall 13/18, 72%; all 4 high-confidence
  flags confirmed). The two ear-established rules are applied in display:
  visarga before प is upadhmanīya (an F sound), and नः before a voiced
  consonant becomes नो by sandhi — both are correct, not errors.
- **Progress** is localStorage only, one key per chapter
  (`gita-tutor-ch1-v1`), with recordings never stored.
- **Phase 2 (scoring API) and Phase 3 (blind-spot fixes, more chapters)**
  are planned in `SPEC.md` §6.4–6.5. Do not build them as part of a
  Phase 1 tutor, and do not present the Phase 1 shell as a scorer.

## Reference implementation

BG-1 (Bhagavad Gita Learning Path) is the reference implementation of
this skill: https://1amongus.github.io/BG-1/ — repo:
https://github.com/1amongus/BG-1. Single file, no build, no server; all
18 chapters, 700 verses, plus the kriyāpada quiz page (Chapter 1,
verses 1–10). Its README documents the same pipeline this skill
teaches. Study it before inventing a new shape.

## Worked example

`examples/chapter-1/verses-1-1-1-2.md` walks verses 1.1–1.2 end to end:
the analysis excerpt, anvaya, kāraka graph, pada table, and quiz
output. Reproduce its shapes exactly when you build for other verses.
