# -*- coding: utf-8 -*-
# NOTE (skill adaptation): unchanged from the BG-1 build, except this
# header. parse_md() below is chapter-2-specific (its verse-header regex
# matches "## Verse 02.<n>"); every other chapter defines its own parse
# function with the same record shape — see scripts/emit_ch5.py, which
# defines parse_md5(). The shared core is Entry, gen_verse, node_sub,
# node_cls, and the morph helpers.
"""Generator: Samsaadhanii ch2 tables -> app ANVAYA2/PADA2/KARAKA2 data.
Conventions reverse-engineered from the existing verses 1-36 build and
validated against it (pada words/types, anvaya, hubs, graph nodes all match)."""
import re, json

def parse_md(path):
    text = open(path, encoding='utf-8').read()
    verses, cur = {}, None
    for line in text.split('\n'):
        m = re.match(r'## Verse 02\.(\d+)', line)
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

def anv_key(a):
    p = [int(x) for x in a.split('.')]
    while len(p) < 3: p.append(0)
    return tuple(p)

def parse_relations(rel):
    out = []
    for part in rel.split(';'):
        part = part.strip()
        if not part: continue
        if ',' in part:
            name, tgt = part.rsplit(',', 1)
            out.append((name.strip(), tgt.strip()))
        else:
            out.append((part, ''))
    return out

GENDER = {'पुं': 'पुंलिङ्गम्', 'पु': 'पुंलिङ्गम्', 'स्त्री': 'स्त्रीलिङ्गम्',
          'नपुं': 'नपुंलिङ्गम्', 'नपु': 'नपुंलिङ्गम्', 'ना': 'नपुंलिङ्गम्'}
VIBH = {'1': 'प्रथमा', '2': 'द्वितीया', '3': 'तृतीया', '4': 'चतुर्थी',
        '5': 'पञ्चमी', '6': 'षष्ठी', '7': 'सप्तमी', '8': 'सम्बोधनम्'}
VAC = {'एक': 'एकवचनम्', 'द्वि': 'द्विवचनम्', 'बहु': 'बहुवचनम्'}
PUR = {'प्र': 'प्रथमपुरुषः', 'म': 'मध्यमपुरुषः', 'उ': 'उत्तमपुरुषः'}
PADA = {'परस्मैपदी': 'परस्मैपदम्', 'आत्मनेपदी': 'आत्मनेपदम्', 'उभयपदी': 'उभयपदम्'}
LAKARA = {'लट्', 'लिट्', 'लुट्', 'लृट्', 'लेट्', 'लोट्', 'लङ्', 'लिङ्',
          'विधिलिङ्', 'आशीर्लिङ्', 'लुङ्', 'लृङ्'}
KRIT_NAME = {'क्त': 'क्तान्तम्', 'क्त्वा': 'क्त्वान्तम्', 'ल्यप्': 'ल्यबन्तम्',
             'शतृ': 'शतृ-प्रत्ययान्तम्', 'शानच्': 'शानच्-प्रत्ययान्तम्',
             'तुमुन्': 'तुमुन्-प्रत्ययान्तम्', 'तव्यत्': 'तव्यत्-प्रत्ययान्तम्',
             'यत्': 'यत्-प्रत्ययान्तम्', 'ण्यत्': 'ण्यत्-प्रत्ययान्तम्',
             'तृच्': 'तृच्-प्रत्ययान्तम्', 'ल्युट्': 'ल्युट्-प्रत्ययान्तम्',
             'घञ्': 'घञन्तम्', 'क्तिन्': 'क्तिनन्तम्', 'अनीयर्': 'अनीयरन्तम्'}

def morph_tokens(morph):
    return [t for t in re.split(r'[;}{,()\s]+', morph) if t]

def head_lemma(morph):
    return re.split(r'\{', morph)[0].strip().strip('()')

def root_disp(morph):
    h = head_lemma(morph)
    segs = re.split(r'[_+]', h)
    segs = [re.sub(r'\d+$', '', g) for g in segs]
    return '+'.join(segs)

def analyze(rec):
    morph = rec['morph']
    toks = morph_tokens(morph)
    a = {'implied': rec['word'].startswith('('), 'toks': toks}
    a['gender'] = next((GENDER[t] for t in toks if t in GENDER), None)
    a['vibh'] = next((VIBH[t] for t in toks if t in VIBH and len(t) == 1), None)
    a['vac'] = next((VAC[t] for t in toks if t in VAC), None)
    a['lakara'] = next((t for t in toks if t in LAKARA), None)
    a['prayoga'] = next((t for t in toks if t in ('कर्तरि', 'कर्मणि', 'भावे')), None)
    a['pur'] = next((PUR[t] for t in toks if t in PUR), None)
    a['pada'] = next((PADA[t] for t in toks if t in PADA), None)
    km = re.search(r'कृत्_प्रत्ययः:?([^\s;}{]+)', morph)
    a['krit'] = km.group(1) if km else None
    if not a['krit']:
        for t in toks:
            if t in ('क्त्वा', 'ल्यप्', 'तुमुन्'):
                a['krit'] = t; break
    a['is_avyaya_morph'] = ('अव्य' in toks) or ('अव्य्' in toks) or morph.strip().endswith('{अव्य}')
    a['sarvanama'] = None
    if 'सर्वनाम' in toks:
        a['sarvanama'] = re.sub(r'\d+$', '', head_lemma(morph))
    a['root'] = root_disp(morph)
    a['finite'] = bool(a['prayoga'] and a['lakara'])
    return a

SAMASA = ('तत्पुरुषः', 'द्वन्द', 'बहुव्रीहिः', 'कर्मधारयः', 'द्विगुः', 'अव्ययीभावः')
def is_samasa_rel(name):
    return any(s in name for s in SAMASA)

class Entry:
    def __init__(self, records):
        self.recs = sorted(records, key=lambda r: anv_key(r['anv']))
        self.by_anv = {}
        for r in self.recs: self.by_anv.setdefault(r['anv'], r)
        for r in self.recs:
            r['rels'] = parse_relations(r['rel'])
            r['a'] = analyze(r)
        for r in self.recs:
            ps = []
            for name, tgt in r['rels']:
                if name.startswith('अभिहित') or name.startswith('सकर्मक') or name.startswith('अकर्मक'):
                    continue
                if tgt in self.by_anv and tgt != r['anv'] and not ps:
                    ps.append((name, tgt))
            r['parents'] = ps
        self.hubs = [r for r in self.recs
                     if any(n.startswith('अभिहित') for n, _ in r['rels'])]
        self.compound_of = {}
        for r in self.recs:
            chain = self._chain(r)
            if chain:
                acc = ''
                for w in chain: acc = sandhi_join(acc, w.rstrip('-'))
                self.compound_of[r['anv']] = acc
    def _chain(self, rec):
        def samasa_parent(r):
            for name, tgt in r['parents']:
                if is_samasa_rel(name): return self.by_anv[tgt]
            return None
        def is_member(r):
            return samasa_parent(r) is not None
        if not is_member(rec):
            if not any(samasa_parent(o) is rec for o in self.recs): return None
        head = rec
        while is_member(head): head = samasa_parent(head)
        chain_recs = []
        for o in self.recs:
            if not is_member(o) and o is not head: continue
            hh = o
            while is_member(hh): hh = samasa_parent(hh)
            if hh is head: chain_recs.append(o)
        chain_recs.sort(key=lambda r: anv_key(r['anv']))
        return [r['word'] for r in chain_recs]
    def children(self, rec):
        out = []
        for o in self.recs:
            if any(tgt == rec['anv'] for _, tgt in o['parents']):
                out.append(o)
        return out
    def role_for(self, rec, parent_anv):
        for name, tgt in rec['parents']:
            if tgt == parent_anv: return name.replace('_', '')
        return rec['rels'][0][0].replace('_', '') if rec['rels'] else ''

VSIGN = {'अ': '', 'आ': 'ा', 'इ': 'ि', 'ई': 'ी', 'उ': 'ु', 'ऊ': 'ू',
         'ऋ': 'ृ', 'ए': 'े', 'ऐ': 'ै', 'ओ': 'ो', 'औ': 'ौ'}
VOWELS = set(VSIGN)
def _final_vowel(a):
    if not a: return None
    last = a[-1]
    if last == '्': return None
    if last in 'ािीुूृेैोौ': return {'ा': 'आ', 'ि': 'इ', 'ी': 'ई', 'ु': 'उ',
                                    'ू': 'ऊ', 'ृ': 'ऋ', 'े': 'ए', 'ै': 'ऐ',
                                    'ो': 'ओ', 'ौ': 'औ'}[last]
    if last in VOWELS: return last
    return 'अ'
def sandhi_join(a, b):
    if not a: return b
    if not b or b[0] not in VOWELS: return a + b
    fa = _final_vowel(a)
    bv = b[0]
    if fa in ('अ', 'आ'):
        base = a[:-1] if a.endswith('ा') else a
        if bv in ('अ', 'आ'): return base + 'ा' + b[1:]
        if bv in ('इ', 'ई'): return base + 'े' + b[1:]
        if bv in ('उ', 'ऊ'): return base + 'ो' + b[1:]
        if bv == 'ऋ': return base + 'र्' + b[1:]
        if bv in ('ए', 'ऐ'): return base + 'ै' + b[1:]
        if bv in ('ओ', 'औ'): return base + 'ौ' + b[1:]
    if fa in ('इ', 'ई') and bv != fa:
        return a[:-1] + '्य' + VSIGN[bv] + b[1:] if a[-1] in 'िी' else a + b
    if fa in ('उ', 'ऊ') and bv != fa:
        return a[:-1] + '्व' + VSIGN[bv] + b[1:] if a[-1] in 'ुू' else a + b
    if fa == bv and fa in ('इ', 'ई', 'उ', 'ऊ'):
        sign = {'इ': 'ी', 'ई': 'ी', 'उ': 'ू', 'ऊ': 'ू'}[fa]
        return (a[:-1] if a[-1] in 'िीुू' else a) + sign + b[1:]
    return a + b

AVYAYA_FORM = {'न': 'प्रतिषेधार्थकम्', 'मा': 'प्रतिषेधार्थकम्', 'च': 'समुच्चयार्थकम्',
               'एव': 'अवधारणार्थकम्', 'तु': 'भेदार्थकम्', 'हि': 'अव्ययम् · निश्चयार्थकम्',
               'ततः': 'अव्ययम् · कालवाचकम्', 'तत्र': 'अव्ययम् · देशवाचकम्',
               'इह': 'अव्ययम् · देशवाचकम्'}
IMPLIED_SUFFIX = 'अध्याहृतम् — विश्लेषणेन दत्तम्, श्लोके नास्ति'

def word_type(rec, entry):
    a = rec['a']
    if a['finite']: return 'क्रिया'
    if a['krit'] in ('क्त्वा', 'ल्यप्'): return 'अव्यय'
    if a['krit'] == 'तुमुन्': return 'नाम'
    if a['is_avyaya_morph'] and not a['vibh']: return 'अव्यय'
    return 'नाम'

def samasa_form(rec, entry):
    for name, tgt in rec['parents']:
        if is_samasa_rel(name):
            parent = entry.by_anv[tgt]
            comp = entry.compound_of.get(rec['anv'], '')
            return '%s · %s-पदेन सह (%s)' % (name, parent['word'].rstrip('-'), comp)
    return None

def pada_form(rec, entry):
    a = rec['a']
    sf = samasa_form(rec, entry)
    if sf: return sf
    if a['finite']:
        parts = ['धातुः ' + a['root']]
        if a['prayoga'] != 'कर्तरि': parts.append(a['prayoga'])
        parts += [a['lakara'], a['pur'], a['vac'], a['pada']]
        form = ' · '.join(p for p in parts if p)
    elif a['krit'] in ('क्त्वा', 'ल्यप्'):
        form = '%s-धातोः %s · पूर्वकालक्रिया' % (a['root'], KRIT_NAME[a['krit']])
    elif a['krit'] == 'तुमुन्':
        form = '%s-धातोः तुमुन्-प्रत्ययान्तम्' % a['root']
    elif a['vibh']:
        seg = []
        if a['gender']: seg.append(a['gender'])
        seg += [a['vibh'], a['vac']]
        if a['sarvanama']: seg.append('सर्वनाम ' + a['sarvanama'])
        if a['krit']: seg.append('%s-धातोः %s' % (a['root'], KRIT_NAME.get(a['krit'], a['krit'] + '-प्रत्ययान्तम्')))
        form = ' · '.join(s for s in seg if s)
    elif word_type(rec, entry) == 'अव्यय':
        form = AVYAYA_FORM.get(rec['word'].strip('()'), 'अव्ययम्')
    else:
        form = ' · '.join(s for s in [a['gender'], a['vibh'], a['vac']] if s) or 'अव्ययम्'
    if a['implied']:
        form += ' · ' + IMPLIED_SUFFIX
    return form

def node_sub(rec, entry, parent):
    a = rec['a']
    sf = samasa_form(rec, entry)
    if sf: return sf
    if a['krit'] in ('क्त्वा', 'ल्यप्'):
        sub = '%s-धातोः %s' % (a['root'], KRIT_NAME[a['krit']])
    elif a['vibh']:
        seg = [a['vibh'], a['vac']]
        if a['krit']: seg.append(KRIT_NAME.get(a['krit'], a['krit']))
        sub = ' · '.join(s for s in seg if s)
    elif a['finite']:
        sub = a['vac'] or ''
    else:
        sub = 'अव्ययम्'
    if parent is not None:
        sub += ' · %s प्रति' % parent['word']
    if a['implied']:
        sub += ' · अध्याहृतम्'
    return sub

CLS_MAP_SPECIAL = {'कर्ता': 'karta', 'करणम्': 'karana', 'सम्प्रदानम्': 'sampradana',
                   'अधिकरणम्': 'adhikarana'}
def node_cls(role):
    if role in CLS_MAP_SPECIAL: return CLS_MAP_SPECIAL[role]
    if 'कर्म' in role: return 'karma'
    if role.endswith('सम्बन्धः') or role.endswith('द्योतकः') or role == 'सम्बन्धः': return 'sambandha'
    return 'other'

def hub_sub(rec):
    a = rec['a']
    if a['finite']:
        seg = ['धातुः ' + a['root']]
        if a['prayoga'] != 'कर्तरि': seg.append(a['prayoga'])
        seg += [a['lakara'], a['pur'], a['vac']]
        body = ' · '.join(s for s in seg if s)
        return ('क्रिया अध्याहृता · ' + body) if a['implied'] else body
    head = head_lemma(rec['morph'])
    if a['krit'] and ('_' in head or re.search(r'\d$', head)):
        return '%s-धातोः %s · क्रियास्थानीयम्' % (a['root'], KRIT_NAME.get(a['krit'], a['krit']))
    seg = [a['gender'], a['vibh'], a['vac']]
    return ' · '.join(s for s in seg if s) + ' · क्रियास्थानीयम्'

DEV_DIG = {'0': '०', '1': '१', '2': '२', '3': '३', '4': '४', '5': '५', '6': '६', '7': '७', '8': '८', '9': '९'}
def devnum(n): return ''.join(DEV_DIG[c] for c in str(n))

def gen_verse(records):
    e = Entry(records)
    pada = [[r['word'], word_type(r, e), pada_form(r, e)] for r in e.recs]
    toks = []
    for r in e.recs:
        if toks and toks[-1].endswith('-'):
            toks[-1] = sandhi_join(toks[-1][:-1], r['word'])
        else:
            toks.append(r['word'])
    anv_t = ' '.join(toks)
    hubs_out = []
    for h in e.hubs:
        nodes = []
        def dfs(rec, depth, path):
            for ch in e.children(rec):
                if ch['anv'] in path: continue
                role = e.role_for(ch, rec['anv'])
                parent = None if rec is h else rec
                nodes.append([role, ch['word'], node_sub(ch, e, parent), node_cls(role), depth])
                dfs(ch, depth + 1, path | {ch['anv']})
        dfs(h, 0, {h['anv']})
        hubs_out.append({'kriya': h['word'], 'sub': hub_sub(h), 'nodes': nodes})
    def karta_of(h):
        for ch in e.children(h):
            if e.role_for(ch, h['anv']) == 'कर्ता': return ch['word']
        for name, tgt in h['rels']:
            if name.startswith('अभिहित') and tgt in e.by_anv: return e.by_anv[tgt]['word']
        return None
    kriyas = [h['word'] for h in e.hubs]
    has_implied = any(r['a']['implied'] for r in e.recs)
    if len(e.hubs) == 1:
        kn = karta_of(e.hubs[0])
        base = 'मुख्या क्रिया “%s” ।' % kriyas[0]
        if kn: base += ' कर्ता %s ।' % kn
        knote = base
        anote = base + ' अन्वयक्रमः स्रोतसः अन्वयाङ्कानुसारेण ।'
    else:
        lst = ', '.join('“%s”' % k for k in kriyas)
        knote = 'अस्मिन् श्लोके %s क्रियाकेन्द्राणि — %s ।' % (devnum(len(kriyas)), lst)
        anote = '%s क्रियाकेन्द्राणि — %s । अन्वयक्रमः स्रोतसः अन्वयाङ्कानुसारेण ।' % (devnum(len(kriyas)), lst)
    if has_implied:
        anote += ' कोष्ठकस्थानि पदानि विश्लेषणेन अध्याहृतानि ।'
    return {'pada': pada, 'anv_t': anv_t, 'anv_n': anote,
            'karaka': {'note': knote, 'hubs': hubs_out}}
