"""The landscapes of level 1: the year turns from the last snow to falling blossom. Usage: scenes.py OUT [name ...]
On a phone only the middle 550 pixels of 840 are seen, and the stepping stones lie over the lower two thirds."""
import sys, math, numpy as np
from sumi import Sheet, noise
W, H = 840, 1180
INK, WET = '#2c2e30', '#4a5054'

def pine(s, x, y, h, col=INK, k=1.):
    """A distant conifer: a trunk and short drooping strokes."""
    s.brush([(x, y), (x + s.rng.normal(0, 2), y - h)], h * .045 + 1, 1, col, k, .1)
    for t in np.linspace(.18, .97, max(5, int(h / 9))):
        r = h * .22 * (1 - t) ** .8 + 2
        for d in (-1, 1): s.brush([(x, y - h * t), (x + d * r * s.rng.uniform(.6, 1.1), y - h * t + r * .35)], h * .05 + 1, 1, col, k * s.rng.uniform(.5, .9), .3)
def bough(s, pts, w, col=INK, twigs=7, reach=90, k=1.2, side=None):
    """A branch; returns the places where something may grow."""
    s.brush(pts, w, w * .25, col, k, .25); p = np.array(pts, float); out = []
    for t in np.linspace(.15, 1, twigs):
        i = min(len(p) - 2, int(t * (len(p) - 1))); f = t * (len(p) - 1) - i; a = p[i] * (1 - f) + p[i + 1] * f; d = p[i + 1] - p[i]; ang = math.atan2(d[1], d[0]) + (side or s.rng.choice([-1, 1])) * s.rng.uniform(.5, 1.1); l = reach * s.rng.uniform(.5, 1.1)
        b = a + l * .5 * np.array([math.cos(ang), math.sin(ang)]); c = b + l * .5 * np.array([math.cos(ang + s.rng.normal(0, .4)), math.sin(ang + s.rng.normal(0, .4))])
        s.brush([a, b, c], max(2, w * .28), 1, col, k, .2); out += [a * (1 - q) + b * q for q in (.5, .9)] + [b * (1 - q) + c * q for q in (.3, .6, .95)]
    return out
def blossoms(s, at, r, n=4, cols=('#eadfdc', '#dcc0bf', '#f1ebe6'), heart='#8d4b45'):
    for x, y in at:
        for _ in range(s.rng.integers(1, n + 1)):
            cx, cy = x + s.rng.normal(0, r * 1.7), y + s.rng.normal(0, r * 1.5); a0 = s.rng.uniform(0, 6.3); q = r * s.rng.uniform(.7, 1.15); col = cols[s.rng.integers(len(cols))]
            s.dots([(cx + q * .62 * math.cos(a0 + i * 1.257), cy + q * .55 * math.sin(a0 + i * 1.257)) for i in range(5)], q * .52, col, .93); s.dots([(cx, cy)], q * .2, heart, .8)
def stone(s, x, y, rx, ry, col='#5b5e5e', moss=None, light='#a9a79e'):
    a = np.sort(s.rng.uniform(0, 2 * np.pi, 11)); r = s.rng.uniform(.84, 1.1, 11); pts = np.c_[x + rx * r * np.cos(a), y - ry * .5 + ry * r * np.sin(a) * np.where(np.sin(a) > 0, .55, 1)]
    m = s.poly(pts, 1, 6); s.cover(m, light, .9); s.wash(m * np.clip(.35 + (s.x - x + rx) / (2.2 * rx) * .5 + (s.y - y + ry) / (2 * ry) * .5, 0, 1.3), col, 1.1, .5)
    for _ in range(4): x0 = x + s.rng.uniform(-.6, .5) * rx; s.brush([(x0, y - ry * s.rng.uniform(.8, 1.2)), (x0 + rx * .2, y - ry * .5), (x0 + rx * .1, y)], 3, 1, INK, .5, .7)
    if moss: s.wash(m * np.clip((s.y - (y - ry * .35)) / (ry * .5) + s.n1 * 2, 0, 1), moss, .9, 0)
    return m
def boulder(s, x, y, rx, ry):
    """An old rounded garden stone: pale shoulder, dark foot, lichen."""
    t = np.linspace(0, 2 * np.pi, 60); lump = 1 + .10 * np.sin(2 * t + s.rng.uniform(0, 6)) + .06 * np.sin(3 * t + s.rng.uniform(0, 6)); top = np.sin(t) < 0; lean = s.rng.uniform(-.25, .25)
    yy = np.where(top, np.sin(t) * ry, np.sin(t) * ry * .18); m = s.poly(np.c_[x + rx * lump * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .8 - yy * lean, y + yy * lump], 1, 5)
    s.wash(s.oval(x + rx * .25, y + 2, rx * 1.15, ry * .2, 0, 5), '#33362c', .8, 0); s.cover(m, '#a8a69a', 1); s.wash(m * np.clip(.15 + (s.x - x + rx * .5) / (2 * rx) * .7 + (s.y - y + ry) / ry * .55 + s.n1 * .5, 0, 1.3), '#4f5352', 1.25, .5)
    s.cover(m * np.clip(noise(s.h, s.w, 16, s.rng, 2) - .62, 0, 1) * 4, '#c3beac', .5)
    for _ in range(2): q = x + s.rng.uniform(-.5, .4) * rx; s.brush([(q, y - ry * .8), (q + rx * .14, y - ry * .45), (q + rx * .06, y - ry * .1)], 2.2, 1, INK, .6, .6)
def ripples(s, y0, y1, n, col='#5f6d72', k=.5, white=False):
    for _ in range(n):
        y = y0 + (y1 - y0) * s.rng.random() ** 1.3; f = (y - y0) / (y1 - y0); l = s.rng.uniform(30, 130) * (.4 + f); x = s.rng.uniform(-40, W)
        s.brush([(x, y), (x + l * .5, y + s.rng.normal(0, 2)), (x + l, y)], 1.5 + 3 * f, 1, '#d9d9d2' if white else col, k, .6, cover=white)

def torii(s):
    full = np.ones((H, W), np.float32); s.wash(full * (1 - s.fade(0, 420)), '#8d93a0', .8, 0); s.wash(np.exp(-((s.y - 330) / 110) ** 2), '#cf9d8c', .8, 0)
    s.wash(s.ridge(408, [(120, 120, 190), (330, 70, 130)], 16), '#8e97a4', .75); s.wash(s.ridge(418, [(760, 170, 210), (560, 60, 120)], 16), '#77818c', .85); s.mist(412, 26, '#d3c9c2', .95, 20)
    red, dark = '#a5523c', '#5c3a34'
    for x, k in ((322, 1), (508, 1)):   # main posts lean a little, each with two short props
        lean = 7 if x < 400 else -7
        for dx, top in ((-36, 372), (36, 372)): s.brush([(x + dx, 496), (x + dx * .9 + lean * .5, top)], 13, 12, dark, .9, .2)
        s.brush([(x + dx, 420) for dx in (-44, 44)], 8, 8, dark, .8, .2); s.brush([(x, 503), (x + lean, 262)], 25, 21, red, 1.15, .28); s.brush([(x + 7, 503), (x + 7 + lean, 268)], 7, 5, dark, .8, .4)
        s.wash(s.oval(x, 498, 22, 26) * s.fade(455, 500), '#3f4438', .9, 0)
    s.brush([(268, 312), (415, 313), (562, 312)], 17, 17, red, 1.1, .22); s.brush([(403, 306), (404, 274)], 24, 24, red, .9, .1)
    s.brush([(232, 244), (300, 262), (415, 266), (530, 262), (598, 244)], 24, 24, red, 1.15, .2, taper=.02); s.brush([(222, 229), (300, 249), (415, 253), (530, 249), (608, 229)], 13, 13, INK, 1.1, .2, taper=.02)
    s.reflect(500, 470, .62, 5); s.wash(s.fade(500, 1100), '#8b9296', .55, 0); ripples(s, 520, 1180, 46, k=.42); ripples(s, 540, 1180, 26, k=.5, white=True)
    sand = s.poly([(-20, 1000), (260, 960), (520, 1015), (880, 985), (880, 1200), (-20, 1200)], 6, 22); s.cover(sand, '#a79c8e', .75); s.wash(sand * (noise(H, W, 14, s.rng, 2, 6)), '#6f675e', .8, 0)
    at = bough(s, [(880, 70), (760, 120), (660, 128), (590, 176)], 17, twigs=9, reach=100); blossoms(s, at[::2], 8, 2, ('#f0e9e3', '#e3c9c4'))
    s.dots([(x + s.rng.normal(0, 4), y - 5) for x, y in [(840 - i * 9, 84 + i * 2.0) for i in range(19)]], 6, '#f2f0ea', .9)   # the last snow lies on the branch

def tearoom(s):
    full = np.ones((H, W), np.float32); s.wash(full, '#8f7a62', .8, 0, .6); s.wash(1 - s.fade(0, 260), '#4a3a30', .9, 0); s.wash(np.clip(np.abs(s.x - 430) / 430, 0, 1) ** 1.6, '#4c3c32', .9, 0)
    for _ in range(260): x, y = s.rng.uniform(0, W), s.rng.uniform(0, 640); s.brush([(x, y), (x + s.rng.uniform(-9, 9), y + s.rng.uniform(4, 14))], 1.6, 1, '#4b3b2c', .5, .2)   # straw in the clay wall
    win = s.poly([(182, 150), (452, 150), (452, 452), (182, 452)], 1.2, 2); s.cover(win, '#e6dcc3', .97); s.wash(win * np.clip((s.y - 150) / 420 + (s.x - 182) / 700, 0, 1), '#c9ae82', .6, 0)
    shade = bough(Shade(s, win), [(180, 210), (260, 250), (330, 240), (420, 300)], 9, '#8d8166', 8, 80, .8)
    for x, y in shade: s.wash(s.oval(x, y, 13, 6, s.rng.uniform(0, 3), 2.5) * win, '#8d8166', .6, 0)
    for x in (249, 317, 385): s.brush([(x, 150), (x, 452)], 5, 5, '#5d4836', 1, .1, taper=.01)
    for y in (225, 301, 377): s.brush([(182, y), (452, y)], 4, 4, '#5d4836', 1, .1, taper=.01)
    for a, b in (((172, 144), (462, 144)), ((172, 458), (462, 458)), ((176, 140), (176, 462)), ((458, 140), (458, 462))): s.brush([a, b], 15, 15, '#3d2e26', 1.2, .12, taper=.01)
    s.brush([(560, -10), (554, 300), (566, 640)], 44, 50, '#3b2c24', 1.15, .3, taper=.01); s.brush([(570, -10), (568, 640)], 9, 9, '#7a5c43', .7, .8, cover=True)
    vase = s.poly([(612, 470), (634, 470), (640, 420), (606, 420)], 1, 2); s.cover(vase, '#3a3430', .95); at = bough(s, [(622, 424), (640, 360), (690, 322)], 5, '#3e3a2c', 4, 50)
    for x, y in at[1::3]: s.wash(s.oval(x, y, 17, 8, s.rng.uniform(0, 3)), '#39402f', 1.3)
    s.cover(s.oval(688, 318, 21, 18, .3), '#9a4634', .95); s.wash(s.oval(693, 324, 13, 10), '#5e241d', .7); s.dots([(686, 316)], 5, '#d9b25e')
    floor = s.poly([(-20, 640), (880, 640), (880, 1220), (-20, 1220)], 1, 3); s.cover(floor, '#b09c70', .95); s.wash(floor * (noise(H, W, 5, s.rng, 2, 30)), '#7d6a45', .9, 0); s.wash(floor * np.clip(np.abs(s.x - 360) / 420, 0, 1), '#5b4a35', .8, 0)
    light = s.poly([(250, 660), (470, 660), (640, 1000), (330, 1000)], 16, 10); s.cover(light, '#e2cf9d', .42)
    s.brush([(-20, 646), (860, 642)], 20, 20, '#33281f', 1.1, .15, taper=.01); s.brush([(90, 650), (-60, 1190)], 24, 34, '#33332c', 1, .15, taper=.01); s.brush([(-20, 1030), (860, 1030)], 30, 30, '#33332c', 1, .15, taper=.01)
    bowl(s, 610, 850, 92)
class Shade:   # lets a branch fall on the paper window only
    def __init__(s, sheet, m): s.s, s.m, s.rng = sheet, m, sheet.rng
    def brush(s, pts, w0, w1, col, k=1., dry=.3): s.s.p, old = s.s.p, s.s.p.copy(); s.s.brush(pts, w0, w1, col, k, dry); s.s.p = old * (1 - s.m[..., None]) + s.s.p * s.m[..., None]
def bowl(s, x, y, r, gold=True, body='#4a4340', inner='#7b6a58'):
    """The mended bowl: uneven lip, bare foot, glaze run, gold in the cracks."""
    s.wash(s.oval(x + r * .25, y + r * .62, r * 1.2, r * .22, 0, 9), '#3a3026', .9, 0)
    u = np.linspace(0, np.pi, 30); pts = np.c_[x + r * np.cos(u) * (1 - .10 * np.sin(u) ** 6), y + r * .86 * np.sin(u) ** .62]; m = s.poly(np.r_[[[x + r, y]], pts, [[x - r, y]]], 1, 3)
    foot = s.poly([(x - r * .42, y + r * .8), (x + r * .42, y + r * .8), (x + r * .36, y + r * .97), (x - r * .36, y + r * .97)], 1, 2); s.cover(foot, '#8a6a52', 1); s.wash(foot, '#5f4636', .6)
    s.cover(m, body, .98); s.wash(m * np.clip((s.x - x + r * .2) / r, 0, 1), '#3a3331', .9, 0); glaze = m * np.clip((y + r * (.42 + .0) + s.n1 * r * .5 - s.y) / 6, 0, 1); s.cover(glaze, '#77736b', .8); s.wash(glaze * np.clip((s.x - x + r * .5) / r, 0, 1), '#4a4643', .9)
    s.cover(s.oval(x - r * .5, y + r * .32, r * .07, r * .22, .25, 3), '#d8d2c4', .5)
    lip = s.oval(x, y, r, r * .24, .02); s.cover(lip, '#8f8a7f', 1); hole = s.oval(x, y + r * .02, r * .93, r * .19, .02); s.cover(hole, inner, 1); s.wash(hole * np.clip((y + r * .15 - s.y) / (r * .25), 0, 1), '#2f2925', 1)
    tea = s.oval(x, y + r * .075, r * .76, r * .11, .02); s.cover(tea, '#7e8256', .95)
    if gold:
        g, a = '#c79a45', np.array([x, y])
        for line in ([(.18, .2), (.08, .36), (.2, .5), (.1, .72)], [(.08, .36), (-.2, .44), (-.42, .4), (-.6, .55)], [(.2, .5), (.46, .46), (.66, .58)]):
            p = a + np.array(line) * r; s.brush(p, max(2.5, r * .05), max(2, r * .035), g, 1, 0, cover=True, taper=.01); s.brush(p - 1.2, 1.4, 1, '#efd38c', .8, .5, cover=True)

def funaya(s):
    full = np.ones((H, W), np.float32); s.wash(full * (1 - s.fade(0, 520)), '#9aa6aa', .75, 0)
    for base, pk, c, k in ((330, [(200, 170, 190), (620, 120, 220)], '#93a1a4', .6), (372, [(700, 190, 170), (420, 80, 120)], '#73837f', .75), (404, [(90, 130, 150), (360, 90, 110)], '#56645f', .85)): s.wash(s.ridge(base, pk, 20), c, k); s.mist(base - 4, 30, '#c9ccc6', .7, 34)
    for i in range(18): pine(s, s.rng.uniform(0, W), 392 + s.rng.uniform(-14, 8), s.rng.uniform(34, 62), '#48544f', .7)
    x = 92
    for i in range(7):   # a tight row of boat houses, each open to the water
        w, h = s.rng.uniform(86, 116), s.rng.uniform(92, 116); y = 486; wall = ['#7c6a58', '#6a6560', '#8d7a63', '#5f5a55'][i % 4]
        m = s.poly([(x, y), (x, y - h * .62), (x + w / 2, y - h), (x + w, y - h * .62), (x + w, y)], .8, 2); s.cover(m, '#b7aa96', .95); s.wash(m, wall, 1.05)
        for q in np.arange(x + 7, x + w, 9): s.brush([(q, y), (q, y - h * .66)], 1.6, 1.2, INK, .4, .5)
        d = s.poly([(x + w * .18, y), (x + w * .18, y - h * .36), (x + w * .82, y - h * .36), (x + w * .82, y)], .8, 1.5); s.cover(d, '#262a2b', .93)
        if i in (2, 5): s.cover(s.poly([(x + w * .36, y - h * .48), (x + w * .36, y - h * .66), (x + w * .62, y - h * .66), (x + w * .62, y - h * .48)], .8, 1), '#e0b970', .95)
        else: s.cover(s.poly([(x + w * .36, y - h * .48), (x + w * .36, y - h * .66), (x + w * .62, y - h * .66), (x + w * .62, y - h * .48)], .8, 1), '#3c4142', .8)
        if i in (1, 3, 5): s.brush([(x + w * .26, y - 9), (x + w * .5, y - 3), (x + w * .8, y - 12)], 9, 4, '#a58e70', .9, .2, cover=True)
        for a, b in (((x - 9, y - h * .56), (x + w / 2, y - h - 5)), ((x + w + 9, y - h * .56), (x + w / 2, y - h - 5))): s.brush([a, b], 11, 9, '#34383a', 1.2, .25)
        x += w + 3
    s.reflect(487, 420, .8, 6); s.wash(s.fade(487, 900), '#a3b0b0', .55, 0); s.mist(505, 15, '#d2d3cc', .55, 16); ripples(s, 520, 1180, 60, '#566a70', .42); ripples(s, 560, 1180, 34, k=.45, white=True)
    hull = s.poly([(508, 1030), (560, 1052), (700, 1050), (772, 1016), (742, 1074), (700, 1084), (566, 1084), (530, 1070)], 1, 3); s.wash(s.oval(640, 1092, 150, 14, 0, 7), '#3d4a4e', .8, 0); s.cover(hull, '#5d4f42', .97); s.wash(hull * s.fade(1030, 1085), INK, .8); s.brush([(508, 1029), (560, 1050), (700, 1048), (774, 1014)], 6, 5, '#a8987e', 1, .3, cover=True); s.brush([(590, 1046), (470, 1110)], 4, 3, '#4a3d33', 1, .2)
    for gx, gy in ((250, 190), (282, 176), (318, 196)): s.brush([(gx - 15, gy - 5), (gx - 5, gy - 7), (gx, gy), (gx + 6, gy - 8), (gx + 16, gy - 5)], 3, 2, INK, .8, .1)

def ryokan(s):
    full = np.ones((H, W), np.float32); s.wash(full, '#6d7686', .85, 0); s.wash(1 - s.fade(0, 430), '#3e4a61', .85, 0)
    s.wash(s.ridge(360, [(160, 200, 180), (650, 240, 200)], 22), '#4e5a6e', .8); 
    for i in range(40): x = s.rng.uniform(0, W); pine(s, x, 330 + s.rng.uniform(-60, 50), s.rng.uniform(36, 74), '#27303c', .8)
    s.mist(352, 36, '#8f97a3', .6, 36)
    def house(x, y, w, h, floors, k=1.):
        m = s.poly([(x, y), (x, y - h), (x + w, y - h), (x + w, y)], .8, 2); s.cover(m, '#54453b', .97); s.wash(m * np.clip((s.y - y + h) / h, 0, 1), '#241e1c', .7, 0); fh = h / floors
        for f in range(floors):
            yy = y - f * fh; n = max(3, int(w / 34))
            for i in range(n):
                x0 = x + 8 + i * (w - 14) / n; lit = s.rng.random() < .68; p = s.poly([(x0, yy - fh * .2), (x0, yy - fh * .72), (x0 + (w - 14) / n - 6, yy - fh * .72), (x0 + (w - 14) / n - 6, yy - fh * .2)], .7, 1)
                if lit: s.cover(cv_blur(p, 11), '#e0a658', .35)
                s.cover(p, '#edc27a' if lit else '#3a3a40', .95)
                if lit: s.brush([(x0 + (w - 14) / n / 2 - 3, yy - fh * .2), (x0 + (w - 14) / n / 2 - 3, yy - fh * .72)], 2, 2, '#6a4a30', 1, .1)
            s.brush([(x - 5, yy - fh * .1), (x + w + 5, yy - fh * .1)], 4, 4, '#2a211d', 1, .1, taper=.01); roof(x - 14, yy - fh * .86, w + 28, 15 if f < floors - 1 else 44)
    def roof(x, y, w, h):
        m = s.poly([(x, y), (x + h * .8, y - h), (x + w - h * .8, y - h), (x + w, y)], .8, 3); s.cover(m, '#2c3038', 1); s.cover(s.poly([(x + 2, y - h * .12), (x + h * .8, y - h - 5), (x + w - h * .8, y - h - 5), (x + w - 2, y - h * .3), (x + w * .6, y - h * .42), (x + w * .3, y - h * .22)], 1, 6), '#d5d9dc', .95); s.brush([(x - 3, y), (x + w + 3, y)], 4, 4, '#1f1d1f', 1, .1, taper=.01)
    house(60, 500, 190, 180, 3); house(604, 500, 190, 200, 3); house(262, 492, 164, 206, 4); house(440, 492, 156, 158, 3)
    bank = s.poly([(-20, 498), (860, 498), (860, 530), (-20, 530)], 1, 5); s.cover(bank, '#3c3f45', 1); s.cover(s.poly([(-20, 494), (860, 494), (860, 505), (300, 509), (-20, 506)], 1.5, 5), '#dfe2e3', .95)
    for x in (176, 330, 520, 676):   # lanterns along the embankment
        s.brush([(x, 506), (x, 458)], 4, 3, '#1f1d1f', 1.2, .1); s.cover(s.oval(x, 450, 30, 30, 0, 10), '#f0b45e', .35); s.cover(s.oval(x, 450, 8, 10), '#f9dfa3', 1)
    s.reflect(530, 520, .85, 7, '#3d4756'); s.wash(s.fade(530, 1000), '#56627a', .75, 0); ripples(s, 545, 1180, 54, '#2b3548', .5); ripples(s, 560, 1180, 24, '#e0b36e', .45)
    br = [(150, 880), (300, 800), (430, 778), (560, 800), (710, 880)]   # a small red bridge, nearly lost in the dusk
    s.brush([(x, y + 26) for x, y in br], 26, 26, '#57302a', .95, .15, cover=True, taper=.01); s.brush([(x, y - 26) for x, y in br], 9, 9, '#7d4034', .95, .15, cover=True, taper=.01); s.brush([(x, y - 31) for x, y in br], 7, 7, '#e4e6e6', .95, .3, cover=True, taper=.01)
    for t in np.linspace(0, 1, 12): x = 150 + 560 * t; y = np.interp(x, [b[0] for b in br], [b[1] for b in br]); s.brush([(x, y + 22), (x, y - 27)], 6, 6, '#7d4034', .95, .1, cover=True)
    for x, rx, ry in ((60, 130, 60), (800, 150, 80), (700, 60, 30)): stone(s, x, 1120, rx, ry, '#363c46', light='#7e8790'); s.cover(s.oval(x, 1120 - ry * 1.2, rx * .8, ry * .3, 0, 2, 8), '#e3e6e7', .95)
    s.dots(s.rng.uniform((0, 0), (W, H), (260, 2)), 2.6, '#eef0f0', .85); s.dots(s.rng.uniform((0, 0), (W, H), (50, 2)), 4.6, '#eef0f0', .7)
import cv2
cv_blur = lambda m, r: cv2.GaussianBlur(m, (0, 0), r)

def temple(s):
    full = np.ones((H, W), np.float32); s.wash(full, '#a9afa6', .6, 0)
    s.wash(s.ridge(330, [(300, 150, 200), (600, 190, 190)], 24), '#9aa59f', .5); s.mist(330, 60, '#d3d3c9', .8, 50)
    for x, w, k in ((90, 26, .4), (236, 20, .32), (690, 24, .42), (560, 17, .3), (770, 32, .5)):
        s.brush([(x, 700), (x + 4, 300), (x + 2, -20)], w, w * .8, '#6e7a74', k, .3, taper=.01)
        for y in np.arange(-10, 300, 11): r = 20 + 46 * s.rng.random(); d = s.rng.choice([-1, 1]); s.wash(s.oval(x + d * r * .7, y + r * .22, r, 9 + 7 * s.rng.random(), d * .3, 3, 16), '#6e7a74', k * .62, .1)
    s.mist(420, 80, '#d3d3c9', .75, 60)
    # gate
    m = s.poly([(316, 392), (316, 306), (524, 306), (524, 392)], 1, 2); s.cover(m, '#6e5f50', .9); s.wash(m, '#4a4038', .7); s.cover(s.poly([(376, 394), (376, 326), (464, 326), (464, 394)], 1, 1), '#c9c9bd', .95)
    for x in (322, 374, 466, 518): s.brush([(x, 396), (x, 300)], 13, 12, '#40362f', 1.2, .15, taper=.01)
    s.cover(s.poly([(262, 306), (300, 284), (344, 232), (496, 232), (540, 284), (578, 306), (520, 300), (420, 297), (320, 300)], 1, 3), '#4b5150', .97); s.wash(s.poly([(262, 306), (300, 284), (540, 284), (578, 306), (420, 299)], 1, 3), INK, .8); s.brush([(336, 230), (420, 226), (504, 230)], 13, 13, INK, 1.1, .15)
    for q in np.linspace(0, 1, 15): s.brush([(350 + 140 * q, 236), (300 + 240 * q, 288)], 2, 2, INK, .5, .5)
    s.cover(s.oval(420, 342, 15, 20), '#a65a40', .9); s.brush([(408, 342), (432, 342)], 2, 2, '#5c2f22', 1, .1)
    # steps grow towards the viewer
    y, i = 396, 0
    while y < H + 40:
        f = (y - 396) / (H - 396); h = 11 + 34 * f; half = 62 + 250 * f; cx = 420 + 46 * math.sin(f * 2.6); pts = [(cx - half, y), (cx + half, y), (cx + half + 4, y + h), (cx - half - 4, y + h)]
        st = s.poly(pts, .8, 3 + 4 * f); s.cover(st, '#a5a69c', .97); s.wash(st * np.clip((s.y - y) / h, 0, 1), '#4f5551', 1.15); s.wash(st * np.clip(noise(H, W, 40, s.rng) - .45, 0, 1) * 3, '#5d6650', .8, 0); s.brush([(cx - half, y + 2), (cx, y + 1), (cx + half, y + 3)], 3 + 4 * f, 3, '#d4d3c8', .7, .6, cover=True); y += h; i += 1
    for side in (-1, 1):
        for k in range(44):
            f = s.rng.random(); yy = 420 + (H - 400) * f; cx = 420 + 46 * math.sin(f * 2.6) + side * (62 + 250 * f + s.rng.uniform(16, 130 + 60 * f)); s.wash(s.oval(cx, yy, 20 + 42 * f, 11 + 20 * f, 0, 3, 14), ['#56604c', '#6b6f55', '#474f45'][k % 3], .55, .1)
    for x, w in ((40, 84), (806, 100)):   # two near trunks frame the stairs
        s.brush([(x, H + 20), (x + 6, 600), (x - 6, -30)], w, w * .8, '#4b443c', 1.25, .22, taper=.01)
        for _ in range(16): q = x + s.rng.uniform(-.42, .42) * w; y0 = s.rng.uniform(0, 1000); s.brush([(q, y0), (q + 4, y0 + 110), (q - 2, y0 + 220)], 4, 2, INK, .8, .7)
    for x, y, k in ((214, 690, .9), (676, 880, 1.25)): lantern(s, x, y, 120 * k)
    s.mist(470, 34, '#d3d3c9', .5, 60)
def lantern(s, x, y, h):
    """A stone lantern, its cap furred with moss."""
    def part(pts, col='#8b8c82'): m = s.poly([(x + a * h, y - b * h) for a, b in pts], 1, 4); s.cover(m, '#b0afa3', 1); s.wash(m * np.clip(.5 + (s.x - x) / (h * .5), .2, 1.4), '#5c5f59', 1); return m
    part([(-.26, 0), (.26, 0), (.22, .09), (-.22, .09)]); part([(-.10, .08), (.10, .08), (.085, .46), (-.085, .46)]); part([(-.22, .46), (.22, .46), (.25, .54), (-.25, .54)])
    part([(-.18, .54), (.18, .54), (.18, .76), (-.18, .76)]); s.cover(s.poly([(x - .08 * h, y - .58 * h), (x + .08 * h, y - .58 * h), (x + .08 * h, y - .72 * h), (x - .08 * h, y - .72 * h)], 1, 1), '#e2b56c', .95); s.cover(s.oval(x, y - .65 * h, h * .3, h * .24, 0, h * .09), '#e2b56c', .25)
    m = part([(-.36, .75), (.36, .75), (.30, .82), (.08, .93), (-.08, .93), (-.30, .82)]); s.wash(m * np.clip((y - .80 * h + s.n1 * h * .2 - s.y) / (h * .03), 0, 1), '#6b7350', .9); part([(-.06, .92), (.06, .92), (.05, 1.0), (0, 1.05), (-.05, 1.0)])

def garden(s):
    full = np.ones((H, W), np.float32); s.wash(full * (1 - s.fade(60, 330)), '#8fa09c', .6, 0)
    for x, y, r in ((90, 150, 120), (230, 110, 100), (380, 150, 110), (540, 100, 120), (700, 140, 130), (800, 90, 110)):   # trees beyond the wall
        for _ in range(26): a, q = s.rng.uniform(0, 6.3), r * s.rng.random() ** .5; s.wash(s.oval(x + q * math.cos(a), y + q * .7 * math.sin(a), s.rng.uniform(14, 34), s.rng.uniform(9, 20), 0, 3, 12), ['#5f6b5d', '#74785f', '#4e5a53', '#8a7a5c'][s.rng.integers(4)], .33, .2)
    wall = s.poly([(-20, 262), (860, 250), (860, 384), (-20, 392)], 1, 2); s.cover(wall, '#b08a62', .98); s.wash(wall * np.clip(noise(H, W, 90, s.rng) - .35, 0, 1) * 2, '#7a5a40', .9); s.wash(wall * np.clip(noise(H, W, 34, s.rng, 2, .3) - .55, 0, 1) * 3, '#5c4433', .8, 0); s.wash(wall * s.fade(350, 392), '#5c4433', .7, 0)
    s.cover(s.poly([(-20, 268), (-20, 228), (860, 214), (860, 256)], 1, 3), '#4c4b49', .98)
    for x in np.arange(0, W, 15): s.brush([(x, 266 - x * .014), (x - 2, 232 - x * .016)], 4, 3, '#26282a', .8, .3)
    grav = s.poly([(-20, 388), (860, 380), (860, 1220), (-20, 1220)], 1, 2); s.cover(grav, '#cbc6b8', 1); s.wash(grav * s.fade(380, 470) * 0 + grav * (1 - s.fade(384, 440)), '#6c675c', .6, 0); s.p *= 1 + (s.rng.normal(0, .05, (H, W)).astype(np.float32) * grav)[..., None]
    isles = [(300, 470, 74, 48, 2), (560, 448, 92, 34, 3), (690, 640, 78, 54, 2), (200, 790, 92, 66, 3), (600, 1010, 128, 84, 5)]
    d = np.full((H, W), 1e9, np.float32)   # rake lines run straight and bend round each island
    for x, y, rx, ry, _ in isles: d = np.minimum(d, (np.hypot((s.x - x) / (rx * 1.5), (s.y - y) / (rx * .62)) - 1) * rx)
    near = np.clip(1 - d / 46, 0, 1); near = (near > 0).astype(np.float32); line = np.sin(np.cumsum(1 / (1.5 + 1.5 * s.fade(384, 1180)), 0) + s.n1 * 1.2) * (1 - near) + np.sin(d / 2.1) * near
    s.p *= (1 + grav * .1 * np.clip(line * 1.4, -1, 1))[..., None]
    for x, y, rx, ry, n in isles:
        m = s.oval(x, y, rx * 1.42, rx * .56, 0, 1.5, 12); s.cover(m, '#7f7e60', .95); s.wash(m * (.25 + noise(H, W, 22, s.rng, 3) * .6), '#4c5139', .8, .8)
        for i in range(n): u = (i - (n - 1) / 2) / max(1, n - 1); big = 1 if i == n // 2 else .55; boulder(s, x + u * rx * 1.9, y + s.rng.uniform(-.02, .16) * rx, rx * .46 * big + 9, ry * 1.05 * big + 6)
    at = bough(s, [(-30, 90), (80, 130), (180, 128), (270, 170)], 15, twigs=7, reach=80); s.dots([(x + s.rng.normal(0, 8), y + s.rng.normal(0, 8)) for x, y in at for _ in range(2)], 5, '#a65a3e', .9)   # the last leaves of autumn, still holding
    s.dots([(310, 560), (470, 690), (352, 905), (770, 860)], 6, '#a65a3e', .9, squash=.6)

def sakura(s):
    full = np.ones((H, W), np.float32); s.wash(full, '#b0a9b4', .7, 0); s.wash(1 - s.fade(0, 560), '#7c7f96', .7, 0); s.wash(np.exp(-((s.y - 560) / 150) ** 2), '#d4a7a0', .55, 0)
    moon = s.oval(560, 236, 62, 62, 0, 1.5, 2); s.cover(s.oval(560, 236, 110, 110, 0, 34), '#e9e2d6', .5); s.cover(moon, '#efe8d9', .97); s.wash(moon * (noise(H, W, 40, s.rng)), '#c9bda8', .6, 0)
    for base, pk, c, k in ((470, [(160, 150, 200), (480, 90, 150)], '#9a97ab', .6), (540, [(720, 210, 200), (420, 80, 160)], '#858399', .65), (620, [(80, 190, 180), (330, 100, 140)], '#706e80', .7)):
        m = s.ridge(base, pk, 20); s.wash(m, c, k)
        for _ in range(60):   # groves in bloom climb the slopes
            x = s.rng.uniform(0, W); col = m[:, int(x)]; top = int(np.argmax(col > .5)); y = top + s.rng.uniform(10, 90); s.cover(s.oval(x, y, s.rng.uniform(14, 36), s.rng.uniform(7, 15), 0, 3, 14), ['#dcc3c3', '#cfb0b4', '#e6d8d4'][s.rng.integers(3)], .55)
        s.mist(base + 34, 34, '#cdc3c6', .7, 36)
    water = s.fade(690, 720); s.cover(water, '#a9a3ad', .8); s.reflect(700, 420, .5, 7, '#a9a3ad'); s.wash(water, '#7f7b8d', .5, 0); ripples(s, 712, 1180, 46, '#63607a', .4)
    gleam = [(560 + s.rng.normal(0, 20 + (y - 700) * .1), y) for y in s.rng.uniform(715, 1040, 46)]
    for x, y in gleam: l = s.rng.uniform(16, 54); s.brush([(x - l, y), (x + l, y)], 3.4, 2, '#efe8d9', .7, .4, cover=True)
    at = bough(s, [(-40, 20), (90, 110), (210, 128), (330, 196), (430, 208)], 34, '#3b3233', 13, 130) + bough(s, [(60, 96), (130, 210), (150, 330), (210, 420)], 18, '#3b3233', 9, 100) + bough(s, [(880, 880), (770, 930), (690, 926), (600, 985)], 20, '#3b3233', 9, 100)
    blossoms(s, at, 13, 3, ('#f0e4e1', '#e2c2c4', '#f5efea', '#d6abb0'))
    for _ in range(130):   # petals in the air and on the river
        x, y = s.rng.uniform(0, W), s.rng.uniform(140, H); s.cover(s.oval(x, y, s.rng.uniform(4, 8), s.rng.uniform(2, 4), s.rng.uniform(0, 3), .6, 1), ['#f2e6e3', '#dcb6b9'][s.rng.integers(2)], .92)
    for _ in range(110): x = 120 + s.rng.random() * 620; y = 840 + 150 * math.sin(x / 150) + s.rng.normal(0, 46); s.cover(s.oval(x, y, s.rng.uniform(5, 9), s.rng.uniform(2, 3.4), 0, .6, 1), '#f2e6e3', .9)

def fuji(s):
    full = np.ones((H, W), np.float32); s.wash(full * (1 - s.fade(0, 520)), '#8fa0ab', .7, 0); s.wash(np.exp(-((s.y - 440) / 90) ** 2), '#dbb08e', .6, 0)
    xs = np.linspace(-40, W + 40, 120); cx, top, base = 430, 196, 500; prof = lambda x: np.where(np.abs(x - cx) < 34, top + 3 * np.sin(x / 6), top + (base - top) * (1 - np.exp(-(np.abs(x - cx) - 34) / 205)) * 1.16)
    m = s.poly(np.r_[np.c_[xs, prof(xs)], [[W + 40, 560], [-40, 560]]], 1, 3); s.cover(m, '#8996a3', .9); s.wash(m * np.clip(.35 + (s.x - cx) / 420, 0, 1), '#56657a', .8, 0)
    edge = 66 + 46 * np.abs(np.sin(s.x / 23.) * np.sin(s.x / 9. + 1)) + s.n1 * 60 - np.abs(s.x - cx) * .12; snow = m * np.clip((top + edge + 34 - s.y) / 5, 0, 1); s.cover(snow, '#edeae2', .97); s.wash(snow * np.clip((s.x - cx + 14) / 60, 0, 1), '#9aa7b6', .8, 0)
    for _ in range(26): x = cx + s.rng.normal(0, 90); y = float(prof(np.array(x))) + s.rng.uniform(20, 120); s.brush([(x, y), (x + (x - cx) * .22, y + s.rng.uniform(40, 90))], 4, 1, '#5d6c80', .45, .6)
    s.mist(470, 40, '#dcd2c3', .95, 40); s.wash(s.ridge(532, [(80, 90, 130), (270, 44, 90)], 12), '#63707a', .8); s.wash(s.ridge(534, [(770, 120, 150), (600, 40, 80)], 12), '#55636b', .85); s.mist(528, 13, '#d8d0c2', .8, 12)
    s.cover(s.fade(540, 544), '#b9bab4', .9); s.reflect(542, 470, .78, 4, '#b9bab4'); s.wash(s.fade(542, 1180), '#8f9da3', .6, 0); ripples(s, 560, 1180, 42, '#5b6c76', .4); ripples(s, 600, 1180, 24, k=.5, white=True)
    hull = s.poly([(236, 724), (276, 738), (372, 736), (416, 714), (396, 748), (360, 756), (284, 756), (256, 748)], .8, 2); s.wash(s.oval(330, 764, 96, 9, 0, 6), '#43525c', .8, 0); s.cover(hull, '#4b443c', 1); s.cover(s.poly([(306, 738), (300, 704), (314, 686), (332, 690), (340, 738)], 1, 3), '#35393b', 1); s.cover(s.poly([(292, 692), (316, 670), (346, 690)], .8, 2), '#a8946c', 1); s.brush([(338, 706), (420, 690), (470, 640)], 2.5, 1.5, INK, 1, 0)
    for side in (0, 1):   # dry reeds at the near shore
        for _ in range(95):
            x = (s.rng.uniform(-10, 250) if side else s.rng.uniform(600, 850)); y = s.rng.uniform(1040, H + 40); h = s.rng.uniform(90, 270); b = s.rng.normal(34, 22); s.brush([(x, y), (x + b * .3, y - h * .6), (x + b, y - h)], 3.6, 1, ['#6f6248', '#8a7a58', '#4d4a3c'][s.rng.integers(3)], .95, .2)
            if s.rng.random() < .3: s.brush([(x + b, y - h), (x + b + 16, y - h - 14), (x + b + 34, y - h - 8)], 9, 2, '#b59f76', .9, .6, cover=True)
    for gx, gy in ((610, 170), (640, 158), (668, 172), (700, 162)): s.brush([(gx - 12, gy - 4), (gx - 4, gy - 6), (gx, gy), (gx + 5, gy - 7), (gx + 13, gy - 4)], 2.6, 1.6, INK, .8, .1)

SCENES = dict(torii=torii, tearoom=tearoom, funaya=funaya, ryokan=ryokan, temple=temple, garden=garden, sakura=sakura, fuji=fuji)
if __name__ == '__main__':
    out, names = sys.argv[1], sys.argv[2:] or list(SCENES)
    for i, n in enumerate(SCENES):
        if n in names: s = Sheet(W, H, 40 + i); SCENES[n](s); s.save(f'{out}/{n}.webp')
