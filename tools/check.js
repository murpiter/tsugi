// Plays every lesson and quiz in a real browser and reports errors. Usage: check.js URL SHOTS_DIR [shots|play] [PART OF]   (play splits the path into OF parts)
const { chromium } = require('playwright');
const [url, dir, what, part = 0, of = 1] = process.argv.slice(2);
const solve = `(() => { const e = L.q[L.i], click = s => play.querySelector(s).click();
  if (L.kind === 'match') { const k = L.groups.findIndex(g => g.gone.length < g.ids.length); if (k < 0) return endMatch(); const g = L.groups[k], id = g.ids.find(x => !g.gone.includes(x)), other = g.ids.find(x => x !== id && !g.gone.includes(x)); if (other && Math.random() < .1) { click('#group-' + k + ' [data-side="l"][data-id="' + id + '"]'); click('#group-' + k + ' [data-side="r"][data-id="' + other + '"]'); } click('#group-' + k + ' [data-side="l"][data-id="' + id + '"]'); return click('#group-' + k + ' [data-side="r"][data-id="' + id + '"]'); }
  if (L.phase === 'done' || isIntro(e)) return onAction('next', play);
  if (e.opts) return window.missRate && Math.random() < window.missRate ? onAction('skip', play) : click('.opts [data-i="' + e.opts.indexOf(e.t === 'phrase' ? e.s : e.id) + '"]');
  for (const id of e.ids) { click('[data-side="l"][data-id="' + id + '"]'); click('[data-side="r"][data-id="' + id + '"]'); } })()`;
(async () => {
  const b = await chromium.launch(), errors = [];
  const open = async o => { const c = await b.newContext({ locale: process.env.UI === 'en' ? 'en-US' : 'ru-RU', ...o }), p = await c.newPage(); p.on('pageerror', e => errors.push(e.stack)); p.on('console', m => m.type() === 'error' && errors.push(m.text() + ' ' + (m.location().url || ''))); await p.goto(url); await p.waitForFunction('typeof voiceIndex !== "undefined" && voiceIndex'); return p; };
  if (what === 'play') {
    const p = await open({ viewport: { width: 390, height: 800 } });
    const r = await p.evaluate(`(() => { window.missRate = .12; const log = {}, wide = [];
      const run = (kind, node) => { kind === 'match' ? startMatch() : start(kind, node); let n = 0; while (L && n++ < (kind === 'match' ? 2500 : 400)) { const e = L.q[L.i] || { t: 'match' }; if (!isIntro(e)) log[e.t + (e.mode ? ':' + e.mode : '')] = (log[e.t + (e.mode ? ':' + e.mode : '')] || 0) + 1;
          if (play.scrollWidth > innerWidth) wide.push(e.t + ' ' + (e.id || e.s));
          if (/[\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]/.test(play.textContent)) wide.push('script ' + JSON.stringify(e));
          if (e.opts) { const seen = [...play.querySelectorAll('.opts button')].map(b => b.textContent.trim()); if (new Set(seen).size < 4) wide.push('same face ' + JSON.stringify(e)); }
          if (e.opts && (e.opts.length < 4 || new Set(e.opts).size !== e.opts.length)) wide.push('options ' + JSON.stringify(e)); ${solve} }
        if (L) wide.push('stuck ' + kind + ' ' + (node && node.id)); if (!play.querySelector('.results')) wide.push('no results'); closePlayer(); };
      const until = (kind, node) => { for (let k = 0; k < 12 && !S.done[node.id]; k++) { window.missRate = kind === 'exam' ? .05 : .12; run(kind, node); } if (!S.done[node.id]) wide.push('never passed ' + node.id); };
      const a = Math.floor(NODES.length * ${part} / ${of}), b = Math.floor(NODES.length * (${+part + 1}) / ${of}); if (a) { NODES.slice(0, a).forEach(n => { S.done[n.id] = 1; }); }
      for (const n of NODES.slice(a, b)) until(n.kind, n);
      run('review'); const met = known().length; S.set.voice = false; run('match'); S.set.voice = true; /* muted: no person taps thousands of words a second. One step per word and one to finish */ log.match === met + 1 || wide.push('match ' + log.match + ' of ' + met); run('lesson', NODES[5]);
      return { log, wide: [...new Set(wide)], xp: totalXp(), level: level(), words: known().length, medals: Object.keys(S.ach), saved: !!localStorage.getItem(KEY) }; })()`);
    console.log(JSON.stringify(r, null, 1));
    const q = await p.evaluate(`speak(NODES[Math.floor(NODES.length * (${part} + .5) / ${of})].words[0]).then(() => !!playing && playing.buffer.duration)`); console.log('sprite seconds', q);
  } else {
    const jobs = [['m', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }], ['d', { viewport: { width: 1280, height: 850 } }]];
    await Promise.all(jobs.map(async ([k, o]) => { const p = await open(o), shot = n => p.waitForTimeout(500).then(() => p.screenshot({ path: `${dir}/${k}-${n}.png` }));
      await shot('start');
      await p.evaluate(`NODES.slice(0, 9).forEach(n => { S.done[n.id] = 1; n.words.forEach(w => mark(w, true)); }); S.days[dayKey()] = { xp: 21, perfect: 2 }; S.days[shiftDay(dayKey(), -1)] = { xp: 44 }; S.best.streak = 2; save(); ['first', 'pebbles', 'enso', 'tea', 'birds'].forEach(a => S.ach[a] = 1); render(); toCurrent()`); await shot('path');
      for (let n = 1; n < 9; n++) { await p.evaluate(`document.getElementById('unit-${n}').scrollIntoView()`); await shot('unit' + n); }
      for (const t of ['words', 'awards']) { await p.evaluate(`location.hash = '${t}'`); await shot(t); }
      await p.evaluate(`document.querySelector('.badges').scrollIntoView()`); await shot('badges');
      await p.evaluate(`onAction('tip', { dataset: { u: 6 } })`); await shot('sheet'); await p.evaluate(`$('sheet').close()`);
      const over = await p.evaluate(`['path', 'words', 'awards'].map(t => { tab = t; render(); return t + ':' + (document.documentElement.scrollWidth - innerWidth); })`); console.log(k, over.join(' '));
    }));
  }
  console.log('errors:', [...new Set(errors)].slice(0, 8)); await b.close();
})();
