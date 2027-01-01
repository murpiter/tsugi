// Small drawn pieces: interface icons, the crack that runs through everything, and the bowl that is mended over the day.
const icon = d => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.700" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const ICON = {
  path: icon('<ellipse cx="8" cy="5" rx="3.500" ry="2"/><ellipse cx="15.500" cy="11.500" rx="4.300" ry="2.400"/><ellipse cx="8.500" cy="18.500" rx="5.500" ry="3"/>'),
  words: icon('<path d="M12 6.500C10 5 6.500 4.500 3 5v13.500c3.500-.5 7 0 9 1.500 2-1.500 5.500-2 9-1.500V5c-3.500-.5-7 0-9 1.500Zm0 0V20"/>'),
  awards: icon('<path d="M18.500 6.500A8.600 8.600 0 1 0 20.500 13"/>'),
  sound: icon('<path d="M4 9.500v5h3.500L12 18.500v-13L7.500 9.500Z"/><path d="M15.500 9a4.200 4.200 0 0 1 0 6M18 6.500a8 8 0 0 1 0 11"/>'),
  close: icon('<path d="M6 6l12 12M18 6 6 18"/>'),
  lock: icon('<path d="M5 12h14"/>'),
  tip: icon('<path d="M12 11v6M12 7.300v.1"/><circle cx="12" cy="12" r="9"/>'),
  day: icon('<path d="M9 4h6M12 2v2M7.500 7h9l1.500 3v5l-1.500 3h-9L6 15v-5ZM12 18v3.500M10 21.500h4"/>'),
  seam: icon('<path d="m3 8 5 3 3-4 4 7 6 1M11 7l-1-4M15 14l-2 7"/>')
};
// A crack across a strip: always the same for the same seed.
function crack(seed, n, w, h) {
  let x = seed * 9301 + 49297; const next = () => (x = (x * 9301 + 49297) % 233280) / 233280;
  return Array.from({ length: n + 1 }, (_, i) => `${i ? 'L' : 'M'}${(w * (i + (i && i < n ? next() * .7 - .35 : 0)) / n).toFixed(1)} ${(h * (.5 + (next() - .5) * .8)).toFixed(1)}`).join('');
}
const seamBar = (share, label) => { const d = crack(7, 15, 300, 22); return `<svg class="seam" viewBox="0 0 300 22" preserveAspectRatio="none" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(share * 100)}" aria-label="${label}"><path d="${d}"/><path class="gold" d="${d}" pathLength="100" stroke-dasharray="${(share * 100).toFixed(1)} 200"/></svg>`; };
// The painted bowl twice, cracked and mended; the mended one shows as far as today's points reach.
const bowl = (share, from = share) => { const cut = v => `${((1 - Math.min(1, Math.max(0, v))) * 76 + 12 * (v < 1)).toFixed(1)}%`; return `<span class="bowl" role="img" aria-label="${T('Чаша на сегодня починена на', "Today's bowl is mended to")} ${Math.min(100, Math.round(share * 100))}%"><img src="img/bowl-now.webp" alt="" width="300" height="300"><img class="mended" src="img/bowl-done.webp" alt="" width="300" height="300" style="--to:${cut(share)};--from:${cut(from)}"></span>`; };
