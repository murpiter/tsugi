"""Renders every word and sentence with a free Japanese voice into MP3 sprites, unit by unit.

Voice: Kokoro-82M (Apache 2.0). The model guesses Japanese pitch accent, and often guesses wrong, so this script does not
leave it to chance: the accent of each phrase comes from Open JTalk's dictionary, or from ACCENT below, and the pitch curve
is redrawn inside the model before the sound is made.

Usage: pip install torch kokoro misaki pyopenjtalk fugashi jaconv mojimoji soundfile (on Python 3.13 add kokoro and misaki with --no-deps)
       node tools/build_course.js dump | python3 tools/make_audio.py MODEL_DIR site/audio [VOICE]
MODEL_DIR holds config.json, kokoro-v1_0.pth and VOICE.pt from https://huggingface.co/hexgrad/Kokoro-82M"""
import json, math, os, re, subprocess, sys, tempfile, types, importlib.util
import numpy as np, soundfile as sf, torch, pyopenjtalk

# Only the model and the kana table are needed, not the packages around them, which pull in English tools.
def bare(name):
    m = types.ModuleType(name); m.__path__ = list(importlib.util.find_spec(name).submodule_search_locations); sys.modules[name] = m
bare('kokoro'); bare('misaki')
from kokoro.model import KModel
from misaki.cutlet import HEPBURN
from loguru import logger; logger.remove()

SR, FRAME, GAP, LIMIT = 24000, 600, .22, 45
# Accent phrases checked by hand, where the dictionary reads or groups the words differently: (kana, accented mora, 0 = flat).
ACCENT = {
    'sayonara': [('さよーなら', 4)], 'onegaishimasu': [('おねがいします', 6)], 'hajimemashite': [('はじめまして', 4)],
    'oyasuminasai': [('おやすみなさい', 6)], 'okaerinasai': [('おかえりなさい', 6)], 'nihon': [('にほん', 2)], 'nihonjin': [('にほんじん', 4)],
    'osake': [('おさけ', 0)], 'ofuro': [('おふろ', 2)], 'shizuka': [('しずか', 1)], 'san': [('さん', 0)],
    'u1-s3': [('おなまえわ', 0), '？'], 'u1-s5': [('こんにちわ', 0), '、', ('はじめまして', 4), '。'],
    'u2-s2': [('これわ', 0), ('なんですか', 1), '？'], 'u2-s5': [('せんせーわ', 3), ('にほんじんです', 4), '。'],
    'u4-s4': [('おふろわ', 2), ('ありますか', 3), '？'], 'u4-s5': [('かぞくわ', 1), ('にほんに', 2), ('います', 2), '。'],
    'iie': [('いーえ', 3)], 'u5-s4': [('まちえ', 2), ('いきますか', 3), '？'],
    'u7-s5': [('ゆきが', 2), ('ふります', 3), '。'],
}
kata = lambda s: ''.join(chr(ord(c) + 96) if 0x3041 <= ord(c) <= 0x3096 else c for c in s)
hira = lambda s: ''.join(chr(ord(c) - 96) if 0x30a1 <= ord(c) <= 0x30f6 else c for c in s)
PUNCT = {'。': '.', '、': ',', '？': '?', '！': '!'}

def moras(kana):
    out = []
    for c in kata(kana):
        if c in 'ャュョァィゥェォ' and out: out[-1] += c
        else: out.append(c)
    return out
def sound(m, following):
    if m == 'ー': return 'ː'
    if m == 'ッ': return 'ʔ'
    if m != 'ン': return HEPBURN[hira(m)]
    nxt = HEPBURN[hira(following)][0] if following and following not in 'ーッン' else ''   # the syllabic n takes the place of what follows
    return 'm' if nxt in tuple('mbp') else 'ŋ' if nxt in tuple('kɡ') else 'ɲ' if nxt in tuple('ɲʨʥ') else 'n' if nxt in tuple('ntdɾzʣ') else 'ɴ'
def phrases(clip):
    if clip['id'] in ACCENT: return ACCENT[clip['id']]
    out = []
    for w in pyopenjtalk.run_frontend(clip['jp']):
        pron = w['pron'].replace('’', '')
        if not w['mora_size']:
            if w['string'] in PUNCT: out.append(w['string'])
        elif w['chain_flag'] == 1 and out and isinstance(out[-1], tuple): out[-1] = (out[-1][0] + hira(pron), out[-1][1])
        else: out.append((hira(pron), w['acc']))
    flat = lambda s: re.sub('[ー|^ 。、？！]', '', re.sub('(?<=[おこそとのほもよろごぞどぼぽょ])う|(?<=[えけせてねへめれげぜでべ])い|(?<=お)お|(?<=か)あ|(?<=と)お|(?<=おに)い|(?<=ね)え|(?<=[^に]い)い|(?<=ち)い|(?<=ゅ)う', '', hira(s).replace('を', 'お')))
    got, want = flat(''.join(p[0] for p in out if isinstance(p, tuple))), flat(clip['kana'])
    assert got == want, f"{clip['id']}: the dictionary reads {got}, the course says {want}. Add it to ACCENT."
    return out

def tokens(parts):
    """Phonemes, and for each one the pitch of its mora: 1 high, 0 low, None for pauses. A later phrase starts a little lower."""
    ph, pitch, drop = '', [], 0.
    for p in parts:
        if isinstance(p, str):
            ph += PUNCT[p]; pitch.append(None); drop = 0. if p == '。' else drop
            continue
        if ph and ph[-1] != ' ' : ph += ' '; pitch.append(None)
        kana, acc = p; ms = moras(kana)
        for i, m in enumerate(ms, 1):
            high = (i == 1) if acc == 1 else (i > 1 and (acc == 0 or i <= acc))
            if i == 1 and acc != 1 and len(ms) > 1 and ms[1] in 'ーン': high = .6     # a long first syllable starts higher
            s = sound(m, ms[i] if i < len(ms) else '')
            ph += s; pitch += [(high * (1. if acc else .86), drop - .012 * i)] * len(s)
        if acc: drop -= .10
    return ph, pitch

class Voice:
    def __init__(s, root, name):
        s.m = KModel(repo_id='hexgrad/Kokoro-82M', config=f'{root}/config.json', model=f'{root}/kokoro-v1_0.pth').eval()
        s.setting = (.95, 7, 0); s.style = torch.load(f'{root}/{name}.pt', weights_only=True)
    @torch.no_grad()
    def say(s, clip, redraw=True):
        """The clip is spoken twice and the second take is cut out: the model is unsure of itself in the first half second."""
        rate, tail, style, s.lead = (*s.setting, 0)[:4]; parts = phrases(clip); question = parts[-1] == '？'
        if not isinstance(parts[-1], str): parts = parts + ['。']
        ph, pitch = tokens(parts); lead, lp = tokens([('これわ', 0), *parts[:-1], ('です', 1), '。']) if s.lead else (ph, pitch)   # some short words come out clearer after a whole sentence
        first = len(lead) + 1; ph, pitch = lead + ' ' + ph, lp + [None] + pitch
        m, ids = s.m, [s.m.vocab[c] for c in ph]; ids = torch.LongTensor([[0, *ids, 0]])
        ref = s.style[min(len(ph) + 20 + style, len(s.style) - 1)]; st = ref[:, 128:]
        n = torch.LongTensor([ids.shape[1]]); mask = torch.zeros(1, ids.shape[1], dtype=torch.bool)
        d_en = m.bert_encoder(m.bert(ids, attention_mask=(~mask).int())).transpose(-1, -2)
        d = m.predictor.text_encoder(d_en, st, n, mask); x, _ = m.predictor.lstm(d)
        dur = torch.round(torch.sigmoid(m.predictor.duration_proj(x)).sum(-1) / rate).clamp(min=1).long().squeeze()
        for v in (first - 2, len(ph) - 1): dur[v] = min(int(dur[v]), tail)   # the model drags the last vowel
        al = torch.zeros(ids.shape[1], int(dur.sum())); al[torch.repeat_interleave(torch.arange(len(dur)), dur), torch.arange(int(dur.sum()))] = 1
        al = al[None]; f0, energy = m.predictor.F0Ntrain(d.transpose(-1, -2) @ al, st)
        if redraw: f0 = s.curve(f0, dur, [None] + pitch + [None], question)
        audio = m.decoder(m.text_encoder(ids, n, mask) @ al, f0, energy, ref[:, :128]).squeeze().numpy()
        ends = np.cumsum(dur.numpy()) * FRAME
        return audio[max(0, int(ends[first] - .05 * SR)):]
    def curve(s, f0, dur, pitch, question):
        """Keeps the model's voicing and small ripples, and replaces the melody."""
        f = f0[0].numpy(); voiced = f > 60; base = np.median(f[voiced]); steps = np.repeat(np.arange(len(pitch)), dur.numpy() * 2)
        t = np.array([np.nan if pitch[k] is None else pitch[k][0] * .30 + pitch[k][1] - .13 for k in steps])
        known = np.flatnonzero(~np.isnan(t)); t = np.interp(np.arange(len(t)), known, t[known])
        if question:   # the last mora rises
            last = np.flatnonzero(voiced & (np.arange(len(f)) <= known[-1]))[-1] - 4; span = 16; t[last - span:last + 1] = np.maximum(t[last - span:last + 1], np.linspace(t[last - span], .24, span + 1)); t[last:] = t[last]
        k = np.exp(-.5 * (np.arange(-9, 10) / 2.6) ** 2); k /= k.sum()
        t = np.convolve(np.pad(t, 9, 'edge'), k, 'valid')
        logf = np.log(np.maximum(f, 60) / base); slow = np.convolve(np.pad(logf, 9, 'edge'), np.ones(19) / 19, 'valid')
        new = base * np.exp(t + np.clip(logf - slow, -.05, .05) * .5)
        return torch.tensor(np.where(voiced, new, f), dtype=f0.dtype)[None]

def trim(x):
    loud = np.flatnonzero(np.convolve(np.abs(x), np.ones(240) / 240, 'same') > .004 * max(.2, np.abs(x).max()) / .5)
    x = x[max(0, loud[0] - 1500): loud[-1] + 1400].copy(); x *= .80 / max(.05, np.abs(x).max())
    n = 480; x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x.astype(np.float32)

if __name__ == '__main__':
    root, out, name = sys.argv[1], sys.argv[2], (sys.argv[3:] + ['jf_alpha'])[0]
    units = json.load(sys.stdin); voice = Voice(root, name); index, sprites, cur, pos = {}, [], [], 0.
    chosen = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice.json')))   # see pick_audio.py
    def flush():
        global cur, pos
        if cur: sprites.append(cur)
        cur, pos = [], 0.
    for u in units:
        flush()
        for c in u['clips']:
            voice.setting = chosen.get(c['id'], (.95, 7, 0)); x = trim(voice.say(c)); index[c['id']] = [len(sprites), round(pos, 3), round(len(x) / SR, 3)]
            cur.append(x); pos += len(x) / SR + GAP
            if pos > LIMIT: flush()
    flush()
    for f in os.listdir(out):
        if f.endswith('.mp3'): os.remove(f'{out}/{f}')
    for n, parts in enumerate(sprites):
        buf = np.concatenate([np.r_[x, np.zeros(int(GAP * SR), np.float32)] for x in parts])
        with tempfile.NamedTemporaryFile(suffix='.wav') as t:
            sf.write(t.name, buf, SR); subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', t.name, '-ac', '1', '-b:a', '56k', f'{out}/ja-{n}.mp3'])
    json.dump(index, open(out + '/ja.json', 'w'), separators=(',', ':')); print(len(index), 'clips', len(sprites), 'sprites', round(sum(v[2] for v in index.values())), 'seconds')
