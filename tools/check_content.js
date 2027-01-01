// Checks the compiled course together with the game code: what the player can meet, and that only romaji is ever shown.
const fs = require('fs'), path = require('path'), vm = require('vm'), site = path.join(__dirname, '..', 'site'), read = f => fs.readFileSync(path.join(site, f), 'utf8');
const bad = [], say = m => bad.push(m), SCRIPT = /[\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]/;
for (const f of ['index.html', 'manifest.json', 'manifest.en.json', 'css/app.css', ...fs.readdirSync(path.join(site, 'js')).map(x => 'js/' + x)]) if (SCRIPT.test(read(f))) say(`${f} contains kana or kanji`);
const lesson = read('js/lesson.js'), box = vm.createContext({ console, Math, S: {}, canSpeak: () => true });
vm.runInContext(read('js/course.js') + read('js/content.js') + lesson.slice(0, lesson.indexOf('// ---------- Player')) + `
  const ids = Object.keys(WORDS); LOOKALIKES.flat().forEach(x => WORDS[x] || out.push('unknown look-alike ' + x));
  for (let round = 0; round < 40; round++) for (const id of ids) { const o = wordOptions(id, WORDS[id].unit); if (o.length !== 4 || o.some((a, i) => o.some((b, j) => i < j && id !== a && id !== b ? false : i < j && clash(a, b)))) out.push('options for ' + id + ': ' + o); }
  for (let round = 0; round < 40; round++) SENTENCES.forEach((s, i) => { for (const e of [phraseTask(i), phrase(i, 'mean'), ...(spots(i).length ? [gap(i)] : [])]) if (e.opts.length !== 4 || new Set(e.opts).size !== 4) out.push('task for ' + s.id); });
  for (const n of NODES) if (n.kind === 'lesson' && !(pairs(n.words) && pairs(n.words, true))) out.push('no pairs in ' + n.id);
  SENTENCES.forEach(s => s.ru && s.en || out.push('no translation ' + s.id));
  counts = { units: UNITS.length, words: ids.length, sentences: SENTENCES.length, withGap: SENTENCES.filter((s, i) => spots(i).length).length };`, Object.assign(box, { out: bad, counts: null }));
if (fs.existsSync(path.join(site, 'audio/ja.json'))) { const v = JSON.parse(read('audio/ja.json')); const need = vm.runInContext('[...Object.keys(WORDS), ...SENTENCES.map(s => s.id)]', box); need.forEach(k => v[k] || say('no voice for ' + k)); Object.keys(v).forEach(k => need.includes(k) || say('spare voice ' + k)); } else say('no voice index');
console.log(JSON.stringify(box.counts), [...new Set(bad)].slice(0, 30)); process.exit(bad.length ? 1 : 0);
