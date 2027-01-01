// Exercise generation and the lesson player. Every task is a match: word and meaning, sound and word, phrase and translation.
const rnd = n => Math.floor(Math.random() * n);
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = rnd(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };

// ---------- Showing Japanese: romaji only ----------
const ro = (text, cls = '') => `<span class="ro ${cls}" lang="ja-Latn" translate="no">${text}</span>`;
const word = (id, cls) => ro(WORDS[id].ro, cls);
const say = key => canSpeak() && hasClip(key) ? `<button class="say" data-a="say" data-key="${key}" aria-label="${T('Послушать', 'Listen')}">${ICON.sound}</button>` : '';

// ---------- Building tasks ----------
// Near-synonyms never compete in one task, and neither do words that read the same in romaji.
const LOOKALIKES = ['sumimasen gomennasai', 'onegaishimasu dozo kudasai', 'sayonara mataashita', 'kore sore are', 'koko soko asoko', 'ikimasu kimasu kaerimasu arukimasu', 'imasu arimasu', 'samui atsui-weather', 'gohan tabemasu', 'kotoba hon', 'ie heya', 'ichi hitotsu', 'ni futatsu', 'okane en', 'kirei ii', 'nihongo nihonjin', 'genki daijobu', 'asa yoru'].map(g => g.split(' '));
const senses = w => `${w.ru},${w.en}`.split(/[,(]/).map(x => x.replace(')', '').trim()).filter(Boolean);
const bare = s => plain(s).normalize('NFD').replace(/[\u0300-\u036f' ]/g, '');
const clash = (a, b) => a === b || bare(WORDS[a].ro) === bare(WORDS[b].ro) || LOOKALIKES.some(p => p.includes(a) && p.includes(b)) || senses(WORDS[a]).some(x => senses(WORDS[b]).includes(x));
const wordsUpTo = unit => UNITS.slice(0, unit + 1).flatMap(u => u.words);
function four(id, pool, home) { // the answer and three neighbours, mostly from the same unit
  const near = shuffle(pool.filter(x => home(x))), far = shuffle(pool.filter(x => !home(x))), out = [id];
  for (const x of [...near.slice(0, 4), ...far, ...near]) { if (out.length === 4) break; if (!out.some(y => clash(x, y))) out.push(x); }
  return shuffle(out);
}
const wordOptions = (id, unit) => four(id, wordsUpTo(Math.max(unit, WORDS[id].unit)), x => WORDS[x].unit === WORDS[id].unit);
const pick = (id, mode, unit) => ({ t: 'pick', id, mode, opts: wordOptions(id, unit) });
function pairs(ids, byEar) {
  const out = [];
  for (const id of shuffle(ids)) { if (out.length === (byEar ? 4 : 5)) break; if (!out.some(o => clash(o, id))) out.push(id); }
  return out.length < 3 ? null : { t: 'pairs', ids: out, right: shuffle(out), ear: byEar || undefined };
}
function phrase(si, mode) {
  const s = SENTENCES[si], pool = SENTENCES.map((x, i) => i).filter(i => i !== si && SENTENCES[i].unit <= s.unit), near = shuffle(pool).sort((a, b) => SENTENCES[b].unit - SENTENCES[a].unit);
  return { t: 'phrase', s: si, mode, opts: shuffle([si, ...shuffle(near.slice(0, 5)).slice(0, 3)]) };
}
const spots = si => tokensOf(SENTENCES[si]).map((t, i) => [WORD_BY_FORM[t.toLowerCase()], i]).filter(([id]) => id && !['ni', 'kudasai'].includes(id));
function gap(si) {
  const [id, at] = spots(si)[rnd(spots(si).length)];
  return { t: 'gap', s: si, at, id, opts: four(id, wordsUpTo(Math.max(1, SENTENCES[si].unit)).filter(x => !WORDS[x].ro.includes(' ') && !spots(si).some(([y]) => y !== id && y === x)), x => WORDS[x].unit === WORDS[id].unit) };
}
const easy = (id, unit) => pick(id, 'mean', unit);
const hard = (id, unit) => { const kinds = ['find', 'find', ...(canSpeak() ? ['listen', 'hear'] : [])]; return pick(id, kinds[rnd(kinds.length)], unit); };
const phraseTask = si => { const kinds = [...(spots(si).length ? ['gap', 'gap'] : []), 'mean', 'find', ...(canSpeak() ? ['listen'] : [])], k = kinds[rnd(kinds.length)]; return k === 'gap' ? gap(si) : phrase(si, k); };

function newLesson(node) {
  const q = UNITS[node.unit].nodes[0] === node ? [{ t: 'place', u: node.unit }] : [];
  for (let i = 0; i < node.words.length; i += 2) {
    const two = node.words.slice(i, i + 2);
    two.forEach(id => q.push({ t: 'intro', id }));
    shuffle(two).forEach(id => q.push(easy(id, node.unit)));
  }
  q.push(pairs(node.words));
  shuffle(node.words).slice(0, 5).forEach(id => q.push(hard(id, node.unit)));
  if (canSpeak()) q.push(pairs(node.words, true));
  // Early lessons of a unit borrow phrases from the previous one, as revision.
  const own = shuffle(node.sentences), back = node.unit ? shuffle(UNITS[node.unit - 1].sentences) : [];
  [...own, ...back].slice(0, node.unit || own.length ? 3 : 0).forEach(si => q.push(phraseTask(si)));
  return q.filter(Boolean);
}
function mixed(ids, sentences, unit, size) {
  const some = shuffle(sentences).slice(0, 4);
  const q = shuffle(ids).slice(0, size - some.length).map((id, i) => i % 3 ? hard(id, unit) : easy(id, unit));
  some.forEach(si => q.push(phraseTask(si)));
  const p = pairs(ids), out = shuffle(q);
  if (p) out.splice(3, 0, p);
  return out;
}

// ---------- Player ----------
let L = null; // the running lesson, plain JSON so it can survive a page update
const play = document.getElementById('play');
const EXAM_MISTAKES = 3;
const isIntro = e => e.t === 'intro' || e.t === 'place';

function start(kind, node) {
  let q, title;
  if (kind === 'exam') { q = mixed(node.words, node.sentences, node.unit, 14); title = T('Проверка', 'Quiz'); }
  else if (kind === 'review') {
    const due = dueItems(), rest = shuffle(known().filter(id => !due.includes(id))), ids = [...due, ...rest].slice(0, 12);
    q = mixed(ids, [], Math.max(...ids.map(id => WORDS[id].unit)), 12); title = T('Повторение', 'Review');
  } else { q = S.done[node.id] ? mixed(node.words, node.sentences, node.unit, 10) : newLesson(node); title = T(node.title); }
  L = { kind, node: node?.id || null, title, q, i: 0, total: q.length, solved: 0, right: 0, miss: 0, combo: 0, top: 0, phase: 'ask', ui: {} };
  warmUp(q.flatMap(e => [e.id, e.s !== undefined ? SENTENCES[e.s].id : '', ...(e.ids || [])]).filter(Boolean));
  openPlayer();
}
function openPlayer() { document.getElementById('app').hidden = true; play.hidden = false; document.body.classList.add('busy'); hold(); renderTask(true); }
function closePlayer() { L = null; pathLevel = null; play.hidden = true; play.innerHTML = ''; document.getElementById('app').hidden = false; document.body.classList.remove('busy'); render(); toCurrent(); }

const listenButtons = key => `<button class="listen" data-a="say" data-key="${key}" aria-label="${T('Послушать ещё раз', 'Listen again')}">${ICON.sound}</button><button class="link" data-a="slow" data-key="${key}">${T('Медленнее', 'Slower')}</button>`;
function optionList(opts, face, right, wide) {
  const done = L.phase === 'done';
  return `<div class="opts${wide ? ' wide' : ''}">${opts.map((o, i) => `<button data-a="pick" data-i="${i}" ${done ? 'disabled' : ''} class="${done ? o === right ? 'good' : i === L.ui.picked ? 'wrong' : 'dim' : ''}">${face(o)}</button>`).join('')}</div>`;
}
function pairBoard(e) {
  const u = L.ui; u.gone ||= [];
  const left = (id, i) => e.ear && !u.gone.includes(id) ? `${ICON.sound}<span class="hide">${T('Звук', 'Sound')} ${i + 1}</span>` : word(id);
  const b = (id, side, html) => `<button data-a="pair" data-side="${side}" data-id="${id}" class="${u.gone.includes(id) ? 'gone' : u[side] === id ? 'on' : ''}" ${u.gone.includes(id) ? 'disabled' : ''}>${html}</button>`;
  return `<div class="pairs"><div>${e.ids.map((id, i) => b(id, 'l', left(id, i))).join('')}</div><div>${e.right.map(id => b(id, 'r', mean(WORDS[id]))).join('')}</div></div>`;
}
const glossLine = s => s.gloss.length ? `<p class="gloss">${s.gloss.map(([form, ...m]) => `${ro(form)} ${T(m)}`).join('<br>')}</p>` : '';

function taskBody(e) {
  const done = L.phase === 'done';
  if (e.t === 'place') { const u = UNITS[e.u]; return { ask: T(u.place), html: `<div class="place"><img src="img/${u.img}.webp" alt="" width="840" height="1180"><p>${T(u.lore)}</p></div>` }; }
  if (e.t === 'intro') { const w = WORDS[e.id]; return { ask: T('Новое слово', 'New word'), html: `<div class="card">${word(e.id, 'big')}${say(e.id)}<p class="mean">${mean(w)}</p>${T(w.note) ? `<p class="note">${T(w.note)}</p>` : ''}</div>` }; }
  if (e.t === 'pairs') return { ask: e.ear ? T('Соедини звук и перевод', 'Match sounds with meanings') : T('Собери пары', 'Match the pairs'), html: pairBoard(e) };
  if (e.t === 'gap') { const s = SENTENCES[e.s]; return { ask: T('Какое слово пропущено?', 'Which word is missing?'), html: `<div class="card"><p class="phrase">${tokensOf(s).map((t, i) => i === e.at ? `<span class="hole">${done ? ro(t) : ''}</span>` : ro(t)).join(' ')}</p><p class="mean">${mean(s)}</p></div>${optionList(e.opts, o => word(o), e.id)}${glossLine(s)}` }; }
  const isPhrase = e.t === 'phrase', x = isPhrase ? SENTENCES[e.s] : WORDS[e.id], key = x.id, right = isPhrase ? e.s : e.id, of = o => isPhrase ? SENTENCES[o] : WORDS[o], byEar = e.mode === 'listen' || e.mode === 'hear', toMean = e.mode === 'mean' || e.mode === 'hear';
  const ask = e.mode === 'mean' ? T('Что это значит?', 'What does it mean?') : e.mode === 'find' ? T('Как это по-японски?', 'How do you say it in Japanese?') : e.mode === 'hear' ? T('Что это значит на слух?', 'What does this sound mean?') : T('Что прозвучало?', 'What did you hear?');
  return { ask, html: `<div class="card">${byEar ? listenButtons(key) : e.mode === 'mean' ? ro(x.ro, 'big' + (isPhrase ? ' long' : '')) + say(key) : `<p class="prompt">${mean(x)}</p>`}</div>${optionList(e.opts, o => toMean ? mean(of(o)) : ro(of(o).ro), right, isPhrase)}${isPhrase && e.mode === 'mean' ? glossLine(x) : ''}` };
}
function solution(e) {
  const x = e.s !== undefined ? SENTENCES[e.s] : WORDS[e.id];
  return x ? { ro: x.ro, mean: mean(x), key: x.id } : null;
}
const PRAISE = [['Sono tōri', ['именно так', 'exactly so']], ['Sugoi', ['здорово', 'wonderful']], ['Yoku dekimashita', ['хорошо сделано', 'well done']], ['Subarashii', ['прекрасно', 'splendid']]];

function renderTask(fresh) {
  if (L.kind === 'match') return renderMatch();
  const e = L.q[L.i], body = taskBody(e), done = L.phase === 'done', sol = done ? solution(e) : null;
  play.innerHTML = `<header class="bar"><button class="icon" data-a="quit" aria-label="${T('Выйти из урока', 'Leave the lesson')}">${ICON.close}</button>
      ${seamBar(Math.min(1, L.solved / L.total), T('Пройдено', 'Progress'))}
      <b class="combo">${L.kind === 'exam' ? T(`Ошибки: ${L.miss} из ${EXAM_MISTAKES}`, `Mistakes: ${L.miss} of ${EXAM_MISTAKES}`) : L.combo > 2 ? `${L.combo} ${T('подряд', 'in a row')}` : ''}</b></header>
    <section class="task${fresh ? ' in' : ''}"><h1>${body.ask}</h1>${body.html}</section>
    <footer class="${done ? L.ok ? 'ok' : 'no' : ''}"><div>${done ? `<div class="verdict" role="alert"><strong>${L.ok ? `${ro(PRAISE[L.praise][0])} <small>${T(PRAISE[L.praise][1])}</small>` : T('Пока нет. Вот как правильно:', 'Not yet. Here is the right answer:')}</strong>
        ${sol ? `<p>${ro(sol.ro)} <span>${sol.mean}</span></p>` : ''}</div>` : e.opts ? `<button class="ghost" data-a="skip">${T('Не знаю', "I don't know")}</button>` : ''}
      ${done || isIntro(e) ? `<button class="main" data-a="next">${T('Дальше', 'Continue')}</button>` : ''}</div></footer>`;
  if (fresh && (e.t === 'intro' || e.mode === 'listen' || e.mode === 'hear')) speak(solution(e).key);
}
function answer(ok) {
  const e = L.q[L.i], id = e.id;
  L.ok = ok; L.phase = 'done'; L.praise = rnd(PRAISE.length);
  if (ok) { L.solved++; L.combo++; L.top = Math.max(L.top, L.combo); if (!e.again) L.right++; sfx.ok(L.combo); buzz(12); }
  else { L.combo = 0; L.miss++; sfx.bad(); buzz([25, 50, 25]); if (L.kind === 'exam') L.solved++; else L.q.push({ ...e, again: true }); }
  if (id && !(ok && e.again)) mark(id, ok);
  if (e.ids) e.ids.forEach(x => { if (!L.ui.slips?.includes(x)) mark(x, true); });
  const sol = solution(e);
  if (sol) speak(sol.key);
  save(); renderTask();
  play.querySelector('footer .main')?.focus({ preventScroll: true });
}
function next() {
  const e = L.q[L.i];
  if (isIntro(e)) { L.solved++; if (e.id && !S.items[e.id]) mark(e.id, true); }
  if (L.kind === 'exam' && L.miss > EXAM_MISTAKES) return finish(false);
  L.i++; L.ui = {}; L.phase = 'ask';
  if (L.i >= L.q.length) return finish(true);
  renderTask(true); play.scrollTop = 0;
}
function finish(ok) {
  const node = NODES.find(n => n.id === L.node), perfect = ok && L.miss === 0, review = L.kind === 'review', fresh = node && !S.done[node.id];
  S.best.combo = Math.max(S.best.combo, L.top);
  const lines = [];
  if (ok) {
    lines.push([L.kind === 'exam' ? T('Проверка сдана', 'Quiz passed') : review ? T('Повторение', 'Review') : T('Урок пройден', 'Lesson finished'), L.kind === 'exam' ? 25 : review ? 12 : fresh ? 15 : 8]);
    if (perfect) lines.push([T('Ни одной ошибки', 'No mistakes'), 5]);
    if (L.top >= 10) lines.push([T(`${L.top} верных подряд`, `${L.top} right in a row`), 3]);
    if (L.kind === 'exam') for (const n of NODES.slice(0, NODES.indexOf(node) + 1)) { // passing early settles everything above
      if (n !== node) S.done[n.id] ||= 1;
      for (const w of n.words) S.items[w] ||= { b: 2, n: 1, t: Date.now() };
    }
  }
  const xp = lines.reduce((t, l) => t + l[1], 0), was = today().xp || 0;
  const won = ok ? book({ xp, node, fields: { right: L.right, lessons: review ? 0 : 1, perfect: perfect ? 1 : 0, review: review ? 1 : 0 } }) : (save(), { medals: [], level: 0 });
  ok ? sfx.win() : sfx.bad(); if (ok) { buzz([15, 60, 15, 60, 40]); navigator.storage?.persist?.().catch(() => {}); }
  results({ ok, xp, lines, won, was, title: ok ? L.kind === 'exam' ? T('Чаша починена', 'The bowl is mended') : perfect ? T('Ни одной трещины', 'Not a single crack') : T('Шов лёг', 'The seam is set') : T('Пока не сдано', 'Not passed yet') });
}
function results({ ok, xp, lines, won, was, title }) {
  const now = today().xp || 0, goal = S.set.goal, s = streak();
  L = null;
  play.innerHTML = `<section class="results">${bowl(now / goal, was / goal)}<div><h1>${title}</h1>
    ${ok ? `<p class="gain">+${xp} <small>${plural(xp, 'point')}</small></p><ul class="sum">${lines.map(([t, n]) => `<li><span>${t}</span><b>+${n}</b></li>`).join('')}</ul>
      <p>${now >= goal ? T('Чаша сегодня цела.', "Today's bowl is whole.") : T(`На сегодня ${now} из ${goal}.`, `${now} of ${goal} for today.`)} ${T(`Подряд: ${counted(s, 'day')}.`, `Streak: ${counted(s, 'day')}.`)}</p>` : `<p>${T(`Ошибок больше ${EXAM_MISTAKES}. Повтори уроки раздела и возвращайся, попыток сколько угодно.`, `More than ${EXAM_MISTAKES} mistakes. Repeat the lessons of this unit and come back, you can try as often as you like.`)}</p>`}
    ${won.level ? `<p class="won"><img src="img/node-done.webp" alt=""><span><b>${T('Звание', 'Title')}: ${levelName(won.level)}</b>${T('За накопленные очки', 'For the points you earned')}</span></p>` : ''}
    ${won.medals.map(a => `<p class="won"><img src="img/badge-${a.id}.webp" alt=""><span><b>${T(a.name)}</b>${T(a.text)}</span></p>`).join('')}
    ${ok && !hosted && !installed() && Object.keys(S.done).length === 3 ? `<p class="hint">${T('Чтобы игра была под рукой, добавь её на экран телефона: «Награды», внизу «На экран телефона».', 'To keep the game at hand, add it to your phone: Awards, then “On your home screen” at the bottom.')}</p>` : ''}
    <button class="main" data-a="close">${T('Продолжить', 'Continue')}</button></div></section>`;
  play.scrollTop = 0;
  play.querySelector('.main').focus({ preventScroll: true });
}

function act(a, el) {
  if (a === 'say') return speak(el.dataset.key);
  if (a === 'slow') return speak(el.dataset.key, true);
  if (a === 'close') return closePlayer();
  if (!L) return;
  if (L.kind === 'match') return matchAct(a, el);
  const e = L.q[L.i];
  if (a === 'quit') return openSheet(`<h2>${T('Выйти из урока?', 'Leave the lesson?')}</h2><p>${T('Ответы по словам сохранятся, но сам урок придётся начать заново.', 'Your answers are saved, but the lesson will start over.')}</p><div class="row"><button class="main" data-a="dismiss">${T('Остаться', 'Stay')}</button><button class="ghost" data-a="leave">${T('Выйти', 'Leave')}</button></div>`);
  if (a === 'next') return L.phase === 'done' || isIntro(e) ? next() : undefined;
  if (L.phase === 'done') return;
  if (a === 'pick') { L.ui.picked = +el.dataset.i; return answer(e.opts[L.ui.picked] === (e.t === 'phrase' ? e.s : e.id)); }
  if (a === 'skip') { L.ui.picked = -1; return answer(false); }
  if (a === 'pair') return pairPick(e, el);
}
function pairPick(e, el) {
  const u = L.ui, { side, id } = el.dataset;
  if (side === 'l') speak(id);
  u[side] = id;
  if (!u.l || !u.r) { sfx.tap(); return renderTask(); }
  const { l, r } = u; delete u.l; delete u.r;
  if (l === r) { u.gone.push(l); if (u.gone.length === e.ids.length) return answer(true); sfx.ok(u.gone.length); buzz(12); return renderTask(); }
  sfx.bad(); buzz([25, 50, 25]); L.miss++; L.combo = 0;
  if (!(u.slips ||= []).includes(l)) { u.slips.push(l); mark(l, false); save(); }
  renderTask();
  for (const [s, x] of [['l', l], ['r', r]]) { const b = play.querySelector(`[data-side="${s}"][data-id="${x}"]`); b?.classList.add('shake'); setTimeout(() => b?.classList.remove('shake'), 450); }
}
