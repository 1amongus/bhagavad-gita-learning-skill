# Bhagavad Gita Learning Skill

A skill for AI agents that build Bhagavad Gita learning practice and
tutors — guided readers, word-form tables, anvaya and kāraka graphs,
quizzes, and recitation tutors — from the Samsaadhanii e-reader's
grammatical analysis of the Gita.

> "BG-1 is a free, guided way to learn the Bhagavad Gita through its
> Sanskrit grammar — every verse with its anvaya, karaka relations, and
> word forms, exactly as analysed by Samsaadhanii."

**Scope: the Bhagavad Gita only.** No other book.

## What this is

Most Gita apps lead with translation. This skill leads with grammar. An
agent using it can build, for any Gita verse: the padaccheda (word
split), the anvaya (prose order), the kāraka graph (who did what to
whom, and how each word relates to the verb), and each word's form —
kriyāpada or nāmapada — in Sanskrit with limited English. It can also
build quizzes (translation multiple-choice; identify-the-finite-verb)
and a recitation tutor (listen, record, timing feedback, baseline
comparison) in the pattern proven for Chapter 1.

The expertise lives in the data and the checks, not in the agent: the
skill teaches the agent to fetch the analysis from Samsaadhanii, run the
same pipeline that built BG-1, and verify every step — including the
places where a careless build goes wrong (merged verses, dyotaka
relations, non-finite verbs mistaken for the kriyāpada).

## Attribution

Verse analysis is from the **Samsaadhanii e-reader, Computational
Linguistics Group, University of Hyderabad**, developed under the
guidance of **Prof. Amba Kulkarni** —
https://sanskrit.uohyd.ac.in/scl/ — e-reader:
https://ereaders.samsaadhanii.in/books/ereaders/

Prof. Kulkarni granted full permission to render Samsaadhanii books
(14 November 2026), including other Samsaadhanii books. That permission
covers **rendering**. It does not cover redistributing the raw analysis
data — which is why this skill never bundles the data: every user fetches
it from Samsaadhanii's own public directory (see Quick start). Every
output built with this skill must carry the attribution above.

## Who it is for

- **Sanskrit teachers and course organisers** who want a trustworthy,
  free reference they can point students to mid-lesson.
- **Enrolled Gita-grammar learners** working through the chapters with
  Samsaadhanii — anvaya and word forms for tonight's verse, fast, on a
  phone.
- **Self-study Sanskrit learners** who want structure: a path, not a
  pile of PDFs.
- **Gita study groups and chanting circles** who want deeper
  understanding of verses they already chant.
- **Builders** who want to make their own learning practice or tutor
  with an AI agent, on source-faithful data.

It is not for casual readers seeking a translation: the interface is
mostly in Sanskrit, and the skill reproduces analysis — it does not
translate.

## Contents

| File | What it is |
|---|---|
| `SKILL.md` | The agent playbook — the file an agent loads. Workflow, hard rules, tool surface. |
| `SPEC.md` | The full specification: purpose, scope and permission, data model, workflow, guardrails, recitation tutor, tool surface, out of scope. |
| `README.md` | This file — how to use the skill. |
| `LICENSE` | MIT for the skill's own text and code. The Samsaadhanii data is NOT covered by it. |
| `docs/field-glossary.md` | The 25 analysis fields explained in plain language. |
| `examples/chapter-1/verses-1-1-1-2.md` | A small worked example: verses 1.1–1.2 end to end. |
| `scripts/extract_gita_tables.py` | Extract per-chapter Markdown tables from the fetched JSONs, with match checks. |
| `scripts/gen2.py` | Shared generator core: Markdown tables → anvaya / kāraka / pada app data. |
| `scripts/emit_ch5.py` | Template for the emit step (chapter 5 build). |
| `scripts/splice_ch5.py` | Template for the splice step (insert data into the app). |
| `scripts/verify_ch5.js` | Template for the verify step (Node; syntax + structural checks). |
| `scripts/recitation/sanskrit_g2p.py` | Deterministic Sanskrit G2P: sandhied Devanagari text → phone sequence (for the tutor pipeline). |

## Quick start

### 1. Load the skill

Give your agent this repo and ask it to read `SKILL.md`. That file is
the playbook; `SPEC.md` is the reference it consults for detail.

### 2. Fetch the data (the agent does this)

Download three files from the public data directory of the
Samsaadhanii e-reader (a plain Apache listing — no login, no API key):

```
https://ereaders.samsaadhanii.in/books/data/books/श्रीमद्भगवद्गीता/
```

- `slokas.json` — 658 sloka entries (verse texts)
- `analysis.json` — 11,719 word records, 25 fields each
- `chapters.json` — chapter list `01`–`18`

Verify the fetch: 11,719 records, 658 entries, 18 chapters. Do not
commit the fetched files to a repo that redistributes them.

### 3. Ask for what you want

Examples of things to ask your agent (all Gita-only):

- "Build a guided reader for Chapter 3, in the BG-1 pattern."
- "Show me the full analysis of Gita 2.47 — pada table, anvaya, and
  kāraka graph."
- "Find every verse where कृ appears as the kartā."
- "Build a kriyāpada quiz for Chapter 1, verses 1–10."
- "Build a recitation tutor for Chapter 1 in the Phase 1 pattern —
  listen, record, timing feedback only."

### 4. Check the output

Every build must pass the skill's verification: match checks in the
extract step, the verify script after splicing, merged-entry counts
checked against `analysis.json` directly (never only against an
extraction file), and the attribution line present. If a verse has no
source analysis (7.30, 13.27), it shows verse text only — never invented
analysis.

## The pipeline in one paragraph

Fetch the three JSONs from Samsaadhanii → extract per-chapter Markdown
tables with match checks (`extract_gita_tables.py`) → emit app data
(anvaya / kāraka / pada) with the generator core (`gen2.py` +
`emit_ch*.py`) → splice the data into the single-file app
(`splice_ch*.py`) → verify (syntax + structural checks,
`verify_ch*.js`, plus merged-entry counts against `analysis.json`) →
publish on GitHub Pages (allow ~15 minutes for CDN cache lag; verify
with a cache-busting `?v=<commit>` URL). The reference implementation
is BG-1: https://1amongus.github.io/BG-1/ (repo:
https://github.com/1amongus/BG-1).

## Rules that govern everything built with this skill

1. **Stick to the source.** Analysis reproduced verbatim; the builder's
   contribution is interface and presentation only.
2. **`-` means absent.** Never replace a missing value with a guess.
3. **Filter by book.** Only 11,695 of the 11,719 records are Gita.
4. **Merged entries verified against `analysis.json` directly.**
5. **Dyotaka relations are grayed, never hidden**, and the data is
   never changed.
6. **Kriyāpada quiz: finite verbs only**, decided by lakāra in the
   morph — never by the graph hub.
7. **Attribute Samsaadhanii on every screen.**
8. **Non-commercial, open source.** No paywall, no account wall, no ads.
9. **No audio is ever bundled.** Reference audio is linked, never
   re-hosted.
10. **Where the model cannot judge a sound, say so.** No fake verdicts.

See `SKILL.md` and `SPEC.md` for the full text of each rule.

## License

MIT for the skill's own text and code — see `LICENSE`. The Samsaadhanii
data itself is NOT covered by this license and remains theirs; each user
fetches it from the source. The golden recitation recordings are not
included and are not covered by any permission in this repo.

## Credits

- Verse analysis: the Samsaadhanii e-reader, Computational Linguistics
  Group, University of Hyderabad — https://sanskrit.uohyd.ac.in/scl/ —
  developed under the guidance of Prof. Amba Kulkarni.
- Permission to render these books, including other Samsaadhanii books,
  granted by Prof. Kulkarni on 14 November 2026.
- Skill drafted by Sarath Oruganti, December 2026, from the BG-1 build
  and the Gita recitation-tutor work. Non-commercial, open-source intent.
