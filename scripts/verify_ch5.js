// NOTE (skill adaptation): template for the verify step, from the BG-1
// chapter-5 build. Only the paths were generalized (BG1_INDEX env var);
// the checks are unchanged: syntax-check every inline script, then
// structural checks on the spliced chapter data.
const fs = require('fs');
const APP = process.env.BG1_INDEX || './index.html';
const html = fs.readFileSync(APP, 'utf8');
// 1. syntax-check every inline script
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
console.log('inline scripts:', scripts.length);
scripts.forEach((s, i) => { new Function(s); console.log('script', i, 'syntax OK (' + s.length + ' chars)'); });
// 2. extract ch5 data
function grab(name, after) {
  const i = html.indexOf('var ' + name + ' =');
  const j = html.indexOf(after, i);
  if (i < 0) throw new Error('missing ' + name);
  return html.slice(i, j);
}
let src = '';
src += grab('VERSES5', 'var ANVAYA5');
src += grab('ANVAYA5', 'var KARAKA5_89');
src += grab('KARAKA5_89', 'var KARAKA5_2728');
src += grab('KARAKA5_2728', 'var KARAKA5 =');
src += grab('KARAKA5', 'var PADA5');
src += grab('PADA5', 'var CHAPTERS');
src += '\nmodule.exports = {VERSES5, ANVAYA5, KARAKA5, KARAKA5_89, KARAKA5_2728, PADA5};\n';
fs.writeFileSync(require('path').join(__dirname, 'final_ch5.js'), src);
const d = require(require('path').join(__dirname, 'final_ch5.js'));
// 3. structural checks
const errs = [];
if (d.VERSES5.length !== 29) errs.push('VERSES5 length ' + d.VERSES5.length);
d.VERSES5.forEach((v, i) => { if (v.n !== i + 1) errs.push('VERSES5 order at ' + i); });
const MD_COUNTS = {1:18,2:16,3:18,4:15,5:17,6:16,7:17,8:6,9:6,10:15,11:14,12:14,13:16,14:17,15:17,16:14,17:15,18:15,19:19,20:18,21:19,22:18,23:20,24:19,25:14,26:12,27:17,28:16,29:14};
let total = 0;
for (let n = 1; n <= 29; n++) {
  if (!d.ANVAYA5[n]) errs.push('ANVAYA5 missing ' + n);
  if (!d.KARAKA5[n] || !d.KARAKA5[n].hubs || !d.KARAKA5[n].hubs.length) errs.push('KARAKA5 missing/hubless ' + n);
  if (!d.PADA5[n] || !d.PADA5[n].length) errs.push('PADA5 missing ' + n);
  const rows = d.PADA5[n].filter(p => !p[2].includes('वक्तृपदम्'));
  total += rows.length;
  if (rows.length !== MD_COUNTS[n]) errs.push('PADA5 count v' + n + ': app ' + rows.length + ' vs source ' + MD_COUNTS[n]);
}
console.log('PADA rows total (excl. speaker rows):', total, '(source file: 452)');
if (d.KARAKA5[8] !== d.KARAKA5_89 || d.KARAKA5[9] !== d.KARAKA5_89) errs.push('merged 8-9 KARAKA not shared');
if (d.KARAKA5[27] !== d.KARAKA5_2728 || d.KARAKA5[28] !== d.KARAKA5_2728) errs.push('merged 27-28 KARAKA not shared');
console.log('merged 8-9 hubs:', d.KARAKA5_89.hubs.map(h => h.kriya).join(', '));
console.log('merged 27-28 hubs:', d.KARAKA5_2728.hubs.map(h => h.kriya).join(', '));
console.log('ANVAYA 8 === 9:', d.ANVAYA5[8].t === d.ANVAYA5[9].t);
console.log('ANVAYA 27 === 28:', d.ANVAYA5[27].t === d.ANVAYA5[28].t);
console.log('speaker v1:', d.VERSES5[0].speaker, '| v2:', d.VERSES5[1].speaker, '| v29:', d.VERSES5[28].speaker);
console.log('errors:', errs.length ? errs : 'none');
// 4. coverage: every pada word appears as hub or node in the karaka graph
for (let n = 1; n <= 29; n++) {
  const placed = new Map();
  d.KARAKA5[n].hubs.forEach(h => { placed.set(h.kriya, 1); h.nodes.forEach(nd => placed.set(nd[1], (placed.get(nd[1]) || 0) + 1)); });
  const pw = d.PADA5[n].filter(p => !p[2].includes('वक्तृपदम्')).map(p => p[0]);
  const missing = pw.filter(w => !placed.has(w));
  if (missing.length) console.log('v' + n + ' pada words not in graph:', missing.join(', '));
}
// 5. UI wiring checks
for (const s of ['data-ch="5"', 'Chapter 5</button>', 'Chapters 1, 2, 3, 4, 5 and 12 are open now',
                 'Chapter 5, verses 1–29', '5: { name: "Chapter 5", verses: VERSES5']) {
  console.log('contains', JSON.stringify(s), ':', html.includes(s));
}
console.log('ch5 tile still "soon"?', /data-ch-soon="5"/.test(html));
console.log('verify done');
