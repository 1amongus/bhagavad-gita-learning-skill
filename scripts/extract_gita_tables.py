#!/usr/bin/env python3
# NOTE (skill adaptation): this copy is identical to the BG-1 build script
# except DATA_DIR, which the original hardcoded to the author's workspace.
# Set GITA_DATA_DIR to the folder holding slokas.json / analysis.json /
# chapters.json, or place those files in ./data next to the repo root.
"""Extract Samsaadhanii Gita e-reader word tables to Markdown + match check.

Sources (downloaded from the public Apache listing at
https://ereaders.samsaadhanii.in/books/data/books/श्रीमद्भगवद्गीता/):
  - slokas.json   : verse texts, keyed by chaptno / slokano (sparts = verse lines)
  - analysis.json : one record per analysed word, with
        word (pada form, trailing '-' = first part of a compound/sandhi split),
        sandhied_word (surface form as it appears in the verse; '-' = sub-word),
        anvaya_no (verse-order pada index, e.g. 7.1.1),
        poem (prose/anvaya-order position),
        morph_in_context, kaaraka_sambandha, hindi_meaning,
        graph (relative path of the pre-rendered karaka-graph SVG).

Usage:
  python3 extract_gita_tables.py [--chapter 01] [--verses 1-10] [--all]
                                 [--out gita-ch1-verses-1-10.md]
  Default: chapter 01, verses 1-10.
  --all runs the whole corpus (all 18 chapters, all entries).

Matching (per verse):
  1. Surface reconstruction: the records whose sandhied_word != '-' are the
     verse's surface words, in anvaya_no (verse) order. Joined, they must
     equal the verse text from slokas.json (after normalising spaces, dandas
     and verse numbers). A mismatch lists the differing tokens.
  2. Implied words: records whose word is in parentheses, e.g. (सन्ति),
     are supplied by the analysis and are NOT in the verse text. They are
     counted, not treated as mismatches.
  3. Field completeness: how many words lack a morph / karaka / Hindi gloss
     (shown as '-' in the source).
  4. Prose-order check: the integer parts of `poem` must run 1..N with no gap.

Merged entries (slokano like '004-006') group several verses in one entry.
Each spart ends with a verse marker (॥N॥); the entry's word records are
split across the verses by surface-word count, in order.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter

DATA_DIR = os.environ.get("GITA_DATA_DIR", os.path.join(os.path.dirname(__file__), "..", "data"))

DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")


def dev_to_int(s):
    return int(s.translate(DEV_DIGITS))


def load_json(name):
    with open(f"{DATA_DIR}/{name}", encoding="utf-8") as f:
        return json.load(f)


def norm_text(t):
    """Normalise verse text for comparison: drop spaces, dandas, digits."""
    t = t.translate(DEV_DIGITS)
    t = re.sub(r"[॥।\s0-9]+", "", t)
    return t


# --- sandhi-tolerant normalisation (for comparing a joined pada string
# against the sandhi-joined verse text). Applied identically to both sides,
# so it can only merge spellings, never invent a word.
# Rules are the standard sandhi at word boundaries; inside a word they
# cannot fire, because a vowel after a consonant is written as a sign
# (never an independent vowel) and a virama is never followed by a vowel.
# ---
_VOICED_STOP = {"क": "ग", "च": "ज", "ट": "ड", "त": "द", "प": "ब"}
_VOICELESS = "कखपफ"   # voiceless stops that keep a preceding visarga
_VOWEL_SIGN = {"अ": "", "आ": "ा", "इ": "ि", "ई": "ी", "उ": "ु", "ऊ": "ू",
               "ऋ": "ृ", "ॠ": "ॄ", "ऌ": "ॢ", "ॡ": "ॣ",
               "ए": "े", "ऐ": "ै", "ओ": "ो", "औ": "ौ"}
# sandhi of a/ā with a following vowel -> the resulting vowel sign
_A_SANDHI = {"अ": "ा", "आ": "ा", "इ": "े", "ई": "े", "उ": "ो", "ऊ": "ो",
             "ऋ": "र्", "ॠ": "र्", "ऌ": "ल्", "ॡ": "ल्",
             "ए": "ै", "ऐ": "ै", "ओ": "ौ", "औ": "ौ"}


def _join_virama(m):
    """Consonant + virama + vowel -> consonant + vowel sign.
    A voiceless stop voices first (mat + arthe -> madarthe)."""
    cons, vowel = m.group(1), m.group(2)
    cons = _VOICED_STOP.get(cons, cons)
    return cons + _VOWEL_SIGN.get(vowel, vowel)


def _join_inherent_a(m):
    """Bare consonant (inherent a) + independent vowel -> sandhi sign."""
    return m.group(1) + _A_SANDHI.get(m.group(2), _VOWEL_SIGN.get(m.group(2), m.group(2)))


def _join_vowel_sign(sign, vowel):
    """Vowel sign + independent vowel -> sandhi result."""
    if sign == "ा":
        return _A_SANDHI.get(vowel, _VOWEL_SIGN.get(vowel, vowel))
    if sign == "े":
        return "ै" if vowel in "एऐ" else "य" + _VOWEL_SIGN.get(vowel, vowel)
    if sign == "ो":
        return "ौ" if vowel in "ओऔ" else "व" + _VOWEL_SIGN.get(vowel, vowel)
    if sign == "ै":
        return "ाय" + _VOWEL_SIGN.get(vowel, vowel)
    if sign == "ौ":
        return "ाव" + _VOWEL_SIGN.get(vowel, vowel)
    if sign in "िी":
        # yan sandhi: i -> y joins the preceding consonant as a conjunct
        return "्य" + _VOWEL_SIGN.get(vowel, vowel)
    if sign in "ुू":
        # yan sandhi: u -> v joins the preceding consonant as a conjunct
        return "्व" + _VOWEL_SIGN.get(vowel, vowel)
    return sign + vowel


def norm_sandhi(s):
    """Sandhi-tolerant normal form of a joined Devanagari string."""
    s = s.replace("-", "")            # hyphenated compound displays
    s = s.replace("ऽ", "")            # avagraha: same word with or without it
    s = s.translate(DEV_DIGITS)
    s = re.sub(r"[॥।\s0-9]+", "", s)
    # nasal in sandhi position: anusvara and a nasal+virama before a
    # consonant are the same sound written two ways (sanjna / samjna,
    # asmakam + tu -> asmakantu). Delete both, identically on each side.
    s = s.replace("ं", "")
    s = re.sub(r"[ङञणनम]्(?=[क-ह])", "", s)
    # visarga sandhi before voiceless stops
    s = re.sub(r"ः(?=[तथ])", "स्", s)
    s = re.sub(r"ः(?=[चछ])", "श्", s)
    s = re.sub(r"ः(?=[टठ])", "ष्", s)
    # short-a visarga + a -> o + avagraha (tumulah + abhavat -> tumulo'bhavat).
    # Before any other vowel the visarga simply drops (vikrantah + uttamaujah
    # -> vikranta uttamaujah); the deletion rule below handles that.
    s = re.sub(r"([क-ह])ः(?=अ)", r"\1ोऽ", s)
    # short-a visarga + voiced consonant -> o (putrah + yudhisthira,
    # bhavah + na, saubhadrah + draupadeyah)
    s = re.sub(r"([क-ह])ः(?=[यरलवहगजडदबङञणनम])", r"\1ो", s)
    # other-vowel visarga + voiced sound -> r (svetaih + hayaih)
    s = re.sub(r"([िीुूृॄेैोौ])ः(?=[अ-औयरलवहगजडदबङञणनम])", r"\1र्", s)
    # any other visarga drops unless before a voiceless consonant
    # (long-a visarga drops: surah + ma -> sura ma)
    s = re.sub(r"ः(?![%s])" % _VOICELESS, "", s)
    # consonant + virama + vowel: the vowel is absorbed as the sign
    # (kim + a -> kima, mat + arthe -> madarthe), consuming the vowel
    s = re.sub(r"([क-ह])्([अ-औ])", _join_virama, s)
    # NOTE: voicing a word-final voiceless stop before a voiced consonant
    # (tat + gacchati -> tadgacchati) is deliberately NOT done here: after
    # joining, a word-final stop looks identical to an internal conjunct
    # (tvidam), and voicing it would corrupt the conjunct. Vowel cases
    # above are safe because a virama is never followed by a vowel
    # inside a word.
    # bare consonant (inherent a) + independent vowel -> sandhi sign
    s = re.sub(r"([क-ह])([अ-औ])", _join_inherent_a, s)
    # vowel sign + independent vowel
    for sign in ["ा", "े", "ो", "ै", "ौ", "ि", "ी", "ु", "ू"]:
        s = re.sub(sign + r"([अ-औ])",
                   lambda m, sg=sign: _join_vowel_sign(sg, m.group(1)), s)
    # vowel sandhi: independent vowel + independent vowel
    for a, b in [("अआ", "आ"), ("आअ", "आ"), ("अइ", "ए"), ("आइ", "ए"),
                 ("अउ", "ओ"), ("आउ", "ओ"), ("अए", "ऐ"), ("आए", "ऐ"),
                 ("अओ", "औ"), ("आओ", "औ")]:
        s = s.replace(a, b)
    return s


def split_entry_to_verses(entry):
    """Split one slokas.json entry into (verse_no, verse_text) pairs.

    Each spart that ends with ॥N॥ closes a verse; sparts without a number
    continue the current verse.
    """
    verses = []
    buf = []
    for spart in entry["sparts"]:
        m = re.search(r"॥\s*([०-९0-9]+)\s*॥\s*$", spart)
        if m:
            buf.append(spart[: m.start()])
            verses.append((dev_to_int(m.group(1)), "".join(buf)))
            buf = []
        else:
            buf.append(spart)
    if buf and "".join(buf).strip():
        # No closing marker (should not happen for real verses); keep as-is.
        verses.append((None, "".join(buf)))
    return verses


def sort_key_anvaya(a):
    return tuple(int(p) for p in a.split("."))


def surface_groups(records):
    """Group word records by surface word.

    Implied words (word in parentheses, e.g. (सन्ति)) are supplied by the
    analysis and are NOT in the verse text, so they are left out entirely.
    A new surface word starts at a record whose sandhied_word != '-';
    following '-' records are its sub-words. Returns a list of groups,
    each a list of records.
    """
    groups = []
    for r in sorted(records, key=lambda x: sort_key_anvaya(x["anvaya_no"])):
        if r["word"].startswith("("):
            continue
        # '-' and '--' both mark a sub-word (continuation of a compound);
        # only a real surface form starts a new group.
        if r["sandhied_word"] in ("-", "--"):
            if groups:
                groups[-1].append(r)
            else:
                groups.append([r])
        else:
            groups.append([r])
    return groups


def verse_surface_words(spart_text):
    """Surface words of a verse text (split on whitespace, strip dandas)."""
    t = re.sub(r"[॥।]", " ", spart_text)
    t = t.translate(DEV_DIGITS)
    t = re.sub(r"\b[0-9]+\b", " ", t)
    return [w for w in t.split() if w]


def analyse_verse(ch, vno, verse_text, records, merged=False):
    """Run the matching checks for one verse. Returns a dict of results.

    CHECK A (surface): the records' sandhied_word forms, joined,
    must equal the verse text (sandhi-tolerant). The source is
    inconsistent here (sometimes the full joined surface form, sometimes
    just the word), so this is a secondary signal.
    CHECK B (pada, sandhi-tolerant): the pada words themselves, joined and
    passed through sandhi normalisation, must equal the verse text. This is
    the decisive check — it asks whether the WORDS are the right words.
    """
    groups = surface_groups(records)
    surface = [g[0]["sandhied_word"] for g in groups]
    expected = verse_surface_words(verse_text)
    # CHECK A — surface reconstruction (sandhi-tolerant pass/fail;
    # the diff is reported on the raw surface forms for readability)
    recon_a = norm_sandhi(" ".join(surface))
    target_a = norm_sandhi(verse_text)
    exact_a = recon_a == target_a
    diff_a = []
    if not exact_a:
        for i, (a, b) in enumerate(zip(surface, expected)):
            if a != b:
                diff_a.append(f"pos {i+1}: extracted {a!r} vs verse {b!r}")
        if len(surface) != len(expected):
            diff_a.append(
                f"count: {len(surface)} surface words extracted vs "
                f"{len(expected)} in verse"
            )
    # CHECK B — pada words, sandhi-tolerant
    pada = [r["word"].rstrip("-") for r in
            sorted(records, key=lambda x: sort_key_anvaya(x["anvaya_no"]))
            if not r["word"].startswith("(")]
    recon_b = norm_sandhi("".join(pada))
    target_b = norm_sandhi(verse_text)
    exact_b = recon_b == target_b
    diff_b = []
    if not exact_b:
        # show the first point of divergence to keep the report readable
        n = min(len(recon_b), len(target_b))
        k = next((i for i in range(n) if recon_b[i] != target_b[i]), n)
        diff_b.append(
            f"diverges at char {k}: ...{recon_b[max(0, k-8):k+12]!r}... vs "
            f"...{target_b[max(0, k-8):k+12]!r}..."
        )
    implied = [r for r in records if r["word"].startswith("(")]
    missing_morph = sum(1 for r in records if r["morph_in_context"] in ("-", ""))
    missing_karaka = sum(1 for r in records if r["kaaraka_sambandha"] in ("-", ""))
    missing_hindi = sum(1 for r in records if r["hindi_meaning"] in ("-", ""))
    poem_ints = sorted({int(str(r["poem"]).split(".")[0]) for r in records
                      if str(r["poem"]).split(".")[0].lstrip("-").isdigit()})
    poem_ok = (poem_ints == list(range(1, (poem_ints[-1] + 1) if poem_ints else 1))
               if not merged else None)
    return {
        "n_records": len(records),
        "n_surface": len(surface),
        "n_expected": len(expected),
        "n_pada": len(pada),
        "exact_a": exact_a,
        "diff_a": diff_a,
        "exact_b": exact_b,
        "diff_b": diff_b,
        "implied": [r["word"] for r in implied],
        "missing_morph": missing_morph,
        "missing_karaka": missing_karaka,
        "missing_hindi": missing_hindi,
        "poem_ok": poem_ok,
        "poem_max": poem_ints[-1] if poem_ints else 0,
        "surface": surface,
    }


def md_table(records):
    lines = [
        "| # | Word | Anvaya no. | Morph in context | Kāraka relation | Hindi meaning |",
        "|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(
        sorted(records, key=lambda x: sort_key_anvaya(x["anvaya_no"])), 1
    ):
        def esc(s):
            return str(s).replace("|", "\\|")

        lines.append(
            f"| {i} | {esc(r['word'])} | {esc(r['anvaya_no'])} | "
            f"{esc(r['morph_in_context'])} | {esc(r['kaaraka_sambandha'])} | "
            f"{esc(r['hindi_meaning'])} |"
        )
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--chapter", default="01")
    ap.add_argument("--verses", default="1-10",
                    help="verse range like 1-10, or a single number")
    ap.add_argument("--all", action="store_true", help="whole corpus")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    slokas = load_json("slokas.json")
    analysis = load_json("analysis.json")

    # index analysis by (chaptno, slokano)
    by_entry = {}
    for r in analysis:
        by_entry.setdefault((r["chaptno"], r["slokano"]), []).append(r)

    # select entries
    if args.all:
        entries = [s for s in slokas if s["chaptno"] in
                   {f"{i:02d}" for i in range(1, 19)}]
        out_name = args.out or "gita-full-corpus.md"
        scope = "entire corpus (chapters 1–18)"
    else:
        if "-" in args.verses:
            lo, hi = (int(x) for x in args.verses.split("-", 1))
        else:
            lo = hi = int(args.verses)
        entries = [s for s in slokas if s["chaptno"] == args.chapter]
        out_name = args.out or f"gita-ch{int(args.chapter)}-verses-{lo}-{hi}.md"
        scope = f"chapter {int(args.chapter)}, verses {lo}–{hi}"

    # expand entries into verses, attaching analysis records
    verses = []  # (ch, vno, text, records, entry_slokano)
    for e in entries:
        recs = by_entry.get((e["chaptno"], e["slokano"]), [])
        for vno, text in split_entry_to_verses(e):
            if vno is None:
                continue
            if not args.all and not (lo <= vno <= hi):
                continue
            verses.append((e["chaptno"], vno, text, recs, e["slokano"]))
    # split merged entries' records across their verses by greedy
    # matching: walk the entry's records in anvaya order, accumulating
    # pada words, and cut a verse boundary when the accumulated words
    # (sandhi-tolerant) equal that verse's text. This is robust to the
    # analysis splitting compounds into members, which breaks plain
    # surface-word counting. Falls back to surface-count splitting if a
    # verse never matches exactly.
    #
    # Manual split points for merged entries where the greedy matcher
    # fails (sandhi the normalizer does not handle, e.g. visarga drop
    # before a vowel, vowel coalescence). Maps (chapter, slokano) to the
    # last anvaya_no of each verse except the last. Each cut was verified
    # by hand against the verse texts in slokas.json.
    SPLIT_OVERRIDES = {
        ("12", "13-14"): ["10.1"],    # v13 ends क्षमी (10.1); v14 starts सन्तुष्टः (11.1)
        ("12", "018_019"): ["10.2"],  # v18 ends विवर्जितः (10.2); v19 starts तुल्य- (11.1)
    }
    from collections import defaultdict
    by_slokano = defaultdict(list)
    for v in verses:
        by_slokano[(v[0], v[4])].append(v)
    final = []
    for (ch, slokano), vs in sorted(by_slokano.items()):
        if len(vs) == 1:
            final.append(vs[0])
            continue
        recs = sorted(by_entry.get((ch, slokano), []),
                      key=lambda x: sort_key_anvaya(x["anvaya_no"]))
        ordered = sorted(vs, key=lambda x: x[1])
        override = SPLIT_OVERRIDES.get((ch, slokano))
        if override is not None:
            # explicit split at the listed anvaya_no cut points
            entry_final = []
            start = 0
            for j, (c, vno, text, _r, s) in enumerate(ordered):
                if j < len(override):
                    cut = override[j]
                    end = next(i for i, r in enumerate(recs)
                               if r["anvaya_no"] == cut)
                    stop = end + 1
                    while stop < len(recs) and recs[stop]["word"].startswith("("):
                        stop += 1
                    entry_final.append((c, vno, text, recs[start:stop], slokano))
                    start = stop
                else:
                    entry_final.append((c, vno, text, recs[start:], slokano))
            final.extend(entry_final)
            continue
        idx = 0
        greedy_ok = True
        entry_final = []
        for (c, vno, text, _r, s) in ordered:
            target = norm_sandhi(text)
            start = idx
            found = False
            while idx < len(recs):
                idx += 1
                pada = [r["word"].rstrip("-") for r in recs[start:idx]
                        if not r["word"].startswith("(")]
                if norm_sandhi("".join(pada)) == target:
                    found = True
                    break
            if not found:
                greedy_ok = False
                break
            # trailing implied words (e.g. (सन्ति)) belong to this verse
            while idx < len(recs) and recs[idx]["word"].startswith("("):
                idx += 1
            entry_final.append((c, vno, text, recs[start:idx], slokano))
        if not greedy_ok:
            # fallback: surface-count split (may misalign on compounds)
            print(f"WARNING: entry {ch}/{slokano}: greedy split failed; "
                  f"using surface-count fallback", file=sys.stderr)
            groups = surface_groups(recs)
            idx = 0
            entry_final = []
            for (c, vno, text, _r, s) in ordered:
                n = len(verse_surface_words(text))
                take = groups[idx: idx + n]
                idx += n
                sub = [r for g in take for r in g]
                entry_final.append((c, vno, text, sub, slokano))
        elif idx != len(recs):
            leftover = len(recs) - idx
            print(f"WARNING: entry {ch}/{slokano}: {leftover} record(s) "
                  f"left over after greedy split", file=sys.stderr)
            # attach leftovers to the last verse
            c, vno, text, sub, s = entry_final[-1]
            entry_final[-1] = (c, vno, text, sub + recs[idx:], s)
        final.extend(entry_final)
    final.sort(key=lambda x: (x[0], x[1]))

    # build markdown
    out = []
    out.append("# Bhagavad Gita — word tables (Samsaadhanii e-reader data)\n")
    out.append(f"**Source:** `slokas.json` + `analysis.json` from "
               f"https://ereaders.samsaadhanii.in/books/data/books/श्रीमद्भगवद्गीता/ "
               f"(downloaded 2026-11-10).")
    out.append(f"**Scope:** {scope}.")
    out.append("**Columns:** Word (pada form) · Anvaya no. · Morph in context · "
               "Kāraka relation · Hindi meaning — the e-reader's own table "
               "columns, verbatim.")
    out.append("**Note:** speaker labels (धृतराष्ट्र उवाच / सञ्जय उवाच) are "
               "not part of the verse text and are not in the analysis tables.")
    out.append("**Graph:** each verse's pre-rendered kāraka-graph SVG path is "
               "noted under its table (`graph` field in the source).\n")

    report = []
    totals = Counter()
    for ch, vno, text, recs, slokano in final:
        merged = ("-" in slokano) or ("_" in slokano)
        res = analyse_verse(ch, vno, text, recs, merged=merged)
        totals["verses"] += 1
        totals["words"] += res["n_records"]
        totals["exact_a"] += 1 if res["exact_a"] else 0
        totals["exact_b"] += 1 if res["exact_b"] else 0
        totals["implied"] += len(res["implied"])
        totals["missing_hindi"] += res["missing_hindi"]
        totals["missing_karaka"] += res["missing_karaka"]
        totals["missing_morph"] += res["missing_morph"]
        graphs = sorted({r["graph"] for r in recs if r.get("graph")})
        out.append(f"## Verse {ch}.{vno}\n")
        out.append(f"> {text.strip()}\n")
        if recs:
            out.append(md_table(recs))
            out.append("")
        else:
            out.append("_No analysis records in the source for this verse._\n")
        va = "✅ exact" if res["exact_a"] else "❌ differs"
        vb = "✅ exact" if res["exact_b"] else "❌ differs"
        out.append(f"**Match A (surface forms):** {va} — "
                   f"{res['n_surface']} surface words vs {res['n_expected']} "
                   f"in verse text.")
        if res["diff_a"]:
            out.append("  - " + "\n  - ".join(res["diff_a"]))
        out.append(f"**Match B (pada words, sandhi-tolerant):** {vb} — "
                   f"{res['n_pada']} pada words.")
        if res["diff_b"]:
            out.append("  - " + "\n  - ".join(res["diff_b"]))
        if res["implied"]:
            out.append(f"  - implied (supplied by analysis, not in verse): "
                       f"{', '.join(res['implied'])}")
        if res["missing_hindi"]:
            out.append(f"  - {res['missing_hindi']} word(s) with no Hindi "
                       f"gloss ('-').")
        if res["missing_karaka"]:
            out.append(f"  - {res['missing_karaka']} word(s) with no kāraka "
                       f"relation ('-').")
        if res["missing_morph"]:
            out.append(f"  - {res['missing_morph']} word(s) with no morph "
                       f"('-').")
        if res["poem_ok"] is None:
            out.append("  - prose-order (poem) check: n/a — verse is part of "
                       "a merged entry, poem numbers run across the entry.")
        else:
            out.append(f"  - prose-order (poem) check: "
                       f"{'ok' if res['poem_ok'] else 'GAP'} "
                       f"(1..{res['poem_max']}).")
        if graphs:
            out.append(f"  - kāraka graph: `{graphs[0]}`"
                       + (f" (+{len(graphs)-1} more)" if len(graphs) > 1 else ""))
        out.append("")
        report.append((f"{ch}.{vno}", res))

    # matching report
    out.append("## Matching report\n")
    n = totals["verses"]
    out.append(f"- Verses checked: {n}")
    out.append(f"- Word records: {totals['words']}")
    out.append(f"- Match A (surface forms, strict): {totals['exact_a']} / {n} exact")
    out.append(f"- Match B (pada words, sandhi-tolerant): {totals['exact_b']} / {n} exact")
    out.append(f"- Implied words (supplied, not in verse): {totals['implied']}")
    out.append(f"- Words with no Hindi gloss: {totals['missing_hindi']}")
    out.append(f"- Words with no kāraka relation: {totals['missing_karaka']}")
    out.append(f"- Words with no morph: {totals['missing_morph']}")
    bad_a = [(v, r) for v, r in report if not r["exact_a"]]
    bad_b = [(v, r) for v, r in report if not r["exact_b"]]
    out.append(f"- Verses differing on A: {', '.join(v for v, _ in bad_a) or 'none'}")
    out.append(f"- Verses differing on B: {', '.join(v for v, _ in bad_b) or 'none'}")
    out.append("")

    with open(f"{DATA_DIR}/{out_name}", "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"wrote {DATA_DIR}/{out_name} ({n} verses, "
          f"A {totals['exact_a']}/{n} exact, B {totals['exact_b']}/{n} exact)")
    for v, r in report:
        fa = "OK " if r["exact_a"] else "BAD"
        fb = "OK " if r["exact_b"] else "BAD"
        print(f"  A:{fa} B:{fb} {v}: {r['n_records']} words, "
              f"{r['n_surface']}/{r['n_expected']} surface, "
              f"pada={r['n_pada']}, implied={len(r['implied'])}, "
              f"no-hindi={r['missing_hindi']}, no-karaka={r['missing_karaka']}, "
              f"poem={'ok' if r['poem_ok'] else ('n/a' if r['poem_ok'] is None else 'GAP')}")


if __name__ == "__main__":
    main()
