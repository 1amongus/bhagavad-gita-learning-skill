# -*- coding: utf-8 -*-
# NOTE (skill adaptation): template for the emit step, taken from the BG-1
# chapter-5 build. Only the paths were generalized (GITA_DATA_DIR /
# GITA_CH5_MD env vars); the generation logic is unchanged. For another
# chapter, copy this file, rename the chapter number in the docstring,
# the parse function, and the output variable names (ANVAYA5 -> ANVAYA<n>).
"""Emit JS data for ch5 verses 1-29: ANVAYA5 / KARAKA5 / PADA5 additions.
Source: gita-ch5-verses-1-29.md (Samsaadhanii e-reader analysis), parsed and
generated with the same conventions validated against chapters 1-4/12.
Merged entries in the source: 5.8-5.9 (one analysis entry, graph
05_008_1.svg) and 5.27-5.28 (one analysis entry, graph 05_027_1.svg) —
ANVAYA and KARAKA are shared across each pair, exactly as in the source;
PADA rows stay per-verse, one row per source record.
For 5.27-28 the source's relations point to three implied-verb positions
(9.1.1, 19.1.1, 23.1.1) that have no pada-table record in the file; the
graph hubs are drawn at those positions from the source's own relations,
labelled with the e-reader's implied forms, and disclosed in the note —
the same treatment as 2.44's विधीयते hub in chapter 2."""
import json, sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen2 import Entry, gen_verse
DATA_DIR = os.environ.get('GITA_DATA_DIR', './data')

def parse_md5(path):
    text = open(path, encoding='utf-8').read()
    verses, cur = {}, None
    for line in text.split('\n'):
        m = re.match(r'## Verse 05\.(\d+)', line)
        if m:
            cur = int(m.group(1)); verses[cur] = {'records': [], 'text': '', 'graph': ''}
            continue
        if cur is None: continue
        if line.startswith('> ') and not verses[cur]['text']:
            verses[cur]['text'] = line[2:].strip()
        if line.startswith('|') and re.match(r'\| \d+ \|', line):
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            verses[cur]['records'].append({'word': cells[1], 'anv': cells[2],
                'morph': cells[3], 'rel': cells[4], 'hindi': cells[5]})
        g = re.search(r'kāraka graph: `([^`]*)`', line)
        if g: verses[cur]['graph'] = g.group(1)
    return verses

V = parse_md5(os.environ.get('GITA_CH5_MD', os.path.join(DATA_DIR, 'gita-ch5-verses-1-29.md')))
assert sorted(V) == list(range(1, 30)), sorted(V)
counts = {n: len(V[n]['records']) for n in V}
print('per-verse record counts:', counts)
print('total records:', sum(counts.values()))
print('graphs:', {n: V[n]['graph'] for n in V})

def js_str(s): return json.dumps(s, ensure_ascii=False)
def pada_js(rows):
    return '[' + ','.join('[%s,%s,%s]' % (js_str(w), js_str(t), js_str(f)) for w, t, f in rows) + ']'
def karaka_js(k):
    hubs = []
    for h in k['hubs']:
        nodes = ','.join('[%s,%s,%s,%s,%d]' % (js_str(r), js_str(w), js_str(s), js_str(c), d)
                         for r, w, s, c, d in h['nodes'])
        hubs.append('{ kriya: %s, sub: %s, nodes: [%s] }' % (js_str(h['kriya']), js_str(h['sub']), nodes))
    return '{ note: %s, hubs: [%s] }' % (js_str(k['note']), ', '.join(hubs))

SPEAKER_ROW = {
    'अर्जुनः': [["अर्जुनः", "नाम", "पुंलिङ्गम् · प्रथमा · एकवचनम् · वक्तृपदम् — स्रोतः-विश्लेषणे नास्ति"],
              ["उवाच", "क्रिया", "धातुः वच् · लिट् · प्रथमपुरुषः · एकवचनम् · वक्तृपदम् — स्रोतः-विश्लेषणे नास्ति"]],
    'श्रीभगवान्': [["श्रीभगवान्", "नाम", "पुंलिङ्गम् · प्रथमा · एकवचनम् · वक्तृपदम् — स्रोतः-विश्लेषणे नास्ति"],
              ["उवाच", "क्रिया", "धातुः वच् · लिट् · प्रथमपुरुषः · एकवचनम् · वक्तृपदम् — स्रोतः-विश्लेषणे नास्ति"]],
}
SPEAKERS = {1: 'अर्जुनः', 2: 'श्रीभगवान्'}

gen = {n: gen_verse(V[n]['records']) for n in V}

# ---------- merged 8-9 ----------
recs89 = V[8]['records'] + V[9]['records']
g89 = gen_verse(recs89)
print('merged 8-9 hubs:', [h['kriya'] for h in g89['karaka']['hubs']],
      'placements:', sum(len(h['nodes']) for h in g89['karaka']['hubs']))
g89['karaka']['note'] = ('अष्टम-नवमश्लोकौ एकमेव वाक्यम् — स्रोतसि एकमेव विश्लेषणप्रविष्टिः, '
    'अतः कारकचक्रम् अपि एकमेव । मुख्या क्रिया “मन्येत” (नवमश्लोकस्य पदतालिकायाम्); '
    'तस्य कर्ता “वित्” । “पश्यन्”, “शृण्वन्”, “स्पृशन्” इति पदानां सम्बन्धः स्रोतसि '
    '२१.१-अङ्कं निर्दिशति — तस्य अभिलेखः स्रोतः-पदतालिकायां नास्ति, अतः तानि अत्र चक्रे न दृश्यन्ते ।')
anv89_n = ('मुख्या क्रिया “मन्येत” । कर्ता वित् । श्लोकौ ८–९ मिलित्वा एकं वाक्यम् '
    '(स्रोतसि एकमेव विश्लेषणप्रविष्टिः) — अतः अन्वयः कारकचक्रं च उभयोः अपि समानम् । '
    'अन्वयक्रमः स्रोतसः अन्वयाङ्कानुसारेण ।')

# ---------- merged 27-28 ----------
recs2728 = V[27]['records'] + V[28]['records']
g2728_anv = gen_verse(recs2728)
SYN = [
    {'word': '(कृत्वा)', 'anv': '9.1.1', 'morph': 'कृ2{अव्य;क्त्वा;स्वादिः}',
     'rel': 'पूर्वकालः,19.1.1', 'hindi': 'कर_के'},
    {'word': '(अस्ति)', 'anv': '19.1.1', 'morph': 'अस्{कर्तरि;लट्;प्र;एक;परस्मैपदी;अदादिः}',
     'rel': 'अभिहित_कर्ता,19.1', 'hindi': '-'},
    {'word': '(अस्ति)', 'anv': '23.1.1', 'morph': 'अस्{कर्तरि;लट्;प्र;एक;परस्मैपदी;अदादिः}',
     'rel': 'अभिहित_कर्ता,23.1', 'hindi': '-'},
]
g2728_k = gen_verse(recs2728 + SYN)
print('merged 27-28 hubs:', [h['kriya'] for h in g2728_k['karaka']['hubs']],
      'placements:', sum(len(h['nodes']) for h in g2728_k['karaka']['hubs']))
g2728_k['karaka']['note'] = ('सप्तविंश-अष्टाविंशश्लोकौ एकमेव वाक्यम् — स्रोतसि एकमेव '
    'विश्लेषणप्रविष्टिः, अतः कारकचक्रम् अपि एकमेव । वाक्यस्य क्रियापदानि अध्याहृतानि — '
    'तेषाम् अभिलेखः स्रोतः-पदतालिकायां नास्ति; सम्बन्धैः निर्दिष्टानि तत्केन्द्राणि '
    'स्रोतसः कारकसम्बन्धेभ्यः एव रचितानि ।')
anv2728_n = ('श्लोकौ २७–२८ मिलित्वा एकं वाक्यम् (स्रोतसि एकमेव विश्लेषणप्रविष्टिः) — '
    'अतः अन्वयः कारकचक्रं च उभयोः अपि समानम् । अन्वयक्रमः स्रोतसः अन्वयाङ्कानुसारेण ।')

D = os.path.dirname(os.path.abspath(__file__)) + '/'
with open(D + 'anvaya5.txt', 'w', encoding='utf-8') as f:
    for n in sorted(V):
        if n in (8, 9):
            t, nn = g89['anv_t'] + ' ।', anv89_n
        elif n in (27, 28):
            t, nn = g2728_anv['anv_t'] + ' ।', anv2728_n
        else:
            t, nn = gen[n]['anv_t'] + ' ।', gen[n]['anv_n']
        if n in SPEAKERS:
            t = SPEAKERS[n] + ' उवाच — ' + t
        f.write('        %d: { t: %s, n: %s },\n' % (n, js_str(t), js_str(nn)))
with open(D + 'karaka5.txt', 'w', encoding='utf-8') as f:
    f.write('      var KARAKA5_89 = %s;\n\n' % karaka_js(g89['karaka']))
    f.write('      var KARAKA5_2728 = %s;\n\n' % karaka_js(g2728_k['karaka']))
    f.write('      var KARAKA5 = {\n')
    for n in sorted(V):
        if n in (8, 9):
            f.write('        %d: KARAKA5_89,\n' % n)
        elif n in (27, 28):
            f.write('        %d: KARAKA5_2728,\n' % n)
        else:
            f.write('        %d: %s,\n' % (n, karaka_js(gen[n]['karaka'])))
    f.write('      };\n')
with open(D + 'pada5.txt', 'w', encoding='utf-8') as f:
    f.write('      var PADA5 = {\n')
    for n in sorted(V):
        rows = gen[n]['pada']
        if n in SPEAKERS:
            rows = SPEAKER_ROW[SPEAKERS[n]] + rows
        f.write('        %d: %s,\n' % (n, pada_js(rows)))
    f.write('      };\n')
print('emitted anvaya5/karaka5/pada5')
for n in sorted(V):
    hubs = gen[n]['karaka']['hubs']
    print('v%d: hubs=%s nodes=%d' % (n, [h['kriya'] for h in hubs],
          sum(len(h['nodes']) for h in hubs)))
