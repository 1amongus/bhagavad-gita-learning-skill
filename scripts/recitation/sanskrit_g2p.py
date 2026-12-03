# NOTE (skill adaptation): unchanged from the recitation-tutor pipeline,
# except this header. It is self-contained and takes no paths: it maps
# sandhied Devanagari text to a phone sequence. VOCAB_MAP is filled in
# from the wav2vec2-espeak model's vocab.json at runtime (see SPEC.md).
"""Deterministic Sanskrit G2P: sandhied Devanagari text -> phoneme sequence.

Sanskrit orthography is (nearly) phonemic, so this is a direct
transliteration with virama/matra handling, run on the SANDHIED verse
text (surface forms already encode sandhi: pāṇḍavāścaiva, kimakurvata...).

Output phones are IPA-ish symbols; `VOCAB_MAP` (filled in from the
wav2vec2-espeak model's vocab.json at runtime) rewrites them to the exact
tokens the model knows. Anything not in the vocab is reported, never
silently dropped.

Anusvāra (ं): assimilates to the following consonant's place
(ṅ before velars, ñ before palatals, ṇ before retroflexes, n before
dentals, m before labials); word-final -> m.
Visarga (ः): h (the sandhied text already carries its assimilated forms).
Avagraha (ऽ): silent (marks an elided a) — skipped.
"""

VIRAMA = "\u094d"
ANUSVARA = "\u0902"
VISARGA = "\u0903"
CANDRABINDU = "\u0901"
AVAGRAHA = "\u093d"
NUKTA = "\u093c"

# Independent vowels
INDEP_VOWEL = {
    "अ": "a", "आ": "aː", "इ": "i", "ई": "iː", "उ": "u", "ऊ": "uː",
    "ऋ": "r̩", "ॠ": "r̩ː", "ऌ": "l̩", "ॡ": "l̩ː",
    "ए": "eː", "ऐ": "aɪ", "ओ": "oː", "औ": "aʊ",
}
# Dependent vowel signs (matras) — replace the inherent 'a'
MATRA = {
    "ा": "aː", "ि": "i", "ी": "iː", "ु": "u", "ू": "uː",
    "ृ": "r̩", "ॄ": "r̩ː", "ॢ": "l̩", "ॣ": "l̩ː",
    "े": "eː", "ै": "aɪ", "ो": "oː", "ौ": "aʊ",
    "ॆ": "e", "ॊ": "o",
}
# Consonants (base phone; aspirated/voiced kept distinct)
CONSONANT = {
    "क": "k", "ख": "kʰ", "ग": "ɡ", "घ": "ɡʱ", "ङ": "ŋ",
    "च": "tʃ", "छ": "tʃʰ", "ज": "dʒ", "झ": "dʒʱ", "ञ": "ɲ",
    "ट": "ʈ", "ठ": "ʈʰ", "ड": "ɖ", "ढ": "ɖʱ", "ण": "ɳ",
    "त": "t", "थ": "tʰ", "द": "d", "ध": "dʱ", "न": "n",
    "प": "p", "फ": "pʰ", "ब": "b", "भ": "bʱ", "म": "m",
    "य": "j", "र": "r", "ल": "l", "व": "ʋ",
    "श": "ʃ", "ष": "ʂ", "स": "s", "ह": "h",
    "ळ": "ɭ", "क्ष": "kʂ", "ज्ञ": "dʒɲ",
}
# Place class of a consonant phone, for anusvara assimilation
VELAR = {"k", "kʰ", "ɡ", "ɡʱ", "ŋ"}
PALATAL = {"tʃ", "tʃʰ", "dʒ", "dʒʱ", "ɲ", "ʃ"}
RETROFLEX = {"ʈ", "ʈʰ", "ɖ", "ɖʱ", "ɳ", "ʂ"}
DENTAL = {"t", "tʰ", "d", "dʱ", "n", "s"}
LABIAL = {"p", "pʰ", "b", "bʱ", "m", "ʋ"}


def _anusvara_phone(next_phone):
    if next_phone in VELAR:
        return "ŋ"
    if next_phone in PALATAL:
        return "ɲ"
    if next_phone in RETROFLEX:
        return "ɳ"
    if next_phone in DENTAL:
        return "n"
    if next_phone in LABIAL:
        return "m"
    return "m"


def word_to_phones(word):
    """One sandhied word -> list of phone strings.
    Aspiration is canonicalized to U+02B0 (ʰ, as in the espeak vocab);
    any U+02B1 (ʱ) in the tables is normalized here."""
    chars = [c for c in word if c != NUKTA]
    phones = []
    i = 0
    n = len(chars)
    while i < n:
        c = chars[i]
        if c in INDEP_VOWEL:
            phones.append(INDEP_VOWEL[c])
            i += 1
            continue
        if c in CONSONANT:
            base = CONSONANT[c]
            # collect a consonant cluster: C + virama + C + virama + C ...
            cluster = [base]
            j = i + 1
            while j + 1 < n and chars[j] == VIRAMA and chars[j + 1] in CONSONANT:
                cluster.append(CONSONANT[chars[j + 1]])
                j += 2
            # after the cluster: matra (vowel), virama (no vowel, dead),
            # anusvara/visarga, or end-of-word (inherent a on last C only)
            if j < n and chars[j] in MATRA:
                phones.extend(cluster)
                phones.append(MATRA[chars[j]])
                j += 1
            elif j < n and chars[j] == VIRAMA:
                phones.extend(cluster)
                j += 1  # dead consonant(s), no inherent vowel
            else:
                phones.extend(cluster)
                phones.append("a")  # inherent a on the last consonant
            i = j
            continue
        if c in (ANUSVARA, CANDRABINDU):
            # nasal coda; assimilate to the next consonant phone if known
            nxt = None
            k = i + 1
            if k < n and chars[k] in CONSONANT:
                nxt = CONSONANT[chars[k]]
            phones.append(_anusvara_phone(nxt))
            i += 1
            continue
        if c == VISARGA:
            phones.append("h")
            i += 1
            continue
        if c == AVAGRAHA:
            i += 1  # silent
            continue
        # punctuation / dandas / digits / spaces: skip
        i += 1
    # canonicalize aspiration marker to U+02B0 (vocab uses ʰ, not ʱ)
    return [p.replace("\u02b1", "\u02b0") for p in phones]


def verse_to_phones(text):
    """Full verse text -> (phones, word_index per phone, words)."""
    words = text.split()
    phones, widx = [], []
    for wi, w in enumerate(words):
        ps = word_to_phones(w)
        phones.extend(ps)
        widx.extend([wi] * len(ps))
    return phones, widx, words


if __name__ == "__main__":
    # correctness bar: 1.1 / 1.2 from the ground-truth sheet
    v11 = "धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः मामकाः पाण्डवाश्चैव किमकुर्वत सञ्जय"
    v12 = "दृष्ट्वा तु पाण्डवानीकं व्यूढं दुर्योधनस्तदा आचार्यमुपसङ्गम्य राजा वचनमब्रवीत्"
    for v in (v11, v12):
        ph, wi, words = verse_to_phones(v)
        print(len(words), "words ->", len(ph), "phones")
        print(" ".join(ph))
        print()
