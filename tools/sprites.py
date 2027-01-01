"""Stepping stones, bowls, badges, the icon and the paper itself. Usage: sprites.py OUT"""
import sys, math, cv2, numpy as np
from sumi import Sheet, noise, rgb
import scenes as S
OUT = sys.argv[1]; GOLD, PALE, INK, CLAY = '#c0923e', '#efd38c', '#2c2e30', '#96492f'

def save(s, name, alpha=None, size=None, q=86):
    im = s.finish(.3); a = np.ones((s.h, s.w), np.float32) if alpha is None else np.clip(alpha, 0, 1); im = (np.dstack([im[..., ::-1], a]) * 255).astype(np.uint8)
    if alpha is None: im = im[..., :3]
    if size: im = cv2.resize(im, size, interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{OUT}/{name}', im, [cv2.IMWRITE_WEBP_QUALITY, q])
def seam(s, pts, w=7, clip=None):
    old = s.p.copy(); p = np.array(pts, float); s.brush(p, w, w * .7, '#7d5a22', .9, 0, cover=True, taper=.01); s.brush(p, w * .8, w * .55, GOLD, 1, 0, cover=True, taper=.01); s.brush(p - 1.2, w * .3, 1, PALE, .85, .4, cover=True, taper=.01)
    if clip is not None: c = clip[..., None]; s.p = old * (1 - c) + s.p * c
CRACK = [(38, 92), (84, 112), (104, 96), (140, 128), (172, 120), (222, 150)], [(104, 96), (116, 62), (110, 34)], [(140, 128), (132, 168), (150, 206)]

def node(state, seed):
    """A flat stepping stone: dry and pale, wet and ready, or mended with gold."""
    n = 260; s = Sheet(n, n, seed); t = np.linspace(0, 2 * np.pi, 80); r = 1 + .05 * np.sin(2 * t + 1) + .035 * np.sin(3 * t + 2.2) + .02 * np.sin(5 * t); m = s.poly(np.c_[130 + 104 * r * np.cos(t), 130 + 92 * r * np.sin(t)], 1.2, 3)
    base, shade = {'lock': ('#bdb7a9', '#8d887d'), 'now': ('#8f9596', '#3d464a'), 'done': ('#9a978d', '#50504c')}[state]
    s.cover(np.ones((n, n), np.float32), base); s.wash(m * np.clip(.1 + (s.x - 60) / 300 + (s.y - 60) / 240 + s.cloud * .8, 0, 1.2), shade, 1.1, .6); s.wash(np.clip(noise(n, n, 20, s.rng, 2) - .56, 0, 1) * 3, shade, .5, 0); s.cover(np.clip(noise(n, n, 13, s.rng, 2) - .66, 0, 1) * 4 * m, '#d3cdbb', .5)
    if state == 'now': s.cover(s.oval(98, 84, 52, 17, -.35, 12), '#dfe3e1', .55); s.cover(s.oval(90, 78, 24, 6, -.35, 3), '#eef0ec', .6)
    if state != 'done':
        for p in CRACK: s.brush(p, 3.4, 2, INK, .75 if state == 'now' else .45, .2, taper=.01)
    else:
        for p in CRACK: seam(s, p, 8, m)
    halo = np.exp(-(np.hypot((s.x - 134) / 112, (s.y - 146) / 98) ** 6)); a = np.maximum(m, halo * .32); shadow = (1 - m)[..., None]; s.p = s.p * (1 - shadow) + rgb('#1d2022') * shadow
    save(s, f'node-{state}.webp', a)
def jug(state, seed):
    n = 300; s = Sheet(n, n, seed); S.bowl(s, 150, 104, 112, gold=False, body={'lock': '#8b857a', 'now': '#4a4340', 'done': '#4a4340'}[state]); x, y, r = 150, 104, 112
    lines = [[(.18, .2), (.08, .36), (.2, .5), (.1, .80)], [(.08, .36), (-.2, .44), (-.42, .4), (-.72, .58)], [(.2, .5), (.46, .46), (.78, .50)], [(-.42, .4), (-.5, .2)]]
    for l in lines:
        p = np.array([x, y]) + np.array(l) * r
        if state == 'done': seam(s, p, 8)
        else: s.brush(p, 4, 2, '#16120f', 1.3, .1, taper=.01); s.brush(p + 1.6, 1.4, 1, '#b8ad9c', .7, .4, cover=True, taper=.01)
    u = np.linspace(0, np.pi, 30); body = np.maximum(s.poly(np.r_[[[x + r, y]], np.c_[x + r * np.cos(u) * (1 - .10 * np.sin(u) ** 6), y + r * .86 * np.sin(u) ** .62], [[x - r, y]]], 1, 3), s.oval(x, y, r + 1, r * .24, .02))
    a = np.maximum(body, s.poly([(x - r * .42, y + r * .8), (x + r * .42, y + r * .8), (x + r * .36, y + r * .97), (x - r * .36, y + r * .97)], 1, 2)); save(s, f'bowl-{state}.webp', a)

# ---------- Badges: a round of paper with one small picture ----------
def badge(name, seed, draw, tone='#b9b4a8'):
    n = 300; s = Sheet(n, n, seed, '#ded8ca'); s.wash(np.ones((n, n), np.float32), tone, .55, 0, .8); draw(s)
    t = np.linspace(-1.9, 4.05, 90); s.brush(np.c_[150 + 134 * np.cos(t), 150 + 134 * np.sin(t)], 15, 9, INK, 1, .45, taper=.06); save(s, f'badge-{name}.webp', s.oval(150, 150, 146, 146, 0, 1, 3), (220, 220))
def b_first(s): S.bowl(s, 150, 118, 76)
def b_pebbles(s):
    for x, y, a, b, c in ((150, 214, 72, 26, '#4f5352'), (144, 172, 52, 21, '#6b655c'), (155, 137, 36, 16, '#565c60'), (150, 109, 22, 12, '#7a5a4a')): m = s.oval(x, y, a, b, .03); s.cover(m, '#b3b0a4', 1); s.wash(m * np.clip(.3 + (s.x - x + a) / (2 * a) * .8, 0, 1.2), c, 1.2)
def b_branch(s): S.blossoms(s, S.bough(s, [(40, 220), (110, 190), (160, 130), (240, 90)], 15, twigs=7, reach=60), 10, 2)
def b_pine(s):
    s.brush([(120, 262), (132, 200), (168, 150), (150, 96)], 26, 11, '#4b4038', 1.2, .25)
    for x, y, r in ((98, 168, 50), (202, 138, 54), (142, 84, 56), (190, 196, 36)):
        for _ in range(7): s.wash(s.oval(x + s.rng.normal(0, r * .4), y + s.rng.normal(0, 6), r * .55, 12, 0, 2, 9), '#4c5644', .6, .2)
def b_lantern(s): s.wash(s.fade(120, 300), '#56604c', .5, 0); S.lantern(s, 150, 250, 176)
def b_moon(s):
    s.wash(np.ones((300, 300), np.float32), '#6d7088', .9, 0); s.cover(s.oval(165, 128, 58, 58), '#efe8d9', .97)
    for y, k in ((176, .8), (206, .9)): s.mist(y, 14, '#b9b6bd', k, 16)
    s.brush([(30, 250), (80, 190), (118, 120)], 4, 1.5, INK, 1.1, .1); s.brush([(118, 120), (146, 104), (172, 116)], 12, 2, '#cdbb92', .95, .5, cover=True)
def b_snow(s):
    s.wash(np.ones((300, 300), np.float32), '#7f8a95', .8, 0); at = S.bough(s, [(20, 150), (110, 165), (200, 140), (285, 160)], 18, twigs=7, reach=70); s.brush([(20, 139), (110, 154), (200, 129), (285, 150)], 15, 11, '#f0f0ec', .97, .25, cover=True); s.dots(s.rng.uniform(20, 280, (46, 2)), 4, '#f0f0ec', .9)
def b_enso(s): t = np.linspace(-2.2, 3.6, 70); s.brush(np.c_[150 + 72 * np.cos(t), 152 + 70 * np.sin(t)], 32, 15, INK, 1.2, .75, 22, taper=.05)
def b_birds(s):
    s.wash(s.ridge(250, [(90, 60, 80), (230, 40, 70)], 8), '#7a8488', .7)
    for x, y, r in ((70, 150, 15), (104, 126, 17), (140, 104, 19), (182, 118, 17), (222, 138, 15)): s.brush([(x - r, y - 6), (x - 5, y - 10), (x, y), (x + 6, y - 11), (x + r, y - 5)], 6, 3, INK, 1, .1)
def b_moss(s): s.wash(s.oval(150, 210, 110, 34, 0, 4, 12), '#5a6044', .9); S.boulder(s, 150, 212, 78, 104); s.wash(s.oval(118, 126, 42, 20, .3, 5, 14), '#5f6a3f', .8, .2)
def b_tea(s):
    S.bowl(s, 150, 142, 78, gold=False)
    for x in (128, 160): s.brush([(x, 112), (x - 10, 92), (x + 8, 72), (x - 2, 50)], 10, 4, '#f0ece0', .7, .5, cover=True)
def b_garden(s):
    d = np.minimum(np.hypot((s.x - 118) / 1.5, s.y - 128), np.hypot((s.x - 205) / 1.4, s.y - 206)); s.cover(np.ones((300, 300), np.float32), '#cfcabd', .9); s.p *= (1 + .11 * np.sin(np.where(d < 78, d / 2.6, s.y / 2.6)))[..., None]
    for x, y, rx, ry in ((118, 142, 32, 52), (162, 146, 16, 20), (205, 216, 24, 28)): S.boulder(s, x, y, rx, ry)
def b_petals(s):
    s.wash(np.ones((300, 300), np.float32), '#a99db0', .7, 0); S.blossoms(s, [(150, 128)] , 40, 1, ('#f0e0de',)); s.cover(s.fade(206, 226), '#7f7b92', .7)
    for x, y, a in ((88, 214, .2), (212, 196, 1.), (176, 236, .1), (120, 246, .3), (226, 244, 0)): s.cover(s.oval(x, y, 13, 6, a, .7, 2), '#f0dcdb', .97)
def b_fuji(s):
    m = s.poly([(20, 226), (92, 168), (128, 96), (172, 96), (208, 168), (280, 226)], 1, 4); s.wash(1 - s.fade(60, 220), '#d9b08f', .6, 0); s.cover(m, '#74849a', 1); s.cover(m * np.clip((132 + 12 * np.sin(s.x / 7) - s.y) / 3, 0, 1), '#efece4', 1); s.mist(226, 24, '#ded8ca', .95, 14)
BADGES = dict(first=b_first, pebbles=b_pebbles, branch=b_branch, pine=b_pine, lantern=b_lantern, moon=b_moon, snow=b_snow, enso=b_enso, birds=b_birds, moss=b_moss, tea=b_tea, garden=b_garden, petals=b_petals, fuji=b_fuji)

def icon():
    s = Sheet(512, 512, 77, '#5b6770'); s.wash(np.ones((512, 512), np.float32), '#38444e', .7, 0, .9); S.bowl(s, 256, 196, 150, body='#3b3533'); im = (s.finish(.2)[..., ::-1] * 255).astype(np.uint8)
    for n in (180, 192, 512): cv2.imwrite(f'{OUT}/icon-{n}.png', cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA))
def paper():
    """The sheet behind everything, tileable by mirroring, and the brush mark that buttons are cut from."""
    s = Sheet(420, 420, 5, '#d9d4c7'); im = (s.finish(.12)[..., ::-1] * 255).astype(np.uint8); im = np.vstack([np.hstack([im, im[:, ::-1]]), np.hstack([im[::-1], im[::-1, ::-1]])]); cv2.imwrite(f'{OUT}/paper.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 62])
    s = Sheet(420, 110, 8); m = s.brush([(10, 57), (140, 54), (280, 57), (410, 54)], 92, 88, INK, 1, .16, 46, taper=.02); m = np.maximum(m, cv2.GaussianBlur(s.poly([(26, 18), (392, 16), (398, 92), (22, 94)], 1, 5), (0, 0), 1))
    cv2.imwrite(f'{OUT}/swatch.webp', np.dstack([np.zeros((110, 420, 3), np.uint8), (np.clip(m, 0, 1) * 255).astype(np.uint8)]), [cv2.IMWRITE_WEBP_QUALITY, 80])
if __name__ == '__main__':
    for i, st in enumerate(('lock', 'now', 'done')): node(st, 3); jug(st, 9)
    for i, (n, f) in enumerate(BADGES.items()): badge(n, 20 + i, f)
    icon(); paper()
