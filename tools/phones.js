// Opens every screen and task type on several phone sizes, reports layout faults and makes one contact sheet per phone.
// Usage: phones.js URL OUT_DIR [device ...]
const { chromium } = require('playwright');
const [url, dir, ...only] = process.argv.slice(2);
const PHONES = { tiny: [320, 568], small: [360, 640], iphone: [390, 664], big: [430, 800], side: [780, 340] };
const LONG = `window.LONG = SENTENCES.map((s, i) => [s.ro.length + mean(s).length, i]).sort((a, b) => b[0] - a[0])[0][1]; window.LONGWORD = Object.values(WORDS).sort((a, b) => b.ro.length - a.ro.length)[0].id`;
const SCREENS = [
  ['start', `S = emptyState(); location.hash = ''; render(); scrollTo(0, 0)`],
  ['land', `scrollTo(0, 190)`],
  ['path', `NODES.slice(0, 9).forEach(n => { S.done[n.id] = 1; n.words.forEach(w => mark(w, true)); }); S.days[dayKey()] = { xp: 1264, perfect: 2 }; S.best.streak = 12; render(); toCurrent()`],
  ['mended', `document.getElementById('unit-2').scrollIntoView()`], ['end', `document.querySelector('.gate.end').scrollIntoView()`],
  ['words', `location.hash = 'words'`], ['awards', `location.hash = 'awards'`], ['settings', `document.querySelector('.settings').scrollIntoView()`],
  ['tip', `tab = 'path'; render(); onAction('tip', { dataset: { u: 5 } })`],
  ...Object.entries({
    place: `{ t: 'place', u: UNITS.map((u, i) => [T(u.lore).length, i]).sort((a, b) => b[0] - a[0])[0][1] }`, intro: `{ t: 'intro', id: LONGWORD }`, mean: `pick(LONGWORD, 'mean', 0)`, find: `pick(LONGWORD, 'find', 0)`, listen: `pick('mizu', 'listen', 3)`, hear: `pick('okaerinasai', 'hear', 3)`,
    pairs: `pairs(NODES[1].words)`, ear: `pairs(NODES[1].words, true)`, phmean: `phrase(LONG, 'mean')`, phfind: `phrase(LONG, 'find')`, phlisten: `phrase(LONG, 'listen')`, gap: `gap(LONG)`
  }).map(([n, e]) => ['t-' + n, `${LONG}; if ($('sheet').open) $('sheet').close(); L = { kind: 'exam', node: 'u3-x', title: '', q: [${e}], i: 0, total: 14, solved: 5, right: 0, miss: 1, combo: 4, top: 4, phase: 'ask', ui: {} }; openPlayer()`]),
  ['t-verdict', `L.ui.picked = L.q[0].opts.findIndex(o => o !== L.q[0].id); answer(false)`], ['t-right', `L.phase = 'ask'; answer(true)`],
  ['match', `closePlayer(); startMatch(); matchPick(play.querySelector('[data-side=l]'))`],
  ['results', `results({ ok: true, xp: 23, lines: [['Урок пройден', 15], ['Ни одной ошибки', 5], ['12 верных подряд', 3]], won: { medals: ACHIEVEMENTS.slice(1, 2), level: 2 }, was: 21, title: T('Ни одной трещины', 'Not a single crack') })`]
];
const FAULTS = `(() => { const out = [], W = innerWidth, root = $('sheet').open ? $('sheet') : play.hidden ? $('app') : play;
  const wide = root === play ? play.scrollWidth - play.clientWidth : document.documentElement.scrollWidth - W; if (wide > 0) out.push('wide ' + wide);
  for (const b of root.querySelectorAll('button, a, input')) { const r = b.getBoundingClientRect(); if (!r.width) continue; if (Math.min(r.width, r.height) < 43.5) out.push('small ' + (b.dataset.a || b.id || b.className) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height)); if (r.left < -1 || r.right > W + 1) out.push('off ' + (b.dataset.a || b.id)); }
  for (const e of root.querySelectorAll('.label, .plate, h1, h2, h3, .brand, .combo, .opts button, .pairs button')) if (e.scrollWidth > e.clientWidth + 1 && e.clientWidth && !(e.matches('.brand,.combo') && getComputedStyle(e).display === 'inline')) out.push('clipped ' + e.className + ' ' + e.textContent.trim().slice(0, 24));
  if (root === play) { const over = play.scrollHeight - play.clientHeight; if (over > 0) out.push('scrolls ' + over); }
  return [...new Set(out)]; })()`;
(async () => {
  const b = await chromium.launch();
  await Promise.all(Object.entries(PHONES).filter(([n]) => !only.length || only.includes(n)).map(async ([name, [width, height]]) => {
    const c = await b.newContext({ locale: process.env.UI === 'en' ? 'en-US' : 'ru-RU', viewport: { width, height }, isMobile: true, hasTouch: true, reducedMotion: 'reduce' }), p = await c.newPage(), shots = [];
    p.on('pageerror', e => console.log(name, 'ERROR', e.message));
    await p.goto(url); await p.waitForFunction('typeof voiceIndex !== "undefined" && voiceIndex');
    for (const [s, code] of SCREENS) { await p.evaluate(`(() => { ${code} })()`); await p.waitForTimeout(350); const f = await p.evaluate(FAULTS); if (f.length) console.log(name.padEnd(7), s.padEnd(10), f.slice(0, 5).join(' | ')); shots.push([s, (await p.screenshot({ type: 'jpeg', quality: 80 })).toString('base64')]); }
    const w = width > height ? 390 : 240, per = width > height ? 4 : 7, sheet = await b.newPage({ viewport: { width: per * (w + 8), height: 400 } });
    await sheet.setContent(`<body style="margin:0;display:flex;flex-wrap:wrap;gap:8px;background:#888;font:12px sans-serif">${shots.map(([s, d]) => `<div style="width:${w}px">${s}<br><img width="${w}" src="data:image/jpeg;base64,${d}"></div>`).join('')}`);
    await sheet.screenshot({ path: `${dir}/phone-${name}.png`, fullPage: true });
  }));
  await b.close();
})();
