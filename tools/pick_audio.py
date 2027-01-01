"""Single words are hard for the voice, so each clip is rendered seven ways and a speech recogniser keeps the clearest one.
The choice is written to tools/voice.json, which make_audio.py follows; delete an entry there to have it chosen again.
Usage: pip install faster-whisper; node tools/build_course.js dump | python3 tools/pick_audio.py MODEL_DIR [VOICE] [PART OF]"""
import difflib, json, os, re, sys
import numpy as np, scipy.signal as ss
import make_audio as M, pyopenjtalk
from faster_whisper import WhisperModel
root, name = sys.argv[1], (sys.argv[2:] + ['jf_alpha'])[0]; part, of = (int(x) for x in (sys.argv[3:5] or (0, 1)))
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice.json'); out = path if of == 1 else f'{path}.{part}'
done = json.load(open(path)) if os.path.exists(path) else {}; new = {}
ear = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=2); voice = M.Voice(root, name)
sounds = lambda s: re.sub('[^ァ-ヶー]', '', pyopenjtalk.g2p(s, kana=True)) if s.strip() else ''
def heard(x):
    y = np.r_[np.zeros(4000), ss.resample_poly(x, 2, 3), np.zeros(8000)].astype(np.float32)
    return ''.join(z.text for z in ear.transcribe(y, language='ja', beam_size=3, without_timestamps=True)[0])
def score(clip, x):
    t = heard(x); a, b = sounds(clip['jp']), sounds(t); return (1. if t.strip(' 。？?!！') == clip['jp'].strip('。？') else difflib.SequenceMatcher(None, a, b, False).ratio()), t
clips = [c for u in json.load(sys.stdin) for c in u['clips']]
for c in [c for c in clips if c['id'] not in done][part::of]:
    best = None
    for rate, tail, style, *lead in ((.88, 8, 0), (.95, 7, 0), (.95, 8, 40), (1.05, 8, 0), (.85, 9, 80), (.9, 9, 0, 1), (.9, 9, 80, 1)):
        voice.setting = (rate, tail, style, *lead); s, t = score(c, M.trim(voice.say(c)))
        if best is None or s > best[0] + .01: best = (s, [rate, tail, style, *lead], t)
        if s > .99: break
    new[c['id']] = best[1]; print(f"{best[0]:.2f} {c['ro']:24} {best[2]}", flush=True)
    json.dump(new, open(out, 'w'))
if of == 1: json.dump({**done, **new}, open(path, 'w'), separators=(',', ':'))
