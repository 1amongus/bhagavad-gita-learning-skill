# Bhagavad Gita Learning Skill — Specification

## 1. Purpose

This skill lets an agent build Bhagavad Gita learning practice and tutors
— guided readers, word-form tables, anvaya and kāraka graphs, quizzes,
and recitation tutors — from the Samsaadhanii e-reader's grammatical
analysis of the Gita, without needing Sanskrit expertise of its own. The
expertise lives in the data and in the verification checks; the agent
follows the pipeline and the rules.

The reference implementation is BG-1 (Bhagavad Gita Learning Path),
https://1amongus.github.io/BG-1/ — repo:
https://github.com/1amongus/BG-1 — a single-file, phone-first guided
reader for all 18 chapters, 700 verses, built on exactly this pipeline.

Positioning (from the BG-1 marketing plan, 1 December 2026): "BG-1 is a
free, guided way to learn the Bhagavad Gita through its Sanskrit grammar
— every verse with its anvaya, karaka relations, and word forms, exactly
as analysed by Samsaadhanii." The audience is teachers and serious
learners first — people already studying, who want the grammar of
tonight's verse — not casual readers seeking a translation. Anything built
with this skill should be described the same way, and should never be
announced before it is live.

## 2. Scope and permission

**Gita only.** This skill covers the Bhagavad Gita and nothing else — no
other Samsaadhanii book, no other text. A user who wants another book
needs a new fetch, a new verification pass, and a separate decision; this
skill does not provide it.

**Fetch-it-yourself data model.** The skill never bundles the raw Gita
analysis records. Each user downloads `slokas.json`, `analysis.json` and
`chapters.json` from Samsaadhanii's own public data directory (see
§4.1). The reason is the permission: on 14 November 2026, Prof. Amba
Kulkarni (Computational Linguistics Group, University of Hyderabad)
granted Sarath Oruganti full permission to **render** Samsaadhanii books,
including other Samsaadhanii books. That grant covers rendering; it does
not cover redistributing the raw analysis data to third parties. The
fetch-it-yourself model keeps every user inside the same terms: they fetch
from the source, they render, they attribute. If a future version of this
skill ever bundles data, that needs an explicit further grant from
Prof. Kulkarni, recorded here first.

**No golden audio is bundled, ever.** Permissions to publish the golden
recitation recordings are still pending (Vyoma Labs, Rajshri Soul, The
Sanskrit Channel — requested 26 November 2026, no replies as of this
writing). The skill teaches how to reference audio by link/embed with
per-verse segments; it never ships an audio file.

**Non-commercial, open source.** Everything built with this skill stays
non-commercial and open source. The skill's own text and code are MIT
licensed (see `LICENSE`); the Samsaadhanii data is NOT covered by that
license and remains theirs.

**Attribution (mandatory, in every output):** verse analysis is from the
Samsaadhanii e-reader, Computational Linguistics Group, University of
Hyderabad, developed under the guidance of Prof. Amba Kulkarni —
https://sanskrit.uohyd.ac.in/scl/ — e-reader:
https://ereaders.samsaadhanii.in/books/ereaders/

## 3. Data model

### 3.1 Source files

| File | Contents (verified against the files retrieved 10 Nov 2026) |
|---|---|
| `slokas.json` | 658 sloka entries: `chaptno`, `slokano`, `sparts` (verse lines; legacy `spart1`/`spart2` always empty). |
| `analysis.json` | 11,719 word records, 25 fields each (see §3.2 and `docs/field-glossary.md`). |
| `chapters.json` | Chapter list `01`–`18` (plus a stray trailing `"3"` entry, preserved as retrieved). |

Coverage: 700 display verses across 18 chapters. Per-chapter verse
counts (standard, as rendered by BG-1): 1:47, 2:72, 3:43, 4:42, 5:29,
6:47, 7:30, 8:28, 9:34, 10:42, 11:55, 12:20, 13:34, 14:27, 15:20, 16:24,
17:28, 18:78.

### 3.2 The 25 analysis fields

One record per analysed word. Fields (full glossary in
`docs/field-glossary.md`):

`_id`, `chaptno`, `slokano`, `sentno`, `bgcolor`, `graph`, `anvaya_no`,
`word`, `poem`, `sandhied_word`, `morph_analysis`, `morph_in_context`,
`kaaraka_sambandha`, `possible_relations`, `hindi_meaning`,
`english_meaning`, `samAsa`, `prayoga`, `sarvanAma`,
`name_classification`, `book`, `part1`, `part2`, `__v`, `meanings`.

Key semantics an agent must get right:

- `word` is the pada form. A trailing `-` marks the first part of a
  compound/sandhi split; parentheses mark words supplied by the analysis,
  e.g. `(सन्ति)`, which are NOT in the verse text.
- `sandhied_word` is the surface form as it appears in the verse; `-`
  for sub-words. The records with `sandhied_word != '-'`, in
  `anvaya_no` order, are the verse's surface words.
- `anvaya_no` is the verse-order pada index (e.g. `7.1`, `7.1.1`).
- `poem` is the prose/anvaya-order position; its integer parts run 1..N
  per verse with no gap.
- `morph_in_context` is the morphology as used in this verse — the field
  the app displays. `morph_analysis` differs from it in 4,330 records.
- `kaaraka_sambandha` is the kāraka relation + head index (e.g.
  `कर्ता,9.1`); `-` where absent. `possible_relations` lists other
  candidate relations, `#`-separated.
- `hindi_meaning` is the Hindi gloss (`_`-joined); `-` where absent.
- `graph` names `assets/graphs/<chapter>_<sloka>_1.svg`, or `-` where
  the source has no graph (422 Gita records). The paths are names only —
  no static graph files exist at any public URL; graphs are drawn at
  runtime from the relation data.
- `english_meaning`, `samAsa`, `prayoga`, `sarvanAma`,
  `name_classification` are `-` for every record (unpopulated).
  `part1`/`part2` are `null` throughout. `meanings` holds only a `ta`
  (Tamil) key, empty for all 11,719 records.
- `book` is mostly श्रीमद्भगवद्गीता; 24 records belong to other books
  carried in the same export — always filter `book =
  श्रीमद्भगवद्गीता` (11,695 records).

### 3.3 App-side data (what the builder adds)

The pipeline emits four structures per chapter, plus a registry
(shapes defined in `SKILL.md` Step 3):

- `VERSES<n>` — verse records (number, speaker, text, app-side English
  translation, `words` triples for the reader view).
- `ANVAYA<n>` — anvaya text + app-side note per verse.
- `KARAKA<n>` — kāraka graph data per verse (verb hubs, relation nodes,
  depth).
- `PADA<n>` — pada tables per verse (`[word, form, morph]` triples).
- `CHAPTERS` — registry with 18 keys (chapter titles, introductions,
  ranges, path copy — all app-side text).

The dividing line is absolute: verse text, pada words, morph analyses,
kāraka relations and head indices, anvaya order, and graph structure are
verbatim from Samsaadhanii. English verse translations, chapter
introductions, section names, quiz distractors, XP/progress mechanics,
and all UI copy are app-side. The source's `english_meaning` is empty for
every record, so no English text in an output can ever be presented as
source data.

### 3.4 Known data quirks (handled, not fixed)

- **Filter by book** (§3.2). The 20 रघुवंश records sit under key 07.006
  alongside the 15 Gita records for that verse; the 4 "1000 Sentences"
  records sit under 07.302 with no matching sloka entry.
- **Duplicate verse:** chapter `3` (unpadded) duplicates Gita 3.9 —
  entry 3.009 (16 records, padaccheda-style text) alongside canonical
  03.009 (17 records). Use the padded `03` chapter.
- **Merged entries:** 13 entries cover several verses each
  (`004-006`, plus sub-verse splits `027_2-028`, `028_2-029`). They
  expand to the standard 700 display verses. Merged entries share one
  analysis block; the app expands them so each display verse carries the
  shared anvaya and graph, while pada rows stay per-verse (one row per
  source record).
- **Gaps:** entries 7.30 and 13.27 have no analysis records — verse text
  only, never filled in.
- **Dyotaka relations:** 443 tokens in `kaaraka_sambandha`, 24 distinct
  labels (top: समुच्चय_द्योतकः 305, वाक्यकर्म_द्योतकः 42,
  अन्यतर_द्योतकः 18), across 314 of 700 verses. Grayed in graphs
  (presentation only); listed unchanged in pada tables.
- **Two authorised adjustments** (BG-1 only, both explicitly authorised
  12 Nov 2026 and labelled in the app): a विधीयते row added to the
  merged 2.42–44 entry, and an implied (इति) row added to 1.20–21,
  marked अध्याहृतम् (supplied). Reproduce them only with the same
  labels; any further exception needs an explicit human call.

## 4. Workflow

### 4.1 Fetch

Download the three files from the public Apache listing (no login, no
API key, no scraping of rendered pages):

```
https://ereaders.samsaadhanii.in/books/data/books/श्रीमद्भगवद्गीता/
```

Verify the fetch: 11,719 records in `analysis.json`, 658 entries in
`slokas.json`, chapters `01`–`18`. Do not commit the fetched files to a
repo that redistributes them.

### 4.2 Extract

`scripts/extract_gita_tables.py` reads the JSONs and writes per-chapter
Markdown tables (`gita-ch*.md`) plus the full corpus, with four match
checks per verse: surface reconstruction against `slokas.json`,
implied-word counts, field completeness, and prose-order (`poem`)
running 1..N. Usage:

```
GITA_DATA_DIR=./data python3 scripts/extract_gita_tables.py --chapter 01 --verses 1-10
GITA_DATA_DIR=./data python3 scripts/extract_gita_tables.py --all
```

### 4.3 Emit

`scripts/gen2.py` (shared generator core) plus per-chapter
`emit_ch*.py` scripts parse the Markdown tables and emit the `ANVAYA` /
`KARAKA` / `PADA` JS literals, validated against already-built chapters.
`scripts/emit_ch5.py` is the template for this step. The generator's
morph helpers decode the `morph_in_context` strings (gender, vibhakti,
vacana, puruṣa, pada, lakāra, kṛt suffixes) into the Sanskrit form
labels the pada tables show.

### 4.4 Splice

`scripts/splice_ch*.py` insert the emitted JS into `index.html` at the
chapter's data block, and add the `CHAPTERS` registry entry, the live
tile, the reader tab, and the footer coverage line.
`scripts/splice_ch5.py` is the template. Anchors are asserted to occur
exactly once.

### 4.5 Verify

`scripts/verify_ch*.js` check each chapter after splicing: inline-script
syntax, record counts, merged-entry anvaya identity across display
verses, and graph/hub structure. `scripts/verify_ch5.js` is the template.
Separately, verify every merged entry's record count against
`analysis.json` directly — never only against an extraction file (see
§5.3).

### 4.6 Publish

GitHub Pages serves the repo root; `index.html` is the entry point. The
file is ~5.3 MB, so prefer `git` CLI or web upload for updates, and avoid
editing large files in the web file editor. After a deploy, allow ~15
minutes for CDN cache lag before concluding the deploy is stale — verify
with a cache-busting `?v=<commit>` URL and compare bytes before
diagnosing a stale export.

## 5. Guardrails

### 5.1 Stick to the source

The analysis is reproduced verbatim. No builder-composed roles, no
silent "corrections" of the source's tagging, no recomposed anvaya.
Where the source has no analysis, show verse text only. If the app
differs from the source, that is a bug — fix the app. If the source
itself looks wrong, leave it; an exception needs an explicit human call,
recorded where it is shown.

### 5.2 `-` means absent

Preserve the source's `-` marker everywhere; never replace it with a
guess. Five fields are `-` for every record; `part1`/`part2` are `null`
throughout.

### 5.3 Merged entries are verified against `analysis.json`

The intermediate Markdown tables can drop records for merged
multi-verse entries (observed: one chapter file listed 12 of 31 records
for a merged entry). Merged entries must always be verified against
`analysis.json` directly, never only against an extraction file.

### 5.4 Dyotaka relations are grayed, not hidden

At Prof. Kulkarni's suggestion (14 Nov 2026), relations containing
द्योतक are grayed in graph drawings — muted gray, lower opacity, text
still readable; the word node stays normal. Source data is unchanged;
pada tables list the relation as source data. On dual-relation records,
gray only the dyotaka edge. Applied and verified live in BG-1 on
19 Nov 2026 (425 distinct dyotaka graph nodes, rendering as 474 grayed
labels across the 700 verse views; the gap from the 443 source records
is the disclosed Chapter 1 folding of repeated च).

### 5.5 Graphs: vertical trees for mobile, source relations unchanged

BG-1 draws kāraka graphs as vertical-flow trees (verb hub on top, each
related word below on a connector line with an arrow and the relation
label), a presentation choice made for phone clarity; the relations drawn
are the source's, unchanged. Prof. Kulkarni has asked that graphs be
retained as Samsaadhanii produces them (horizontal, downloadable) rather
than the tree rendering, and has proposed the e-reader (with her graphs)
under the Samsaadhanii mobile app; the reply making the case for keeping
the vertical trees for mobile was sent 16 Nov 2026 and awaits her
response. A builder using this skill should know the discussion is open:
keep the relations identical either way, and do not present the tree
layout as Samsaadhanii's own rendering.

### 5.6 Kriyāpada quiz: finite verbs only, decided by lakāra

A word is the kriyāpada only if its `morph_in_context` carries a lakāra
with कर्तरि. Never decide from the graph hub. (The hub rule let three
non-finite forms into the BG-1 quiz before the correction.)

### 5.7 Honesty about audio and scores

See §6.2. Where a model cannot judge a sound, the tutor says so and
routes to a human ear. No pronunciation score is ever attached to a new
recording in Phase 1. The baseline is always labelled with its date and
method; calibration is shown, not hidden.

### 5.8 Progress is local

Progress (completed verses, XP, streak, where you left off) is stored in
the browser only (localStorage, one versioned key per app), with
Export/Import and Reset. No server, no account, no sync. Recordings are
never stored at all.

## 6. Recitation tutor

### 6.1 What it is

A static tutor shell (one HTML page, GitHub Pages style — no build step,
no server, no account) that plays a golden recitation verse by verse,
records the learner in the browser, gives instant timing feedback, and
shows each verse against the learner's own measured baseline. Chapter 1
is the specified and built example (47 verses, 400 tokens). The full
Phase 1 specification lives in the BG-1 project as the tutor spec; this
section summarises it so an agent can build the same shape for a new
chapter.

### 6.2 Reference audio (link, never host)

The reference is a YouTube embed with per-verse segments — no audio
files are embedded, downloaded, or re-hosted. Chapter 1 uses the Vyoma
Labs full Chapter 1 recitation by Smt. Brunda Karanam (video
`g-kZ7ZZvg_0`, 908 seconds). Segment rule: `yt_start` = reference span
start − 2.0 s; `yt_end` = min(reference span end + 0.5 s, next verse span
start − 0.5 s); for the last verse, span end + 1.0 s. Segments are
approximate to ±2 s, so each verse screen carries fine-tune controls
(0.5 s steps, up to ±2 s). Segments for verses 1, 2 and 47 include the
chanted speaker line (uvāca) that precedes the verse; the verse screen
says so. The other two Chapter 1 goldens (Rajshri Soul, 14:11; Guided
Chant with Meaning, 12:05) are not embedded in Phase 1 — their per-verse
spans stay in the data file, because their YouTube IDs are not yet
verified.

### 6.3 Data contract (`tutor-data.json`)

One file is the only data input; the page renders from it without
editing its values. Chapter 1 shape (build yours the same way):

| Key | Contents |
|---|---|
| `meta` | Chapter, reference video, baseline, rules, blind spots, counts |
| `verses` | Verse records, in order (47 for Chapter 1) |
| `flags` | Flagged words, with ear verdicts where reviewed (18) |
| `unreliable` | Words the recogniser cannot judge (6) |
| `practice` | Practice words, grouped by skill (24, in 7 groups) |

Per verse: `n`, `text`, `tokens` (spoken word tokens), `yt_start`,
`yt_end`, `golden_duration_s`, `refB_span`, `refC_span` (spans in the
other goldens), `learner_span`, `baseline` (`accuracy_pct`,
`words_correct`, `words_total`, `pace_vs_refA`, `dtw_vs_refA`,
`pauses[]`), `words[]` (per-word verdict, confidence, GOP evidence,
ear verdict).

Per word: `word`, `verdict` (`correct` / `flag` / `unreliable`),
`confidence`, `learner_gop`, `ref_band`, `min_phone`,
`min_phone_gop`, `hit_rate`, and `ear` (`verdict`, `note`) or null.

Fixed counts the build must reproduce for Chapter 1: 47 verses, 400
tokens, 376 baseline-correct (94.0%), 18 flags, 6 unreliable, 24
practice words. The build script for this file assembles it from
measured pipeline outputs (reference spans, forced-alignment results,
ear-check verdicts) — see §6.4 for the pipeline. Do not hand-write it,
and do not copy the author's file: its learner baseline is one person's
measured take.

### 6.4 The scoring pipeline (offline, measured)

The Chapter 1 baseline was produced offline by this pipeline; Phase 2
puts it behind a server (§6.5). Method: wav2vec2-lv-60-espeak-cv-ft CTC
forced alignment + per-phone Goodness of Pronunciation (GOP),
thresholds from inter-reference variation across 3 goldens, DTW on
RMS-energy envelopes as a second opinion. No open transcription in the
scoring path.

| Script (in the author's workspace) | Role |
|---|---|
| `sanskrit_g2p.py` | Deterministic Sanskrit G2P: sandhied Devanagari text → expected phone sequence. Included in this repo as `scripts/recitation/sanskrit_g2p.py`. |
| `extract_logits.py` | Model log-probabilities per recording (wav2vec2 CTC, 392-token phoneme vocab). |
| `phoneme_align.py` | Viterbi CTC forced alignment of the expected phones; per-phone GOP + hit rate; word scores as mean GOP of its phones. |
| `score_prototype.py` | Per-verse per-recording scoring; inter-reference GOP band per word; learner verdicts; DTW second opinion; pause check. |
| `compute_dtw.py` | Rhythm second opinion (learner vs each reference, ref-vs-ref band). |
| `build_results.py` | Assembly into results + report. Verdict logic: no ref GOPs, or all refs below the GOP floor → `unreliable`; learner GOP < band_min − 0.5 → `flag` (high confidence if verse DTW agrees, else low); otherwise `correct`. |
| `build_tutor_data.py` | Assembly of `tutor-data.json` from reference spans, prototype results, and ear-check verdicts. |

Only `sanskrit_g2p.py` is included in this repo. The scoring scripts
are personal-workspace scripts: they carry hardcoded local paths and
references to the author's own recordings, and need path
generalisation (CLI arguments / environment variables in place of
absolute paths, and the user's own recordings in place of the author's)
before they can be shared. They are documented here by role so a
builder can reimplement or adapt them; do not treat their absence from
this repo as a gap in the method — the method is the table above plus
the honesty rules in §6.2 of the tutor pattern (below).

Measured Chapter 1 results (22 Nov 2026 take, 14:12; references Vyoma
15:08, Rajshri 14:11, Guided Chant 12:05): 376 of 400 words within the
reference band (94.0%), 18 flagged, 6 unreliable. DTW learner-vs-refs
mean 0.836, equal to ref-vs-ref mean 0.836. Ear-checks, 23 Nov 2026 (21
of 24 review words): precision 13/15 decisive flags (87%), recall
13/18 (72%); all 4 high-confidence flags confirmed. Known false
positives: 1.7 ये, 1.9 मदर्थे, 1.1 मामकाः (the last definitively wrong —
visarga before प is correctly pronounced as upadhmānīya). Known misses:
1.7 विशिष्टा (टा heard as ठा), 1.19 घोषो, 1.20 दृष्ट्वा, 1.32 कृष्ण,
1.33 भोगैः heard as भोगान्.

**Blind spots — always "cannot judge":** retroflex sounds (the model
outputs a retroflex phone in ~0.2% of expected instances, folding
ṣ→ś, ṭ→t, ṇ→n in goldens and learner alike); aspiration (0 aspirated
phones predicted vs 143 expected); vowel duration (alignment squeezes
every phone to 1–2 frames); visarga before kṣ (no example in Chapter
1); ṇa vs na.

**Ear-established rules (applied in display):** visarga before प is
upadhmānīya, an F-like labial fricative; नः before a voiced consonant
becomes नो by sandhi (किं नो राज्येन, 1.33 — correct, not an error); a
flag can be off by one word — check the neighbour when disputed.

**Pending decision — not approved work:** teaching the engine the two
rules above (the G2P fix) was offered 23 Nov 2026 and has not been
answered. It is recorded here so the work is ready to start, but no
builder should implement it as part of this skill until it is explicitly
approved. The same applies to the retroflex-model and vowel-duration
work: planned, not approved, not part of Phase 1.

### 6.5 Phase 2 (scoring API) and Phase 3 (blind spots, more chapters)

Phase 2 connects the §6.4 pipeline behind a server so a new take gets
real per-word scores in the app: package the pipeline as a callable
service, host it over HTTPS, one upload endpoint (audio + verse id),
response in the prototype's per-word shape, explicit send-for-scoring
action (recording alone never uploads), privacy notice before the first
upload, raw audio not retained, honest fallback when the server is
unreachable. Phase 2 is done only when the 22 Nov take re-scored through
the API reproduces the baseline totals within ±2 words and all 4
high-confidence flags are still flagged.

Phase 3 fixes the blind spots (a phoneme model that outputs retroflex
sounds; real vowel-duration measurement) and widens the tutor chapter by
chapter (Chapter 2 next), each new chapter repeating the Chapter 1
pipeline in full — reference spans, expected phone sequences,
inter-reference GOP band, baseline, and an ear-check round measuring
precision and recall the same way. A chapter is never added on verse
text alone.

## 7. Tool surface

The operations this skill enables, as functions over the fetched data
(never by loading the whole corpus into context):

| Operation | Input | Output |
|---|---|---|
| Verse lookup | chapter, verse | Verse text, pada table, anvaya, kāraka graph, graph path or `-` |
| Word search | Devanagari word / surface form | Every matching record, with chapter:verse and its relation |
| Root search | dhātu / lemma from `morph_in_context` | Every occurrence, grouped by verse |
| Kāraka-role search | relation name (कर्ता, कर्म, अधिकरणम्, …) | Verses where a word carries that relation, with the word and its head |
| Anvaya | chapter, verse | Prose-order word sequence from the `poem` field |
| Quiz — translation | chapter, verse | Verse translation + two distractors from other verses in the same chapter, shuffled deterministically (seeded by verse number) |
| Quiz — kriyāpada | chapter, verse range | Verse shown with word chips; answer is the finite verb (§5.6) |
| Practice list | chapter | Words grouped by practice need (retroflex, dropped च, kṣa, soft finals, …) |
| Recitation tutor | chapter | Listen / record / timing feedback / baseline comparison (§6) |

## 8. Out of scope

- Redistributing the raw analysis records (fetch-it-yourself only, §2).
- Bundling, downloading, or re-hosting any golden recitation audio.
- Any book other than the Bhagavad Gita.
- English translations presented as source data (§3.3).
- Analysing new Sanskrit text with no Samsaadhanii analysis (the skill
  reproduces analysis; it does not create it).
- Pronunciation scoring of new recordings in a Phase 1 tutor (§6).
- The two-rule G2P fix, the retroflex model, and vowel-duration
  measurement until explicitly approved (§6.4).
- Accounts, sync, servers, or paywalls around the analysis (§5.8).

## 9. Version history

- 0.1.0 (Dec 2026) — first public draft. Gita only. Reader pipeline
  (fetch → extract → emit → splice → verify → publish) and the Chapter 1
  recitation-tutor pattern, as built for BG-1. Fetch-it-yourself data
  model; no raw records or audio bundled.
