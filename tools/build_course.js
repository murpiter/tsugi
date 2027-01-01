// Compiles tools/course/*.txt into site/js/course.js and checks the material.
// Kana and kanji stay here: the site only ever receives romaji. Usage: build_course.js [check | dump]
const fs = require('fs'), path = require('path'), dir = path.join(__dirname, 'course');

// ---------- Kana to romaji: revised Hepburn with macrons ----------
// Input is kana as pronounced, with spaces between words: the particles are written わ, え, お.
// "|" keeps two vowels apart (おも|う omou), "^" makes a capital.
const ROWS = { '': 'あいうえお', k: 'かきくけこ', s: 'さ すせそ', t: 'た  てと', n: 'なにぬねの', h: 'はひ へほ', m: 'まみむめも', y: 'や ゆ よ', r: 'らりるれろ', w: 'わ', g: 'がぎぐげご', z: 'ざ ずぜぞ', d: 'だ  でど', b: 'ばびぶべぼ', p: 'ぱぴぷぺぽ' };
const MORA = { し: 'shi', ち: 'chi', つ: 'tsu', ふ: 'fu', じ: 'ji', ぢ: 'ji', づ: 'zu', を: 'o', ん: 'n', ゔ: 'vu' };
for (const [c, kana] of Object.entries(ROWS)) [...kana].forEach((k, i) => { if (k !== ' ') MORA[k] = c + 'aiueo'[i]; });
const SMALL = { ゃ: 'a', ゅ: 'u', ょ: 'o', ぁ: 'a', ぃ: 'i', ぅ: 'u', ぇ: 'e', ぉ: 'o' };
const PUNCT = { '。': '.', '、': ',', '？': '?', '！': '!' };
function wordRomaji(kana) {
  const out = []; // one entry per sound
  const cap = kana[0] === '^';
  for (const c of kana.replace('^', '').replace(/[ァ-ヴ]/g, x => String.fromCharCode(x.charCodeAt(0) - 96))) {
    if (c === '|' || c === 'っ' || c === 'ー') out.push(c);
    else if (SMALL[c]) { const p = out.pop(); out.push('ゃゅょ'.includes(c) ? (/^(sh|ch|j)/.test(p) ? p.slice(0, -1) : p.slice(0, -1) + 'y') + SMALL[c] : p.slice(0, -1) + SMALL[c]); }
    else if (PUNCT[c]) out.push(PUNCT[c]);
    else if (MORA[c]) out.push(MORA[c]);
    else throw new Error(`unknown kana "${c}" in ${kana}`);
  }
  let s = '';
  out.forEach((m, i) => {
    const last = s.at(-1), long = { a: 'ā', u: 'ū', e: 'ē', o: 'ō' };
    if (m === '|') return;
    if (m === 'っ') { const n = out[i + 1] || ''; s += n.startsWith('ch') ? 't' : n[0]; return; }
    if (m === 'ー') { s = s.slice(0, -1) + (long[last] || 'ī'); return; }
    if (out[i - 1] !== '|' && ((m === last && long[m]) || (m === 'u' && last === 'o'))) { s = s.slice(0, -1) + long[last]; return; }
    if (out[i - 1] === 'n' && /^[aiueoy]/.test(m)) s += "'";
    s += m;
  });
  return cap ? s[0].toUpperCase() + s.slice(1) : s;
}
const romaji = kana => kana.split(' ').map(wordRomaji).join(' ');
const sentence = kana => { const s = romaji(kana); return s[0].toUpperCase() + s.slice(1); };

// ---------- Reading the text files ----------
const units = [], pair = s => { const p = s.split(' / '); if (p.length !== 2) throw new Error('needs "russian / english": ' + s); return p.map(x => x.trim()); };
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.txt')).sort()) for (const line of fs.readFileSync(path.join(dir, f), 'utf8').split('\n')) {
  const u = units.at(-1), cut = s => s.split('|').map(x => x.trim());
  if (!line.trim() || line[0] === '#') continue;
  if (line[0] === '@') { const [id, img, title, place] = cut(line.slice(1)); units.push({ id, img, title: pair(title), place: pair(place), lessons: [], sentences: [] }); }
  else if (/^(tip|lore) \|/.test(line)) { const at = line.indexOf('|'); u[line.slice(0, at).trim()] = pair(line.slice(at + 1)); }
  else if (line[0] === '-') u.lessons.push({ title: pair(line.slice(1)), words: [] });
  else if (line[0] === '>') { // the vowel separator is not needed in sentences so far, so "|" only splits columns
    const [kana, jp, ru, en, gloss] = cut(line.slice(1));
    u.sentences.push({ id: `${u.id}-s${u.sentences.length + 1}`, kana, jp, ro: sentence(kana), ru, en, gloss: (gloss || '').split(' ; ').filter(Boolean).map(g => g.split(' = ').map(x => x.trim())) });
  } else { const [id, kana, jp, ru, en, noteRu = '', noteEn = ''] = cut(line); u.lessons.at(-1).words.push({ id, kana, jp, ro: romaji(kana), ru, en, note: [noteRu, noteEn] }); }
}
const words = units.flatMap(u => u.lessons.flatMap(l => l.words)), sentences = units.flatMap(u => u.sentences);

// ---------- Checks ----------
const problems = [], SCRIPT = /[\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]/;
const twice = (list, what) => { const seen = {}; for (const [k, w] of list) { if (seen[k]) problems.push(`same ${what}: ${k} (${seen[k]}, ${w})`); seen[k] = w; } };
twice(words.map(w => [w.id, w.ro]), 'id'); twice(words.map(w => [w.ru, w.id]), 'Russian'); twice(words.map(w => [w.en, w.id]), 'English');
twice(words.filter(w => !w.id.includes('-')).map(w => [w.ro, w.id]), 'romaji, give each an id like ame-rain');
const met = new Set();
for (const u of units) {
  if (!u.tip || !u.lore) problems.push('no tip or lore: ' + u.id);
  for (const w of u.lessons.flatMap(l => l.words)) w.ro.toLowerCase().split(' ').forEach(t => met.add(t));
  for (const s of u.sentences) {
    for (const g of s.gloss) { if (g.length !== 3) problems.push('gloss needs "form = russian = english": ' + s.ro); met.add(g[0].toLowerCase()); if (!s.ro.toLowerCase().includes(g[0].toLowerCase())) problems.push(`gloss "${g[0]}" is not in: ${s.ro}`); }
    for (const t of s.ro.toLowerCase().replace(/[,.?!]/g, '').split(' ')) if (!met.has(t)) problems.push(`unseen form "${t}" in: ${s.ro}`);
  }
}
for (const w of [...words, ...sentences]) {
  if (!w.ru || !w.en) problems.push('no translation: ' + w.ro);
  if (/[a-z]/i.test(w.ru) || /[а-яё]/i.test(w.en)) problems.push('mixed languages: ' + w.ro);
  if (w.note && !w.note[0] !== !w.note[1]) problems.push('note in one language only: ' + w.ro);
}

// ---------- Output ----------
const text = JSON.stringify(units.map(u => ({ ...u, lessons: u.lessons.map(l => ({ title: l.title, words: l.words.map(({ kana, jp, ...w }) => w) })), sentences: u.sentences.map(({ kana, jp, ...s }) => s) })));
if (SCRIPT.test(text)) problems.push('Japanese script would reach the site');
if (process.argv[2] === 'dump') { console.log(JSON.stringify(units.map(u => ({ id: u.id, clips: [...u.lessons.flatMap(l => l.words), ...u.sentences].map(({ id, kana, jp, ro }) => ({ id, kana, jp, ro })) })))); process.exit(); }
fs.writeFileSync(path.join(__dirname, '../site/js/course.js'), `// Generated by tools/build_course.js from tools/course. Edit the text files, not this one.\nconst UNITS = ${text.replace(/\{"id":"u\d+",/g, '\n$&')};\n`);
console.log(`${units.length} units, ${words.length} words, ${sentences.length} sentences`);
if (process.argv[2] === 'check') console.log(words.map(w => w.ro).join(', ') + '\n' + sentences.map(s => s.ro).join('\n'));
if (problems.length) { console.log(problems.join('\n')); process.exitCode = 1; }
