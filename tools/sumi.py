"""A small ink painter: washes sink into old paper, edges bleed, dry brushes split into hairs."""
import math, cv2, numpy as np

def rgb(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255

def noise(h, w, cell, rng, octaves=3, stretch=1.):
    out, amp, tot = np.zeros((h, w), np.float32), 1., 0.
    for o in range(octaves):
        c = max(2., cell / 2 ** o); g = rng.random((int(h / c) + 4, int(w / (c * stretch)) + 4)).astype(np.float32)
        out += amp * cv2.resize(g, None, fx=c * stretch, fy=c, interpolation=cv2.INTER_CUBIC)[:h, :w]; tot += amp; amp *= .5
    return out / tot

class Sheet:
    """Water colours multiply (the sheet keeps optical density); gouache, snow and mist cover."""
    def __init__(s, w, h, seed=1, paper='#d8d2c4'):
        s.w, s.h, s.rng = w, h, np.random.default_rng(seed); s.p = np.empty((h, w, 3), np.float32); s.p[:] = rgb(paper)
        s.y, s.x = np.mgrid[0:h, 0:w].astype(np.float32); s.n1, s.n2 = noise(h, w, 26, s.rng) - .5, noise(h, w, 26, s.rng) - .5
        s.grain = noise(h, w, 5, s.rng, 2) - .5; s.cloud = noise(h, w, 170, s.rng) - .5
    # Shapes
    def warp(s, m, amount):
        return cv2.remap(m, s.x + s.n1 * amount * 2, s.y + s.n2 * amount * 2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) if amount else m
    def poly(s, pts, soft=1., rough=3.):
        m = np.zeros((s.h, s.w), np.uint8); cv2.fillPoly(m, [np.round(np.array(pts, np.float64) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
        m = s.warp(m.astype(np.float32) / 255, rough); return cv2.GaussianBlur(m, (0, 0), soft) if soft > .3 else m
    def oval(s, x, y, rx, ry, rot=0., soft=1., rough=3.):
        t = np.linspace(0, 2 * np.pi, 72); c, d = math.cos(rot), math.sin(rot); a, b = rx * np.cos(t), ry * np.sin(t)
        return s.poly(np.c_[x + a * c - b * d, y + a * d + b * c], soft, rough)
    def ridge(s, base, peaks, rough=14, cell=120, to=None, soft=1.):
        """Mountain silhouette from [(x, height, width)] with uneven slopes."""
        xs = np.arange(-20, s.w + 21, 4); n = noise(4, len(xs), cell / 4, s.rng, 4)[1] - .5; h = np.zeros(len(xs))
        for px, ph, pw in peaks: h = np.maximum(h, ph * np.exp(-np.abs((xs - px) / pw) ** 1.35))
        top = base - h - n * rough * 2; bottom = to or s.h + 20
        return s.poly(np.r_[np.c_[xs, top], [[s.w + 30, bottom], [-30, bottom]]], soft, 2)
    def fade(s, y0, y1): return np.clip((s.y - y0) / (y1 - y0), 0, 1)   # 0 above y0, 1 below y1
    # Paint
    def wash(s, m, col, k=1., edge=.35, bloom=.35):
        d = -np.log(np.clip(rgb(col), .02, 1)); rim = np.clip(m - cv2.GaussianBlur(m, (0, 0), 7), 0, 1) * 2 if edge else 0
        a = m * k * (1 + s.cloud * bloom * 2 + s.grain * .22) + rim * edge * k; s.p *= np.exp(-np.clip(a, 0, 4)[..., None] * d)
    def cover(s, m, col, k=1.): a = np.clip(m * k, 0, 1)[..., None]; s.p = s.p * (1 - a) + rgb(col) * (1 + s.grain[..., None] * .07) * a
    def mist(s, y, half, col='#d8d2c4', k=.9, ragged=70):
        v = s.y + (noise(s.h, s.w, 150, s.rng, 3, 2.6) - .5) * ragged * 2; s.cover(np.exp(-((v - y) / half) ** 2), col, k)
    def brush(s, pts, w0, w1, col, k=1., dry=.35, hairs=None, cover=False, taper=.12):
        """One loaded stroke along a curve: every hair runs out of ink in its own place."""
        p = np.array(pts, np.float64); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = max(6, int(d[-1] / 5)); t = np.linspace(0, 1, n)
        q = np.c_[np.interp(t * d[-1], d, p[:, 0]), np.interp(t * d[-1], d, p[:, 1])]
        if n > 12: pad = np.pad(q, ((3, 3), (0, 0)), 'edge'); q = np.stack([np.convolve(pad[:, i], np.ones(7) / 7, 'valid') for i in (0, 1)], 1)
        g = np.gradient(q, axis=0); g /= np.maximum(np.hypot(g[:, 0], g[:, 1]), 1e-6)[:, None]; nor = np.c_[-g[:, 1], g[:, 0]]
        wid = (w0 + (w1 - w0) * t) * np.clip(t / max(taper, 1e-3) + .35, 0, 1) * np.clip((1 - t) / max(taper, 1e-3) + .25, 0, 1)
        m = np.zeros((s.h, s.w), np.uint8); hairs = hairs or max(3, int(max(w0, w1) / 1.5)); thick = max(1, int(round(max(w0, w1) / hairs * 1.9)))
        for j in range(hairs):
            o = (j / max(1, hairs - 1) - .5); line = np.round((q + nor * (wid * o)[:, None] + s.rng.normal(0, .25, 2)) * 8).astype(np.int32)
            ink = np.cumsum(s.rng.normal(0, .12, n)); ink = ink - ink.mean() + .62 - t * s.rng.uniform(0, dry * 1.5) - dry * .35 * s.rng.random()
            on = ink > (.08 if dry else -9); run = None
            for i in range(n + 1):
                if i < n and on[i]: run = i if run is None else run
                elif run is not None:
                    if i - run > 1: cv2.polylines(m, [line[run:i]], False, 255, thick, cv2.LINE_AA, 3)
                    run = None
        m = cv2.GaussianBlur(s.warp(m.astype(np.float32) / 255, 1.2), (0, 0), .7); s.cover(m, col, k) if cover else s.wash(m, col, k, 0)
        return m
    def dots(s, pts, r, col, k=1., cover=True, squash=1.):
        m = np.zeros((s.h, s.w), np.uint8)
        for x, y in pts:
            q = r * s.rng.uniform(.6, 1.3); cv2.ellipse(m, (int(x * 8), int(y * 8)), (int(q * 8), int(q * squash * 8)), float(s.rng.uniform(0, 180)), 0, 360, int(s.rng.integers(150, 256)), -1, cv2.LINE_AA, 3)
        m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), .6); s.cover(m, col, k) if cover else s.wash(m, col, k, 0)
    def reflect(s, y, depth, k=.6, ripple=5., col='#8d979a'):
        """Mirrors what stands above line y, torn by ripples and fading with depth."""
        yy = np.clip(2 * y - s.y, 0, s.h - 1); far = np.clip((s.y - y) / depth, 0, 1); r = (noise(s.h, s.w, 9, s.rng, 2, 7) - .5) * ripple * (2 + far * 9)
        img = cv2.GaussianBlur(cv2.remap(s.p, s.x + r, np.clip(yy + r * .8, 0, s.h - 1).astype(np.float32), cv2.INTER_LINEAR), (0, 0), 1.4)
        a = (s.y > y)[..., None] * (k * (1 - far) ** 1.1)[..., None]; s.p = s.p * (1 - a) + (img * .9 + rgb(col) * .1) * a
    def finish(s, age=1.):
        """Paper fibres, foxing and a soft worn border."""
        out = s.p.copy(); fib = np.zeros((s.h, s.w), np.uint8)
        for _ in range(int(s.w * s.h / 5200)):
            x, y, a, l = s.rng.uniform(0, s.w), s.rng.uniform(0, s.h), s.rng.normal(0, .9), s.rng.uniform(8, 34); b = a + s.rng.normal(0, .6)
            cv2.polylines(fib, [np.array([[x, y], [x + l * math.cos(a), y + l * math.sin(a)], [x + l * (math.cos(a) + math.cos(b)), y + l * (math.sin(a) + math.sin(b))]], np.int32)], False, int(s.rng.integers(50, 190)), 1, cv2.LINE_AA)
        f = fib.astype(np.float32) / 255; laid = noise(s.h, s.w, 3, s.rng, 1) - .5
        out *= 1 + (laid * .045 + s.grain * .05 + s.cloud * .07 * age)[..., None]; out = out * (1 - .07 * f[..., None]) + .035 * f[..., None]
        spots = np.clip(noise(s.h, s.w, 60, s.rng, 2) - .74, 0, 1) * 1.2 * age; out *= 1 - spots[..., None] * np.array([.12, .3, .5], np.float32)
        return np.clip(out, 0, 1)
    def save(s, path, q=80, size=None, age=1.):
        im = (s.finish(age)[..., ::-1] * 255).astype(np.uint8)
        if size: im = cv2.resize(im, size, interpolation=cv2.INTER_AREA)
        cv2.imwrite(path, im, [cv2.IMWRITE_WEBP_QUALITY, q] if path.endswith('webp') else [cv2.IMWRITE_JPEG_QUALITY, q + 6])
