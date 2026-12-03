# -*- coding: utf-8 -*-
# NOTE (skill adaptation): template for the splice step, from the BG-1
# chapter-5 build. Only the paths were generalized (BG1_INDEX env var);
# the splicing logic is unchanged. It asserts its anchor occurs exactly
# once, so a failed splice fails loudly instead of silently duplicating.
"""Splice chapter 5 into index.html: data blocks, CHAPTERS registry,
live tile, reader tab, coming-soon note, footer coverage line."""
import os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
P = os.environ.get('BG1_INDEX', './index.html')  # path to the app file to splice into
html = open(P, encoding='utf-8').read()

verses = open(D + 'verses5.txt', encoding='utf-8').read()
anvaya = open(D + 'anvaya5.txt', encoding='utf-8').read()
karaka = open(D + 'karaka5.txt', encoding='utf-8').read()
pada = open(D + 'pada5.txt', encoding='utf-8').read()

block = (verses +
         '      var ANVAYA5 = {\n' + anvaya + '      };\n\n' +
         karaka + '\n' + pada + '\n')

anchor = '      var CHAPTERS = {'
assert html.count(anchor) == 1
html = html.replace(anchor, block + anchor, 1)

# ---------- CHAPTERS registry entry ----------
entry5 = '''        5: { name: "Chapter 5", verses: VERSES5, anvaya: ANVAYA5, karaka: KARAKA5, pada: PADA5,
          chipCh: "<strong>Chapter 5</strong> · Karma Saṃnyāsa Yoga",
          chipRange: "Verses <strong>1–29</strong> · the whole chapter",
          pathSub: "Chapter 5 — Karma Saṃnyāsa Yoga — opens with Arjuna's dilemma: renunciation or action, which is better? Kṛṣṇa answers that both lead to the highest good, yet action is the surer road — true renunciation is the dropping of hatred and desire, not of deeds. The chapter unfolds the portrait of the unattached actor, a lotus leaf untouched by sin, and closes with equal vision, the conquest of desire and anger, and the sage who is ever free.",
          readerHead: "Chapter 5 · Verses 1–29",
          completeTitle: "Chapter 5, verses 1–29 — complete",
          completeText: "You have walked the whole trail: Arjuna's question and Kṛṣṇa's verdict — both paths reach the highest good, but yoga in action excels, for the true renouncer is the one who neither hates nor craves. Then the teaching deepens: the Lord creates neither agency nor its fruits, for nature itself acts; knowledge stands covered by ignorance, and knowledge like the sun destroys the covering. Equal vision follows — the wise see the same in the learned brāhmaṇa and the outcaste, the cow, the elephant, the dog — and the inward turn: joy found in the Self, the surge of desire and anger withstood in this very life, until the chapter closes with the meditating sage, senses and breath held even, ever liberated, and the final peace of knowing the Lord as the friend of all beings." },
'''
anchor12 = '        12: { name: "Chapter 12"'
assert html.count(anchor12) == 1
html = html.replace(anchor12, entry5 + anchor12, 1)

# ---------- home tile: chapter 5 live ----------
old_tile = '''            <button class="ch-tile soon" data-ch-soon="5" data-ch-name="Karma Saṃnyāsa Yoga">
              <span class="num">Chapter 5</span>
              <span class="name">Karma Saṃnyāsa Yoga</span>
              <span class="meta"><span>29 verses</span><span class="soon-tag">Coming soon</span></span>
            </button>'''
new_tile = '''            <button class="ch-tile live" data-ch="5">
              <span class="num">Chapter 5</span>
              <span class="name">Karma Saṃnyāsa Yoga</span>
              <span class="meta"><span>29 verses</span><span class="open">Open →</span></span>
            </button>'''
assert html.count(old_tile) == 1
html = html.replace(old_tile, new_tile, 1)

# ---------- reader chapter tab ----------
old_tab = '''              <button class="ch-tab" data-ch="4">Chapter 4</button>
              <button class="ch-tab" data-ch="12">Chapter 12</button>'''
new_tab = '''              <button class="ch-tab" data-ch="4">Chapter 4</button>
              <button class="ch-tab" data-ch="5">Chapter 5</button>
              <button class="ch-tab" data-ch="12">Chapter 12</button>'''
assert html.count(old_tab) == 1
html = html.replace(old_tab, new_tab, 1)

# ---------- coming-soon note ----------
old_note = 'Chapters 1, 2, 3, 4 and 12 are open now.'
assert html.count(old_note) == 1
html = html.replace(old_note, 'Chapters 1, 2, 3, 4, 5 and 12 are open now.', 1)

# ---------- footer coverage line ----------
old_foot = 'Chapter 4, verses 1–42, and Chapter 12, verses 1–20'
assert html.count(old_foot) == 1
html = html.replace(old_foot, 'Chapter 4, verses 1–42, Chapter 5, verses 1–29, and Chapter 12, verses 1–20', 1)

open(P, 'w', encoding='utf-8').write(html)
print('spliced OK; new size:', len(html))
