// Screens and navigation.
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const TABS = [['path', ['Путь', 'Path']], ['words', ['Слова', 'Words']], ['awards', ['Награды', 'Awards']]];
let tab = 'path', query = '', levelFilter = 'all', rows = 0;
let pathLevel = null; // the level on screen; null follows the player

// ---------- Path ----------
const SWAY = [34, 63, 41, 66, 37];
const ROW = 126, HEAD = 300, TAIL = 96;
// The path is a crack in the picture. It is mended with gold as far as the player has come.
function crackPath(pts, seed) {
  let x = seed * 7919 + 11; const next = () => (x = (x * 9301 + 49297) % 233280) / 233280;
  return pts.slice(1).reduce((d, [bx, by], i) => {
    const [ax, ay] = pts[i], steps = Math.max(3, Math.round((by - ay) / 26));
    for (let k = 1; k <= steps; k++) { const t = k / steps, off = k < steps ? (next() - .5) * 7 : 0; d += `L${(ax + (bx - ax) * t + off).toFixed(1)} ${(ay + (by - ay) * t + (k < steps ? (next() - .5) * 12 : 0)).toFixed(0)}`; }
    return d;
  }, `M${pts[0]}`);
}
// Short hairlines that leave the crack and end nowhere.
const hairlines = (n, seed) => Array.from({ length: n }, (_, i) => { const x = SWAY[i % 5], y = HEAD + ROW * i + ROW / 2, to = x < 50 ? -1 : 1, k = (i * 5 + seed * 3) % 4; return `M${x} ${y}l${to * (7 + k)} ${-16 - 5 * k}l${to * (4 + k * 2)} ${3 - k * 7}`; }).join('');
function landHtml(u, ui) {
  const n = u.nodes.length, first = NODES.indexOf(u.nodes[0]), cur = currentIndex(), done = u.nodes.filter(x => S.done[x.id]).length, h = HEAD + ROW * n + TAIL;
  const stops = [[50, HEAD - 62], ...u.nodes.map((_, i) => [SWAY[i % 5], HEAD + ROW * i + ROW / 2]), [50, h]];
  let reached = 0; while (reached < n && S.done[u.nodes[reached].id]) reached++;
  const way = (pts, cls) => pts.length < 2 ? '' : `<path class="${cls}" d="${crackPath(pts, ui + 1)}"/>`;
  return `<section class="land" id="unit-${ui + 1}" style="height:${h}px">
    <img class="scene" src="img/${u.img}.webp" alt="" loading="lazy" width="840" height="1180">
    <svg class="crack" viewBox="0 0 100 ${h}" preserveAspectRatio="none" aria-hidden="true"><path class="hair" d="${hairlines(n, ui)}"/>${way(stops, 'edge')}${way(stops, 'deep')}${reached ? way(stops.slice(0, reached === n ? n + 2 : reached + 1), 'gold') + way(stops.slice(0, reached === n ? n + 2 : reached + 1), 'shine') : ''}</svg>
    <header><div class="plate"><h3>${T(u.title)}</h3><p>${T(u.place)}</p><small>${T(`${done} из ${n}`, `${done} of ${n}`)}</small></div><button class="tipbtn" data-a="tip" data-u="${ui}" aria-label="${T('О разделе и о месте', 'About this unit and this place')}">${ICON.tip}</button></header>
    ${u.nodes.map((x, i) => {
      const k = first + i, state = S.done[x.id] ? 'done' : k === cur || isOpen(k) ? 'now' : 'lock', px = SWAY[i % 5], exam = x.kind === 'exam';
      return `<button class="node ${state} ${exam ? 'exam' : ''} ${px < 50 ? 'right' : 'left'}" data-a="node" data-k="${k}" style="left:${px}%;top:${HEAD + ROW * i + ROW / 2}px" ${k === cur ? 'id="current"' : ''}>
        <img src="img/${exam ? 'bowl' : 'node'}-${state}.webp" alt="" width="130" height="130">
        <span class="label"><b>${T(x.title)}</b><small>${state === 'now' ? exam ? T('Сдать раздел', 'Pass the unit') : T('Начать', 'Start') : state === 'done' ? T('Повторить', 'Repeat') : exam ? T('Уже знаю это', 'I know this') : counted(x.words.length, 'word')}</small></span></button>`;
    }).join('')}
  </section>`;
}
const levelNodes = n => NODES.filter(x => UNITS[x.unit].level === n);
const levelShare = n => { const all = levelNodes(n); return all.filter(x => S.done[x.id]).length / all.length; };
const shownLevel = () => pathLevel ?? UNITS[NODES[currentIndex()]?.unit ?? UNITS.length - 1].level;
const levelBar = (action, on) => LEVELS.length < 2 ? '' : `<div class="levels">${LEVELS.map((l, i) => `<button data-a="${action}" data-id="${i}" aria-pressed="${on === i}" aria-label="${T('Уровень', 'Level')} ${i + 1}. ${T(l.name)}" title="${T(l.name)}" style="--s:${levelShare(i) * 100}%">${i + 1}</button>`).join('')}</div>`;
function pathView() {
  const n = shownLevel(), l = LEVELS[n], units = UNITS.map((u, i) => [u, i]).filter(([u]) => u.level === n), count = units.reduce((t, [u]) => t + u.words.length, 0), next = LEVELS[n + 1], finished = currentIndex() < 0;
  return `<div class="path"><div class="gate"><p class="season">${T(l.season)}</p><h2>${T(l.name)}</h2><p>${T(l.text)}</p>
      <p class="tally">${counted(count, 'word')}, ${T('пройдено', 'done')} ${Math.floor(levelShare(n) * 100)}%</p>${levelBar('level', n)}</div>
    ${units.map(([u, i]) => landHtml(u, i)).join('')}
    <div class="gate end">${next ? `<p class="season">${T(next.season)}</p><h2>${T(next.name)}</h2><p>${T(next.text)}</p><button class="main" data-a="level" data-id="${n + 1}">${T('Уровень', 'Level')} ${n + 2}</button>`
      : `<h2>${finished ? T('Весна пройдена', 'Spring is behind you') : T('Здесь путь пока кончается', 'The path ends here for now')}</h2><p>${T(NEXT_LEVEL)}</p>${finished ? `<p>${T('Слова забываются тихо, как опадают лепестки. Возвращайся их повторять.', 'Words leave quietly, the way petals fall. Come back to review them.')}</p>` : ''}`}</div></div>`;
}

// ---------- Side panel ----------
function reviewButton() {
  const due = dueItems().length;
  return known().length < 5 ? '' : `<button class="main" data-a="review">${due ? `${T('Повторить', 'Review')}: ${counted(due, 'word')}` : T('Повторить слова', 'Review words')}</button>`;
}
// The Words tab offers both ways to review: plain pairs, or mixed tasks.
const practiceButtons = () => known().length < 5 ? '' : `<div class="row practice"><button class="main" data-a="match">${T('Повторять парами', 'Match pairs')}</button><button class="ghost" data-a="review">${T('Повторять в заданиях', 'Review in tasks')}</button></div>`;
function sideHtml() {
  const xp = today().xp || 0, goal = S.set.goal;
  return `<div class="sidebox"><div class="goal">${bowl(xp / goal)}<div><h2>${xp} ${T('из', 'of')} ${goal}</h2><p>${xp >= goal ? T('Чаша цела, на сегодня достаточно', 'The bowl is whole, enough for today') : T('очков сегодня', 'points today')}</p></div></div>
    ${reviewButton() || `<p>${T('После первого урока здесь появится повторение слов.', 'After your first lesson you can review words here.')}</p>`}</div>`;
}
function topHtml() {
  const s = streak(), xp = totalXp();
  return `<b class="brand">Tsugi</b><button class="lang" data-a="set" data-key="lang" data-v="${T('en', 'ru')}" lang="${T('en', 'ru')}" aria-label="${T('Switch to English', 'Перейти на русский')}">${T('EN', 'РУ')}</button><span class="stats"><span title="${T('Дней подряд', 'Days in a row')}">${ICON.day}<b>${s}</b><small>${plural(s, 'day')}</small></span><span title="${T('Очки', 'Points')}">${ICON.seam}<b>${xp}</b><small>${plural(xp, 'point')}</small></span></span>`;
}

// ---------- Dictionary ----------
function wordRows() {
  const q = query.trim().toLowerCase().replace(/ё/g, 'е');
  const list = Object.values(WORDS).filter(w => (levelFilter === 'all' || (levelFilter === 'known' ? !!S.items[w.id] : w.level === +levelFilter))
    && (!q || [w.ro, bare(w.ro), bare(w.ro).replace(/ou/g, 'o'), w.ru.replace(/ё/g, 'е'), w.en].some(t => t.toLowerCase().includes(q))));
  if (!list.length) return `<p class="empty">${levelFilter === 'known' && !q ? T('Пока пусто. Пройди первый урок, и слова появятся здесь.', 'Nothing yet. Finish your first lesson, and words will appear here.') : T('Ничего не нашлось. Попробуй по-русски или на ромадзи.', 'Nothing found. Try English or romaji.')}</p>`;
  const more = list.length - rows, title = LEVELS[levelFilter] && T(LEVELS[levelFilter].name);
  return `<p class="count">${title ? `${title}: ` : ''}${counted(list.length, 'word')}</p><ul class="dict">${list.slice(0, rows).map(w => { const b = S.items[w.id]?.b; return `<li>${say(w.id) || '<span></span>'}${word(w.id)}<span class="ru">${mean(w)}</span><span class="dots" title="${b === undefined ? T('ещё не встречалось', 'not met yet') : T(`прочность ${b} из 5`, `strength ${b} of 5`)}">${b === undefined ? '' : [1, 2, 3, 4, 5].map(i => `<i class="${i <= b ? 'on' : ''}"></i>`).join('')}</span></li>`; }).join('')}</ul>${more > 0 ? `<button class="ghost more" data-a="more">${T('Показать ещё', 'Show')} ${Math.min(more, PAGE)}${T('', ' more')}</button>` : ''}`;
}
const PAGE = 80;
const freshRows = () => { rows = PAGE; $('rows').innerHTML = wordRows(); };
const wordsView = () => (rows ||= PAGE, `<div class="page"><h1>${T('Слова', 'Words')}</h1><p class="lead">${T('Весь словарь игры. Точки показывают, насколько прочно слово запомнилось.', 'Every word in the game. The dots show how well you remember it.')}</p>${practiceButtons()}
  <input id="search" type="search" enterkeyhint="search" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="${T('Искать: вода', 'Search: water')}, mizu" aria-label="${T('Поиск по словам', 'Search words')}" value="${esc(query)}" autocomplete="off">
  <div class="chips">${[['all', T('Все', 'All')], ['known', T('Знакомые', 'Met')]].map(([id, t]) => `<button data-a="filter" data-id="${id}" aria-pressed="${levelFilter === id}">${t}</button>`).join('')}</div>${levelBar('filter', +levelFilter)}<div id="rows">${wordRows()}</div></div>`);

// ---------- Awards and settings ----------
function awardsView() {
  const xp = totalXp(), n = level(xp), a = levelStart(n), b = levelStart(n + 1), got = ACHIEVEMENTS.filter(x => S.ach[x.id]).length;
  const week = Array.from({ length: 7 }, (_, i) => shiftDay(dayKey(), i - 6)), max = Math.max(S.set.goal, ...week.map(k => S.days[k]?.xp || 0));
  const choice = (key, opts) => `<div class="chips">${opts.map(([v, t]) => `<button data-a="set" data-key="${key}" data-v="${v}" aria-pressed="${String(S.set[key]) === String(v)}">${t}</button>`).join('')}</div>`;
  return `<div class="hero"><img src="img/garden.webp" alt="" width="840" height="1180"><div><h1>${levelName(n)}</h1><p>${T('Уровень', 'Level')} ${n}. ${counted(xp, 'point')}, ${T(`до следующего ещё ${b - xp}`, `${b - xp} to the next`)}</p>${seamBar((xp - a) / (b - a), T("До следующего звания", "To the next title"))}</div></div>
  <div class="page"><div class="narrow">${sideHtml()}</div><dl class="facts">${[[known().length, `${plural(known().length, 'word')} ${T('из', 'of')} ${Object.keys(WORDS).length}`], [streak(), `${plural(streak(), 'day')} ${T('подряд', 'in a row')}`], [total('perfect'), `${plural(total('perfect'), 'lesson')} ${T('без ошибок', 'with no mistakes')}`]].map(([v, t]) => `<div><dt>${t}</dt><dd>${v}</dd></div>`).join('')}</dl>
    <h2>${T('Неделя', 'This week')}</h2><div class="week">${week.map(k => { const v = S.days[k]?.xp || 0, [y, m, d] = k.split('-').map(Number); return `<div><b>${v || ''}</b><i class="${v >= S.set.goal ? 'full' : ''}" style="height:${v / max * 84}px"></i><span>${T('вс пн вт ср чт пт сб', 'Su Mo Tu We Th Fr Sa').split(' ')[new Date(y, m - 1, d).getDay()]}</span></div>`; }).join('')}</div>
    <h2>${T('Значки', 'Badges')}: ${got} ${T('из', 'of')} ${ACHIEVEMENTS.length}</h2><ul class="badges">${ACHIEVEMENTS.map(x => { const v = Math.min(x.of, x.val()), has = !!S.ach[x.id]; return `<li class="${has ? 'has' : ''}"><img src="img/badge-${x.id}.webp" alt="" width="110" height="110" loading="lazy"><b>${T(x.name)}</b><span>${T(x.text)}</span>${has ? '' : `<small>${v} ${T('из', 'of')} ${x.of}</small>`}</li>`; }).join('')}</ul>
    <h2>${T('Настройки', 'Settings')}</h2><div class="settings">
      <div><h3>Язык / Language</h3>${choice('lang', [['ru', 'Русский'], ['en', 'English']])}</div>
      <div><h3>${T('Цель на день', 'Daily goal')}</h3>${choice('goal', [[15, '15'], [30, '30'], [50, '50'], [80, '80']])}</div>
      <div><h3>${T('Голос', 'Voice')}</h3>${choice('voice', [[true, T('Включён', 'On')], [false, T('Выключен', 'Off')]])}</div>
      <div><h3>${T('Звуки', 'Sounds')}</h3>${choice('sound', [[true, T('Включены', 'On')], [false, T('Выключены', 'Off')]])}</div>
      ${deviceSettings()}
      <div><h3>${T('Начать заново', 'Start over')}</h3><button class="ghost" data-a="reset">${T('Стереть прогресс', 'Erase progress')}</button></div></div>
    <p class="small">${T('Прогресс хранится в этом браузере. Голос синтезирован моделью Kokoro-82M (лицензия Apache 2.0), интонация слов взята из словаря ударений. Картинки нарисованы кодом игры.', 'Progress is kept in this browser. The voice is synthesized by the Kokoro-82M model (Apache 2.0 licence), and word melody follows an accent dictionary. The pictures are drawn by the code of this game.')}</p></div>`;
}

// ---------- Shell ----------
const VIEWS = { path: pathView, words: wordsView, awards: awardsView };
function render() {
  useLang(S.set.lang);
  $('nav').innerHTML = TABS.map(([id, t]) => `<a href="#${id}" ${tab === id ? 'aria-current="page"' : ''}>${ICON[id]}<span>${T(t)}</span></a>`).join('');
  $('top').innerHTML = topHtml();
  $('main').innerHTML = VIEWS[tab]();
  $('side').innerHTML = sideHtml();
}
function toCurrent() { if (tab === 'path') { const n = $('current'); if (n && currentIndex() > 0) n.scrollIntoView({ block: 'center' }); else scrollTo(0, 0); } }
function route() {
  const id = location.hash.slice(1), old = tab;
  tab = VIEWS[id] ? id : 'path';
  render();
  if (tab === 'path') { if (old !== tab && pathLevel !== null) { pathLevel = null; render(); } toCurrent(); } else if (old !== tab) scrollTo(0, 0);
}
function openSheet(html) { const d = $('sheet'); d.innerHTML = html; d.scrollTop = 0; if (!d.open) { d.showModal(); d.focus({ preventScroll: true }); hold(); } document.body.classList.add('busy'); }

function onAction(a, el) {
  if (a === 'dismiss') return $('sheet').close();
  if (a === 'leave') { $('sheet').close(); return closePlayer(); }
  if (a === 'node') {
    const k = +el.dataset.k, node = NODES[k];
    if (isOpen(k)) return start(node.kind, node);
    const exam = UNITS[node.unit].nodes.at(-1);
    return openSheet(`<h2>${node.kind === 'exam' ? T('Сдать досрочно?', 'Skip ahead?') : T('Этот урок ещё закрыт', 'This lesson is still closed')}</h2><p>${node.kind === 'exam' ? '' : T('Уроки открываются по порядку, сверху вниз. ', 'Lessons open in order, from top to bottom. ')}${T(`Если раздел «${UNITS[node.unit].title[0]}» уже знаком, сдай проверку: 14 вопросов, до ${EXAM_MISTAKES} ошибок. Всё, что выше, тоже засчитается.`, `If you already know “${UNITS[node.unit].title[1]}”, take the quiz: 14 questions, up to ${EXAM_MISTAKES} mistakes. Everything above will count as done too.`)}</p><div class="row"><button class="main" data-a="jump" data-id="${exam.id}">${T('Сдать проверку', 'Take the quiz')}</button><button class="ghost" data-a="dismiss">${T('Закрыть', 'Close')}</button></div>`);
  }
  if (a === 'jump') { $('sheet').close(); return start('exam', NODES.find(n => n.id === el.dataset.id)); }
  if (a === 'tip') { const u = UNITS[+el.dataset.u]; return openSheet(`<h2>${T(u.title)}</h2><p>${T(u.tip)}</p><ul class="examples">${u.sentences.slice(0, 4).map(i => SENTENCES[i]).map(s => `<li>${say(s.id) || '<i></i>'}${ro(s.ro)}<span>${mean(s)}</span></li>`).join('')}</ul><div class="lore"><img src="img/${u.img}.webp" alt="" width="840" height="1180"><div><h3>${T(u.place)}</h3><p>${T(u.lore)}</p></div></div><div class="row"><button class="main" data-a="dismiss">${T('Понятно', 'Got it')}</button></div>`); }
  if (a === 'review') return start('review');
  if (a === 'match') return startMatch();
  if (a === 'filter') { levelFilter = el.dataset.id; document.querySelectorAll('[data-a="filter"]').forEach(b => b.setAttribute('aria-pressed', b === el)); return freshRows(); }
  if (a === 'more') { rows += PAGE; $('rows').innerHTML = wordRows(); return; }
  if (a === 'level') { pathLevel = +el.dataset.id; render(); return scrollTo(0, 0); }
  if (a === 'set') { const v = el.dataset.v; S.set[el.dataset.key] = v === 'true' ? true : v === 'false' ? false : /^\d+$/.test(v) ? +v : v; S.setAt = Date.now(); save(); const y = scrollY; render(); scrollTo(0, y); return; }
  if (a === 'reset') return openSheet(`<h2>${T('Стереть весь прогресс?', 'Erase all progress?')}</h2><p>${T('Очки, слова и значки исчезнут. Вернуть их нельзя.', 'Points, words and badges will disappear. This cannot be undone.')}</p><div class="row"><button class="main" data-a="dismiss">${T('Оставить', 'Keep it')}</button><button class="ghost" data-a="wipe-all">${T('Стереть', 'Erase')}</button></div>`);
  if (a === 'wipe-all') { const set = S.set; S = emptyState(); S.set = set; S.reset = S.setAt = S.started = Date.now(); save(); $('sheet').close(); return render(); }
  if (deviceAction(a)) return;
  act(a, el);
}
$('sheet').addEventListener('close', () => document.body.classList.toggle('busy', !play.hidden));
document.addEventListener('click', ev => {
  const el = ev.target.closest('[data-a]');
  if (el && !el.disabled) return onAction(el.dataset.a, el);
  if (ev.target === $('sheet')) $('sheet').close();
});
document.addEventListener('input', ev => { if (ev.target.id === 'search') { query = ev.target.value; freshRows(); } });
document.addEventListener('keydown', ev => {
  if (!L || $('sheet').open || ev.ctrlKey || ev.metaKey || ev.altKey) return;
  if (/^[1-9]$/.test(ev.key)) { const b = play.querySelectorAll('.opts button')[+ev.key - 1]; if (b && !b.disabled) b.click(); }
  else if (ev.key === 'Enter' && !/BUTTON|A/.test(document.activeElement?.tagName)) play.querySelector('footer .main:not([disabled])')?.click();
  else if (ev.key === 'Escape') onAction('quit', play);
});
document.addEventListener('keydown', ev => { if (ev.key === 'Enter' && ev.target.id === 'search') ev.target.blur(); }); // lets the phone keyboard go
addEventListener('hashchange', route);
onVoice = () => { if (!L) render(); else if (L.phase === 'ask') renderTask(); };

function boot(kept) {
  route();
  if (kept?.L?.q) { L = kept.L; openPlayer(); }
}
const hot = window.claude?.hot;
hot?.snapshot?.(() => ({ L }));
hot?.ready ? hot.ready(boot) : boot(hot?.data);
