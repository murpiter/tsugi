// Japanese speech from pre-rendered sprites, plus small synthesised effects.
let ctx = null, voiceIndex = null, playing = null;
const sprites = {}; // number -> Promise<AudioBuffer>
let onVoice = () => {};
function audio() {
  if (!ctx) { ctx = new AudioContext(); try { navigator.audioSession.type = 'playback'; } catch { /* only Safari: speak even with the silent switch on */ } }
  if (ctx.state !== 'running') ctx.resume().catch(() => {}); // iPhones also use "interrupted" after a call
  return ctx;
}
// Phones allow sound only from a touch, and only if the context wakes inside it.
document.addEventListener('click', () => { if (S.set.voice || S.set.sound) try { audio(); } catch { /* no audio here */ } }, true);
document.addEventListener('visibilitychange', () => { if (document.hidden) try { playing?.stop(); } catch { /* already ended */ } });

fetch('audio/ja.json').then(r => r.ok ? r.json() : null).then(v => { voiceIndex = v; onVoice(); }).catch(() => {});

const hasClip = key => !!voiceIndex?.[key];
const canSpeak = () => S.set.voice && !!voiceIndex && 'AudioContext' in window;
const KEEP = 5; // decoded sprites are large, so only the latest few stay in memory
const recent = [];
function loadSprite(n) {
  recent.splice(0, recent.length, ...recent.filter(x => x !== n), n);
  while (recent.length > KEEP) delete sprites[recent.shift()];
  return sprites[n] ||= fetch(`audio/ja-${n}.mp3`).then(r => { if (!r.ok) throw new Error('voice'); return r.arrayBuffer(); }).then(b => audio().decodeAudioData(b)).catch(e => { delete sprites[n]; throw e; });
}
const warmUp = keys => { if (canSpeak()) for (const n of new Set(keys.map(k => voiceIndex[k]?.[0]))) if (n !== undefined) loadSprite(n).catch(() => {}); };

let wanted = 0; // only the latest request may start
async function speak(key, slow = false) {
  if (!canSpeak() || !hasClip(key)) return;
  const turn = ++wanted, [n, at, len] = voiceIndex[key];
  try {
    const buffer = await loadSprite(n);
    if (turn !== wanted) return;
    try { playing?.stop(); } catch { /* already ended */ }
    const c = audio(), src = c.createBufferSource(), g = c.createGain();
    src.buffer = buffer; src.playbackRate.value = slow ? .72 : 1; g.gain.value = 1.1;
    src.connect(g).connect(c.destination); src.start(0, Math.max(0, at - .02), len + .1); playing = src;
  } catch { /* offline or blocked: the text stays on screen */ }
}
function tone(notes, type = 'triangle', gain = .1) {
  if (!S.set.sound) return;
  try {
    const c = audio();
    notes.forEach(([freq, at, len]) => {
      const o = c.createOscillator(), g = c.createGain(), t = c.currentTime + at;
      o.type = type; o.frequency.value = freq;
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(gain, t + .015); g.gain.exponentialRampToValueAtTime(.0008, t + len);
      o.connect(g).connect(c.destination); o.start(t); o.stop(t + len + .02);
    });
  } catch { /* no audio output */ }
}
// Notes of an old pentatonic koto tuning: D, E flat, G, A, B flat.
const KOTO = [293.7, 311.1, 392, 440, 466.2, 587.3, 622.3, 784, 880, 932.3];
const sfx = {
  ok: combo => { const f = KOTO[Math.min(combo, 9)]; tone([[f, 0, .7], [f * 2, .004, .3]], 'triangle', .06); },
  bad: () => tone([[147, 0, .35], [139, .02, .4]], 'sine', .11),
  tap: () => tone([[880, 0, .04]], 'sine', .025),
  win: () => tone([[293.7, 0, 1.6], [440, .18, 1.5], [466.2, .36, 1.4], [587.3, .62, 1.6], [880, 1.05, 2.2]], 'triangle', .07)
};
