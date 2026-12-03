# Worked example — Chapter 1, verses 1.1–1.2, end to end

This is the smallest complete pass through the skill: two verses, from
the fetched source files to the four app outputs (analysis excerpt,
anvaya, kāraka graph, pada table) plus the quiz answer. Every value
below is copied from the retrieved source files or from the BG-1 app
data built from them. Reproduce these shapes exactly when you build for
other verses.

Source: `slokas.json` + `analysis.json` from
`https://ereaders.samsaadhanii.in/books/data/books/श्रीमद्भगवद्गीता/`
(retrieved 10 Nov 2026). Attribution: verse analysis from the
Samsaadhanii e-reader, Computational Linguistics Group, University of
Hyderabad, under the guidance of Prof. Amba Kulkarni.

## Verse 1.1

> धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः। मामकाः पाण्डवाश्चैव किमकुर्वत सञ्जय॥1॥

13 source records (`01.001`). Graph field:
`assets/graphs/01_001_1.svg` (a name only — the graph is drawn from the
relation data, not fetched).

### Analysis excerpt (verbatim from the source)

| # | Word | Anvaya no. | Morph in context | Kāraka relation | Hindi meaning |
|---|---|---|---|---|---|
| 1 | धर्म- | 1.1 | धर्मन् | षष्ठी-तत्पुरुषः,1.2 | धर्मभूमि_में |
| 2 | क्षेत्रे | 1.2 | क्षेत्र{नपुं;7;एक} | विशेषणम्,2.2 | - |
| 3 | कुरु- | 2.1 | कुरु | षष्ठी-तत्पुरुषः,2.2 | कुरुक्षेत्र_में |
| 4 | क्षेत्रे | 2.2 | क्षेत्र{नपुं;7;एक} | अधिकरणम्,9.1 | - |
| 5 | समवेताः | 3.1 | समवेत{पुं;1;बहु} | विशेषणम्,6.1 | एकत्रित |
| 6 | युयुत्सवः | 4.1 | युयुत्सु{पुं;1;बहु} | विशेषणम्,6.1 | युद्ध_की_इच्छावाले |
| 7 | मामकाः | 5.1 | मामक{पुं;1;बहु} | समुच्चितः,6.1 | मेरे |
| 8 | पाण्डवाः | 6.1 | पाण्डव{पुं;1;बहु} | कर्ता,9.1 | पाण्डु_के_पुत्रों_ने |
| 9 | च | 7.1 | च{अव्य} | समुच्चय_द्योतकः,6.1 | और |
| 10 | एव | 7.1.1 | एव{अव्य} | सम्बन्धः,6.1 | - |
| 11 | किम् | 8.1 | किम्{नपुं;2;एक} | कर्म,9.1 | क्या |
| 12 | अकुर्वत | 9.1 | कृ3{कर्तरि;लङ्;प्र;बहु;आत्मनेपदी;डुकृञ्;तनादिः} | अभिहित_कर्ता,6.1;सकर्मकः.1 | किया |
| 13 | सञ्जय | 10.1 | सञ्जय{पुं;8;एक} | सम्बोध्यः,9.1 | हे_संजय |

Match checks (from the extract step): surface forms exact — 8 surface
words vs 8 in the verse text; pada words exact — 13 pada words;
prose-order (`poem`) check ok (1..11); 3 words with no Hindi gloss.

### Anvaya (prose order, from the `poem` field)

App rendering (speaker line and punctuation are app-side presentation;
the word order follows the source `poem` field):

> धृतराष्ट्रः उवाच — धर्मक्षेत्रे कुरुक्षेत्रे समवेताः युयुत्सवः मामकाः
> पाण्डवाः च एव किम् अकुर्वत, हे सञ्जय ?

App-side note: "मुख्यं वाक्यम् — "किम् अकुर्वत?" इति प्रश्नः ।
समवेताः, युयुत्सवः इति पदद्वयं कर्तुः विशेषणम् ।"

### Kāraka graph (drawn from `kaaraka_sambandha`)

Hub: **अकुर्वत** — धातुः कृ · लङ् · प्रथमपुरुषः · बहुवचनम्.

| Relation | Word | Form | Depth |
|---|---|---|---|
| कर्ता | पाण्डवाः | प्रथमा · बहुवचनम् | 0 |
| समुच्चितः | मामकाः | प्रथमा · पाण्डवाः प्रति | 1 |
| विशेषणम् | समवेताः | प्रथमा · पाण्डवाः प्रति | 1 |
| विशेषणम् | युयुत्सवः | प्रथमा · पाण्डवाः प्रति | 1 |
| समुच्चयद्योतकः | च | पाण्डवाः प्रति | 1 — **grayed** (dyotaka rule; label stays readable) |
| सम्बन्धः | एव | पाण्डवाः प्रति | 1 |
| कर्म | किम् | द्वितीया · एकवचनम् | 0 |
| अधिकरणम् | कुरुक्षेत्रे | सप्तमी · एकवचनम् | 0 |
| विशेषणम् | धर्मक्षेत्रे | सप्तमी · कुरुक्षेत्रे प्रति | 1 |
| सम्बोध्यः | सञ्जय | सम्बोधनम् · एकवचनम् | 0 |

App-side note: "मामकाः पाण्डवेषु समुच्चितः, न पृथक् कर्ता ।
सम्बोध्यः सञ्जयः अपि अत्र अन्तर्भूतः ।"

### Pada table (word / form / morph)

Surface words, one row per surface word; the two speaker rows are
app-side (marked "स्रोतः-विश्लेषणे नास्ति" — not in the source analysis):

| Word | Form | Morph |
|---|---|---|
| धृतराष्ट्रः | नाम | पुंलिङ्गम् · प्रथमा · एकवचनम् · मूलपदम् धृतराष्ट्र · वक्तृपदम् — स्रोतः-विश्लेषणे नास्ति |
| उवाच | क्रिया | धातुः वच् · लिट् · प्रथमपुरुषः · एकवचनम् · वक्तृपदम् — स्रोतः-विश्लेषणे नास्ति |
| धर्मक्षेत्रे | नाम | नपुंलिङ्गम् · सप्तमी · एकवचनम् |
| कुरुक्षेत्रे | नाम | नपुंलिङ्गम् · सप्तमी · एकवचनम् |
| समवेताः | नाम | पुंलिङ्गम् · प्रथमा · बहुवचनम् · सम्+अव+इ-धातोः क्तान्तम् |
| युयुत्सवः | नाम | पुंलिङ्गम् · प्रथमा · बहुवचनम् · युध्-धातोः सन्नन्तम् |
| मामकाः | नाम | पुंलिङ्गम् · प्रथमा · बहुवचनम् · विशेषणम् |
| पाण्डवाः | नाम | पुंलिङ्गम् · प्रथमा · बहुवचनम् |
| च | अव्यय | समुच्चयार्थकम् |
| एव | अव्यय | अवधारणार्थकम् |
| किम् | नाम | नपुंलिङ्गम् · द्वितीया · एकवचनम् · सर्वनाम |
| अकुर्वत | क्रिया | धातुः कृ · लङ् · प्रथमपुरुषः · बहुवचनम् · आत्मनेपदम् |
| सञ्जय | नाम | पुंलिङ्गम् · सम्बोधनम् · एकवचनम् |

### Quiz — kriyāpada

The finite verb is **अकुर्वत** (धातुः कृ, लङ्, कर्तरि, प्रथमपुरुषः,
बहुवचनम्, आत्मनेपदम्). It is the only finite verb in the verse — no
other word's morph carries a lakāra with कर्तरि.

---

## Verse 1.2

> दृष्ट्वा तु पाण्डवानीकं व्यूढं दुर्योधनस्तदा। आचार्यमुपसङ्गम्य राजा वचनमब्रवीत्॥2॥

12 source records (`01.002`). Graph field:
`assets/graphs/01_002_1.svg` (name only).

### Analysis excerpt (verbatim from the source)

| # | Word | Anvaya no. | Morph in context | Kāraka relation | Hindi meaning |
|---|---|---|---|---|---|
| 1 | दृष्ट्वा | 1.1 | दृश्1{कृत्_प्रत्ययः:क्त्वा;दृशिँर्;भ्वादिः} | पूर्वकालः,11.1 | देख_कर |
| 2 | तु | 2.1 | तु{अव्य} | सम्बन्धः,11.1 | - |
| 3 | पाण्डव- | 3.1 | पाण्डव | षष्ठी-तत्पुरुषः,3.2 | पाण्डवों_की_सेना_को |
| 4 | अनीकम् | 3.2 | अनीक{पुं;2;एक} | कर्म,1.1 | - |
| 5 | व्यूढम् | 4.1 | व्यूढ{पुं;2;एक} | विशेषणम्,3.2 | व्यूहरचनायुक्त |
| 6 | दुर्योधनः | 5.1 | दुर्योधन{पुं;1;एक} | कर्ता,11.1 | दुर्योधन_ने |
| 7 | तदा | 6.1 | तदा{अव्य} | कालाधिकरणम्,11.1 | उस_समय |
| 8 | आचार्यम् | 7.1 | आचार्य{पुं;2;एक} | कर्म,8.1 | द्रोणाचार्य_के |
| 9 | उपसङ्गम्य | 8.1 | उप_सम्_गम्1{कृत्_प्रत्ययः:ल्यप्;उप_सम्_गमॢँ;भ्वादिः} | पूर्वकालः,11.1 | पास_जाकर |
| 10 | राजा | 9.1 | राजन्{पुं;1;एक} | विशेषणम्,5.1 | राजा_ने |
| 11 | वचनम् | 10.1 | वचन{नपुं;2;एक} | कर्म,11.1 | वचन |
| 12 | अब्रवीत् | 11.1 | ब्रू1{कर्तरि;लङ्;प्र;एक;परस्मैपदी;ब्रूञ्;अदादिः} | अभिहित_कर्ता,5.1;द्विकर्मकः.1 | कहा |

Match checks: surface forms exact — 8 surface words vs 8 in the verse
text; pada words exact — 12 pada words; prose-order check ok (1..11);
2 words with no Hindi gloss.

### Anvaya

> सञ्जयः उवाच — दृष्ट्वा तु पाण्डवानीकं व्यूढं दुर्योधनः तदा,
> आचार्यम् उपसङ्गम्य, राजा वचनम् अब्रवीत् ।

App-side note: "अन्वयक्रमः स्रोतसः अन्वयाङ्कानुसारेण — तु अपि अत्र
स्थापितम् । दृष्ट्वा, उपसङ्गम्य इति पूर्वकालक्रिये; अब्रवीत् इति मुख्या
क्रिया ।"

### Kāraka graph

Hub: **अब्रवीत्** — धातुः ब्रू · लङ् · प्रथमपुरुषः · एकवचनम्.

| Relation | Word | Form | Depth |
|---|---|---|---|
| कर्ता | दुर्योधनः | प्रथमा · एकवचनम् | 0 |
| विशेषणम् | राजा | प्रथमा · दुर्योधनः प्रति | 1 |
| कर्म | वचनम् | द्वितीया · एकवचनम् | 0 |
| पूर्वकालक्रिया | दृष्ट्वा | क्त्वान्तम् · अब्रवीत् प्रति | 0 |
| कर्म | पाण्डवानीकम् | द्वितीया · दृष्ट्वा प्रति | 1 |
| विशेषणम् | व्यूढम् | पाण्डवानीकम् प्रति | 2 |
| पूर्वकालक्रिया | उपसङ्गम्य | ल्यबन्तम् · अब्रवीत् प्रति | 0 |
| कर्म | आचार्यम् | द्वितीया · उपसङ्गम्य प्रति | 1 |
| कालाधिकरणम् | तदा | अव्ययम् · अब्रवीत् प्रति | 0 |
| सम्बन्धः | तु | अव्ययम् · अब्रवीत् प्रति | 0 |

App-side note: "तु, तदा च क्रियया सम्बद्धे । दृष्ट्वा, उपसङ्गम्य इति
पूर्वकालक्रिये स्वकर्मणी अधः धारयतः ।"

Note the nesting: the two पूर्वकालक्रिये each hold their own कर्म
(दृष्ट्वा → पाण्डवानीकम् → व्यूढम्; उपसङ्गम्य → आचार्यम्). The graph
draws those as sub-trees under the पूर्वकालक्रिया nodes, not as direct
children of the hub.

### Pada table

| Word | Form | Morph |
|---|---|---|
| सञ्जयः | नाम | पुंलिङ्गम् · प्रथमा · एकवचनम् · वक्तृपदम् — स्रोतः-विश्लेषणे नास्ति |
| उवाच | क्रिया | धातुः वच् · लिट् · प्रथमपुरुषः · एकवचनम् · वक्तृपदम् — स्रोतः-विश्लेषणे नास्ति |
| दृष्ट्वा | अव्यय | दृश्-धातोः क्त्वान्तम् · पूर्वकालक्रिया |
| तु | अव्यय | भेदार्थकम् |
| पाण्डवानीकम् | नाम | पुंलिङ्गम् · द्वितीया · एकवचनम् · मूलपदम् अनीक |
| व्यूढम् | नाम | पुंलिङ्गम् · द्वितीया · एकवचनम् · विशेषणम् · वि+ऊह्-क्तान्तम् |
| दुर्योधनः | नाम | पुंलिङ्गम् · प्रथमा · एकवचनम् |
| तदा | अव्यय | कालवाचकम् |
| आचार्यम् | नाम | पुंलिङ्गम् · द्वितीया · एकवचनम् |
| उपसङ्गम्य | अव्यय | उप+सम्+गम्-धातोः ल्यबन्तम् · पूर्वकालक्रिया |
| राजा | नाम | पुंलिङ्गम् · प्रथमा · एकवचनम् · मूलपदम् राजन् |
| वचनम् | नाम | पुंलिङ्गम् · द्वितीया · एकवचनम् |
| अब्रवीत् | क्रिया | धातुः ब्रू · लङ् · प्रथमपुरुषः · एकवचनम् |

### Quiz — kriyāpada

The finite verb is **अब्रवीत्** (धातुः ब्रू, लङ्, कर्तरि,
प्रथमपुरुषः, एकवचनम्). The two tempting distractors are non-finite:
**दृष्ट्वा** (क्त्वान्तम्) and **उपसङ्गम्य** (ल्यबन्तम्) — both
kṛdanta, both पूर्वकालक्रिये in the graph, neither a kriyāpada. This
verse is the teaching case for the rule: decide by lakāra in the morph,
never by the graph hub.

---

## What the agent should produce for a new verse

For any verse `C.V`, the same five artefacts, in this order:

1. Verse text (from `slokas.json`), with the source record count and
   the graph path or `-`.
2. Analysis table: `word`, `anvaya_no`, `morph_in_context`,
   `kaaraka_sambandha`, `hindi_meaning` — verbatim, `-` preserved.
3. Anvaya: surface words in `poem` order (speaker line and punctuation
   are app-side presentation, labelled as such).
4. Kāraka graph: verb hub + relation nodes with depth; dyotaka edges
   grayed, never hidden; app-side note in Sanskrit where the BG-1 build
   carries one.
5. Pada table: `[word, form, morph]` per surface word, plus app-side
   speaker rows labelled "स्रोतः-विश्लेषणे नास्ति" where the verse has a
   speaker line.

Then the quiz answer where a quiz is requested: the finite verb by
lakāra (rule 6), with the kṛdanta distractors named.
