# The hero is a posed skeleton, drawn large and reduced to 1 bit.
import numpy as np
from PIL import Image

K = 8
W, H = 24, 28
yy, xx = np.mgrid[0:H * K, 0:W * K]
X = (xx + .5) / K
Y = (yy + .5) / K

class Fig:
    def __init__(s):
        s.v = np.zeros(X.shape)
        s.m = np.zeros(X.shape, bool)

    def put(s, d, val=1, line=.95):
        o = d < line
        s.v[o] = 0
        s.m |= o
        s.v[d < 0] = val

    def limb(s, pts, ra, rb, val=1, line=.95):
        n = len(pts) - 1
        d = np.full(X.shape, 99.)
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            dx, dy = bx - ax, by - ay
            t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
            f = (i + t) / n
            d = np.minimum(d, np.hypot(X - ax - t * dx, Y - ay - t * dy) - (ra + (rb - ra) * f))
        s.put(d, val, line)

    def poly(s, q, val=1, line=.95):
        """A convex shape, corners in screen order."""
        d = np.full(X.shape, -99.)
        for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
            dx, dy = bx - ax, by - ay
            d = np.maximum(d, ((X - ax) * dy - (Y - ay) * dx) / np.hypot(dx, dy))
        s.put(d, val, line)

    def ell(s, c, r, val=1, line=.95, rot=0):
        a, b = X - c[0], Y - c[1]
        ca, sa = np.cos(rot), np.sin(rot)
        a, b = a * ca + b * sa, -a * sa + b * ca
        s.put((np.hypot(a / r[0], b / r[1]) - 1) * min(r), val, line)

    def out(s):
        f = lambda q: q.reshape(H, K, W, K).mean((1, 3))
        return f(s.v) > .5, f(s.m * 1.) > .45

def P(o, a, l):
    return (o[0] + np.sin(np.radians(a)) * l, o[1] + np.cos(np.radians(a)) * l)

def hero(hip, lean, legs, arm, hem, ears=(150, -150), swing=0, blink=0, hang=1, far=16):
    """Alva: a moth in a round hood, two feelers, a short cape wide at the hem, a lantern hung from its handle.
    legs: (thigh,shin) near, far; arm: (upper,fore); angles from straight down, forward positive.
    hem: how far back and forward the cape reaches, and how much each end lifts. swing: of the lantern, which hangs or is held up."""
    f = Fig()
    hx, hy = hip
    at = lambda l: P((hx, hy), 180 - lean, l)
    sh = at(5.0)
    h = at(9.6)
    h = (h[0] + .4, h[1])
    for (t, sn), x, r in ((legs[1], -1.3, .85), (legs[0], 1.3, 1.05)):
        k = P((hx + x, hy), t, 4.6)
        an = P(k, sn, 4.3)
        f.limb([(hx + x, hy), k, an], r + .1, r)
        f.limb([an, (an[0] + 1.7, an[1] + .4)], r, .75)
    b0, b1, u0, u1 = hem
    n = at(7.0)
    y = hy + 3.6
    q = [(n[0] - 1.6, n[1]), (n[0] + 1.7, n[1]), (hx + b1, y - u1),
         (hx + (b1 - b0) * .5, y + .7 - (u0 + u1) * .5), (hx - b0, y - u0)]
    f.poly(q)
    m = lambda k, l: (n[0] + (q[4][0] + (q[2][0] - q[4][0]) * k - n[0]) * l, n[1] +
                      (q[4][1] + (q[2][1] - q[4][1]) * k - n[1]) * l)
    for k in (.3, .62):
        f.limb([m(k, .55), m(k, 1.05)], .32, .4, 0, 0)  # folds
    c = (h[0] - .6, h[1] - 3.0)
    for a_ in ears:
        m1 = P(c, a_, 5.0)
        f.limb([c, m1, P(m1, a_ * .56, 3.0)], .55, .72, 1, .75)
    e = P(sh, arm[0], 3.1)
    w = P(e, arm[1], 3.3)
    f.limb([sh, e, w], .95, .85)
    f.limb([(h[0] - 2.6, h[1] - 1.2), (h[0] - 4.4, h[1] + 1.6)], 2.2, .9)
    f.ell(h, (4.3, 4.0))
    f.ell((h[0] + 1.4, h[1] + .5), (2.75, 2.35), 0, 0)
    for x in (.5, 2.5):  # two eyes, on whole dots
        f.ell((np.floor(h[0] + .35) + x, np.round(h[1] + .5) - .5 * blink),
              (.62, .55 if blink else 1.05), 1, 0)
    # the lantern, a dot at a time
    v, m = f.out()
    x = int(round(w[0] + swing))
    y = int(round(w[1])) + (1 if hang else -8)
    x = min(max(x, 3), far)
    y = min(max(y, 0), H - 9)
    for j, l in enumerate(LAMP if hang else LAMP[1:] + LAMP[:1]):
        for i, c in enumerate(l):
            X_, Y_ = x - 3 + i, y + j
            if c != ' ':
                m[Y_, X_] = 1
                v[Y_, X_] = c == '#'
    return v, m

LAMP = '  .#.  | .###. |.#####.|.#...#.|.#.#.#.|.#.#.#.|.#...#.|.#####.| ..... '.split('|')
UP = (160, -160)
BK = (-108, -138)
LO = (-138, -168)
BR = (-116, -142)
AI = (-150, -174)
STAND = ((8, -4), (-8, -6))
# She keeps to 16 columns, 4 to 19, but where she dives or flies: see spr in pack.py
A = {
    'idle': hero((11.4, 19.0), 2, STAND, (48, 78), (4.6, 4.4, 0, 0), UP),
    'idle2': hero((11.4, 19.4), 3, STAND, (44, 74), (4.9, 4.6, -.1, -.1), (150, -166), 0, 1),
    'run0': hero((11.7, 18.2), 12, ((46, 6), (-30, -62)), (30, 72), (6.2, 3.0, 2.6, .4), BK, -2),
    'run1': hero((11.7, 18.9), 12, ((26, -2), (-8, -80)), (36, 78), (5.8, 3.0, 1.8, .2), BR, -1),
    'run2': hero((11.7, 18.0), 12, ((-6, -22), (30, -50)), (46, 88), (6.0, 3.2, 2.2, .6), BR, 0),
    'run3': hero((11.7, 18.2), 12, ((-30, -62), (44, 6)), (52, 94), (6.2, 3.4, 2.8, .8), BK, 1),
    'run4': hero((11.7, 18.9), 12, ((-10, -80), (26, -4)), (44, 86), (5.8, 3.2, 2.0, .4), BR, 1),
    'run5': hero((11.7, 18.0), 12, ((32, -50), (-8, -24)), (36, 78), (6.0, 3.0, 2.2, .4), BR, -1),
    'jump': hero((11.6, 17.4), 8, ((58, -20), (-14, -58)), (66, 104), (5.0, 3.6, -1.4, -.6), LO, -1),
    'fall': hero((11.4, 17.6), 2, ((32, -8), (-24, -34)), (80, 108), (6.6, 6.0, 4.6, 3.8), UP, 1),
    'dash': hero((12.4, 19.4), 40, ((-44, -60), (-64, -78)), (70, 86), (9.6, 1.0, 5.6, 1.0),
                 (-92, -106), 0, far=20),
    'shot': hero((11.2, 19.0), -2, ((18, 0), (-20, -14)), (104, 104), (5.4, 4.0, .8, 0), LO, 0),
    'aimu': hero((9.8, 19.0), -3, ((14, 0), (-16, -10)), (98, 158), (4.6, 4.6, .2, 0), AI, 4, 0, 0, 17),
    'aimx': hero((9.8, 19.0), -3, ((18, 0), (-18, -12)), (98, 140), (4.8, 4.4, .4, 0), AI, 2, 0, 0, 17),
    'aimr0': hero((9.6, 18.2), 4, ((42, 8), (-10, -54)), (98, 140), (5.2, 3.0, 2.4, .4), AI, 2, 0, 0, 17),
    'aimr1': hero((9.6, 18.7), 4, ((-6, -22), (30, -50)), (98, 140), (5.0, 3.0, 1.8, .3), AI, 2, 0, 0, 17),
    'aimd': hero((11.2, 18.4), 8, ((36, -18), (-22, -38)), (52, 60), (5.6, 3.4, 1.4, .2),
                 (-126, -154), 2),
    'hurt': hero((13.2, 18.8), -14, ((28, 10), (4, -18)), (78, 112), (3.6, 6.0, 0, 3.4),
                 (-124, 140), 1),
}
for k in A:
    if k != 'dash':
        for q in A[k]:
            q[:, :4] = q[:, 20:] = 0

def sail():
    """The cape held open at both sides: the wings of a moth, and her legs below."""
    f = Fig()
    h = (12, 7.8)
    for x, t in ((-1.3, -8), (1.2, 10)):
        k = P((12 + x, 19), t, 4.0)
        e = P(k, t - 28, 3.4)
        f.limb([(12 + x, 19), k, e], 1.0, .85)
        f.limb([e, (e[0] + 1.4, e[1] + .4)], .85, .7)
    for s in (-1, 1):
        q = [(12, 9.4), (12 + s * 9.4, 5.2), (12 + s * 9.2, 11.6), (12 + s * 6.4, 16.6),
             (12, 20)]
        f.poly(q if s > 0 else q[::-1])
        for x, y in ((8.6, 11.2), (5.8, 16.0)):
            f.limb([(12 + s * 2.6, 11.2), (12 + s * x, y)], .3, .35, 0, 0)
    f.poly([(10, 12), (14, 12), (14.6, 20.6), (9.4, 20.6)])
    for t in (152, -152):
        k = P((12, 4.6), t, 3.6)
        f.limb([(12, 4.6), k, P(k, t * .6, 2.6)], .55, .72, 1, .75)
    f.ell(h, (4.3, 4.0))
    f.ell((h[0] + 1.2, h[1] + .5), (2.75, 2.35), 0, 0)
    for x in (.15, 2.55):
        f.ell((h[0] + x, h[1] + .5), (.62, 1.05), 1, 0)
    v, m = f.out()
    for j, l in enumerate(LAMP):
        for i, c in enumerate(l):
            if c != ' ':
                m[17 + j, 14 + i] = 1
                v[17 + j, 14 + i] = c == '#'
    return v, m

A['sail'] = sail()

def ball(r, h=9, ring=False):
    f = Fig()
    f.ell((12, 4.5), (r, r))
    if ring:
        f.ell((12, 4.5), (r - 1.3, r - 1.3), 0, 0)
        f.ell((12, 4.5), (1.1, 1.1), 1, 0)
    return tuple(q[:h] for q in f.out())

def dots(*q, h=9):
    """Discs at x,y,r from the middle of a small picture; r below 0 cuts."""
    f = Fig()
    for x, y, r in q:
        f.ell((12 + x, 4.5 + y), (abs(r), abs(r)), r > 0, .95 if r > 0 else 0)
    return tuple(q[:h] for q in f.out())

def tile(rows):
    """A small picture written out, with a dark edge."""
    v = np.zeros((9, 24), bool)
    v[:, 8:16] = [[c == '#' for c in l] for l in rows.split()]
    m = v.copy()
    for y, x in np.argwhere(v):
        m[max(y - 1, 0):y + 2, x - 1:x + 2] = 1
    m[:, :8] = m[:, 16:] = 0
    return v, m

# her flame: how it leaves the lamp, and a dart of light along, up, down right and up right
A['flash'] = tile("""...##... #..##..# .##..##. .######. ##.##.## .######. .##..##. #..##..# ...##...""")
A['dart0'] = tile("""........ ........ ..####.. .######. ######## .######. ..####.. ........ ........""")
A['dart1'] = tile("""...##... ..####.. ..####.. .######. .######. .######. ..####.. ..####.. ...##...""")
A['dart2'] = tile("""###..... #####... ######.. .######. .######. ..###### ...##### .....### ........""")
A['dart3'] = tile("""........ .....### ...##### ..###### .######. .######. ######.. #####... ###.....""")
# an ember gathers, and burns
A['spark'] = tile("""#......# ........ ...##... ..#..#.. .#.##.#. ..#..#.. ...##... ........ #......#""")
A['ember0'] = tile("""....#... ...#.... ...##..# .#.###.. ..####.. .######. .##..##. .##..##. ..####..""")
A['ember1'] = tile("""...#.... ....#... #..##... ..###.#. ..####.. .######. .##..##. .##..##. ..####..""")
A['dust0'] = dots((-1, 3.2, 2.5), (2.2, 3.4, 1.3))
A['dust1'] = dots((-2.4, 1.2, 1.3), (0, 2.8, 1.2), (2.5, .4, 1.1))
A['dust2'] = dots((-2.6, -1.4, .7), (.4, .6, .7), (2.7, -2.4, .6))
A['life'] = dots((0, 1.2, 2.8), (.5, -1.4, 1.7), (.7, -3.3, .8))
A['orb0'] = ball(3.4, ring=True)

def burst(k, h=24):
    """What fire does, picture by picture: a star, a crown of tongues, the crown torn, motes."""
    y, x = np.mgrid[0:h, 0:24] + .5
    x, y = x - 12, y - h / 2
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    t = np.abs((a * 4 / np.pi + .5) % 1 - .5) * 2  # 0 on each of eight rays, 1 between
    odd = np.round(a * 4 / np.pi) % 2
    if h < 24:  # a flame that hits: a thin star, then its points alone
        v = r < 1.5 + (6.4 - 2.4 * odd) * (1 - t)**2
        if k: v = (t * r < 1.6) & (r > 5.2 - odd) & (r < 7.8 - odd)
    else:
        v = [
            r < 5 + (6 - 2 * odd) * (1 - t)**1.5,
            (r < 7.5 + 4 * (1 - t)) & (r > 4 + 2.5 * (1 - t)),
            (r < 11.9 - odd) & (r > 7.2 + 3.4 * t) & (t < .72),
            (t * r < 1.7) & (r > 10.2 - 2 * odd) & (r < 12 - 2 * odd)][k]
    m = v.copy()
    m[1:] |= v[:-1]
    m[:-1] |= v[1:]
    m[:, 1:] |= v[:, :-1]
    m[:, :-1] |= v[:, 1:]
    return v, m

for k in range(4):
    A[f'boom{k}'] = burst(k)
for k in range(2):
    A[f'hit{k}'] = burst(k, 16)

def item(kind):
    f = Fig()
    c = (12, 8)
    f.ell(c, (7.4, 7.4))
    f.ell(c, (6.3, 6.3), 0, 0)
    if kind == 'wing':
        for s in (-1, 1):
            for j in range(3):
                f.limb([(12 + s * .6, 10.5), (12 + s * (4.6 - j * 1.1), 4.2 + j * 2.2)], .8, .6,
                       1, .1)
    if kind == 'ember':
        f.ell((12, 9.6), (3.1, 2.7))
        f.limb([(11.4, 8.4), (12.8, 5.8), (11.9, 3.9)], 1.9, .4)
        f.ell((12, 10), (1.2, 1.1), 0, 0)
    if kind == 'haste':
        for x in (8.4, 12):
            f.limb([(x, 4.6), (x + 3.2, 8), (x, 11.4)], .75, .75)
    if kind == 'tank':
        f.ell((12, 8.2), (3.9, 3.9))
        f.ell((10.7, 7), (1, 1), 0, 0)
    v, m = (q[:16].copy() for q in f.out())
    # a cape open to the wind, held by its cords
    marks = {
        'cape':
        '..#####..|.#######.|##.###.##|#...#...#|.#..#..#.|..#.#.#..|...###...|....#....',
        'snuff':
        '.........|#.......#|##.....##|.##...##.|..#####..|.#..#..#.|#...#...#|.........'
    }  # an eye that closed
    if kind in marks:
        for y, l in enumerate(marks[kind].split('|')):
            for x, c in enumerate(l):
                v[4 + y, 8 + x] |= c == '#'
    return v, m

for k in ('wing', 'ember', 'haste', 'tank', 'cape', 'snuff'):
    A[k] = item(k)

def salt(step, bow=0):
    """One of the moths, turned to salt: Alva's shape with nobody in the hood. step -1 stands on its plinth."""
    f = Fig()
    w = step >= 0
    x = 12 + w * (.6 - 1.2 * step)
    hy = 8.4 + w * .6 + bow
    # one feeler is broken
    for s in (-1, 1):
        f.limb([(x + s * 1.5, hy - 3),
                (x + s * 2.4, hy - 5.6)] + ([(x + s * 4.6, hy - 6.4)] if s < 0 else []), .6, .6,
               1, .8)
    f.poly([(x - 2.4, hy + 3.2), (x + 2.6, hy + 3.2), (x + 4.6 + w * (1 - step) * 1.4, 24.4),
            (x - 4.8 - w * step * 1.4, 24.4)])
    if w:
        for a, l in ((-1, step), (1, 1 - step)):
            f.limb([(12 + a * 2.6, 24.6), (12 + a * 3.0 + l * 2.2 - 1, 26.6 - l * .8)], 1.5,
                   1.2)
        # it feels its way
        f.limb([(x + 1.5, hy + 6), (x + 5.2, hy + 6.4 + step), (x + 8.6, hy + 5.4 - step)], 1.1,
               .9)
        for k in (-1.1, 0, 1.1):
            f.limb([(x + 8.4, hy + 5.4 - step + k), (x + 10.0, hy + 5.2 - step + k * 1.7)], .42,
                   .35, 1, .5)
    else:
        f.limb([(x - 2.6, hy + 6), (x + .6, hy + 9.4), (x + 2.6, hy + 6)], 1.0, 1.0)
        f.poly([(5, 24), (19, 24), (20.4, 27.6), (3.6, 27.6)])
        f.limb([(5, 25.9), (19, 25.9)], .3, .3, 0, 0)
    f.ell((x, hy), (4.4, 4.1))
    f.ell((x + 1.0, hy + .6), (2.7, 2.4), 0, 0)
    # cracks
    for q in ([(x - 3, hy - 2), (x - 1.8, hy - .2), (x - 2.8, hy + 1.6)], [(x - 1.4, hy + 7.5),
                                                                           (x + .2, hy + 10),
                                                                           (x - 1.0, hy + 12.5),
                                                                           (x + .4, hy + 15)]):
        f.limb(q, .34, .34, 0, 0)
    return f.out()

def moth(k):
    """A small moth: wings up, wings down, a ring on each."""
    f = Fig()
    for s in (-1, 1):
        if k:
            f.ell((12 + s * 6.0, 9.4), (4.6, 3.0), 1, .95, s * .45)
            f.ell((12 + s * 4.0, 12.2), (2.5, 2.1), 1, .8)
            c = (12 + s * 6.8, 9.8)
        else:
            f.ell((12 + s * 5.8, 5.0), (4.9, 3.6), 1, .95, -s * .75)
            f.ell((12 + s * 4.6, 10.0), (3.1, 2.3), 1, .8, s * .4)
            c = (12 + s * 6.4, 4.6)
        f.ell(c, (1.75, 1.75), 0, 0)
        f.ell(c, (.75, .75), 1, 0)
        f.limb([(12 + s * .6, 5.6 + k), (12 + s * 2.4, 2.6 + k)], .4, .4, 1, .6)
    f.limb([(12, 6.4 + k), (12, 12.6)], 1.6, .8)
    f.ell((12, 6 + k), (1.6, 1.5))
    for x in (-.6, .6):
        f.ell((12 + x * 1.1, 5.8 + k), (.45, .6), 0, 0)
    return tuple(q[:16] for q in f.out())

def spin(k):
    """The clockwork spider: a key on its back, one eye below, legs that open and close."""
    f = Fig()
    f.limb([(12, 0), (12, 3)], .5, .5, 1, .6)
    y = 8.2
    for s in (-1, 1):
        for a, b, c in (((5.4, -3.4), (9.6, -1.4 + k * 1.4), (10.4, 3.4 - k * 1.2)),
                        ((4.6, 2.8), (7.6, 3.6 + k * .6), (6.6 - k * 1.6, 7.0))):
            f.limb([(12 + s * 2, y), *((12 + s * p[0], y + p[1]) for p in (a, b, c))], .75, .45,
                   1, .7)
        f.ell((12 + s * (1.9 - k * 1.0), 2.6), (1.7 - k * .6, 1.4), 1, .7)  # the key turns
    f.ell((12, y), (4.4, 4.0))
    f.ell((12, y + .9), (2.3, 2.0), 0, 0)
    f.ell((12, y + 1.1), (1.0, 1.0), 1, 0)
    return tuple(q[:16] for q in f.out())

def cog(s):
    """A wheel of seven teeth, turned by a quarter of a tooth for each of its four places."""
    f = Fig()
    c = (12, 8)
    n = 7
    for i in range(n):
        a = 360 / n * (i - s / 4)
        f.limb([P(c, a, 4.5), P(c, a, 7.1)], 1.35, 1.1)
    f.ell(c, (5.7, 5.7), 1, .3)
    f.ell(c, (2.6, 2.6), 0, 0)
    return tuple(q[:16] for q in f.out())

def falena(w, h, scale=1, fold=1, lift=0, down=0):
    """Falena, who eats light: her left half, w by h, and the axis is on its right. A ring in
    a ring on each wing, like the lens. fold: how wide the wings are; lift: how far up."""
    k = 6
    yy, xx = np.mgrid[0:h * k, 0:w * k]
    I = lambda q, *p: np.interp(q, *zip(*p))
    a = (w - (xx + .5) / k) / scale  # from the axis
    b = ((yy + .5) / k - down) / scale
    x = 32 - a / fold
    y = b + lift * a / fold / 32
    lead = I(x, (0, 5), (3, 1.5), (10, 3.5), (20, 13), (32, 27))
    hem = I(x, (0, 6), (3, 17), (7, 28), (12, 33), (32, 37))
    up = (y > lead) & (y < hem + .9 * np.sin(x * 1.5)) & (x > 0)
    top = I(x, (0, 42), (4, 37), (12, 35), (32, 36))
    low = I(x, (0, 44), (3, 53), (7, 62), (10, 62.5), (13, 55), (20, 53), (32, 42))
    dn = (y > top) & (y < low) & (x > .6)
    v = up | dn
    r = np.hypot((x - 13) / 1.05, y - 18)
    q = np.hypot(x - 13, (y - 44) * 1.1)
    for i, o in ((6.6, 7.9), (2.6, 4.6)):
        v &= ~((r > i) & (r < o))
    v &= ~((q > 3.6) & (q < 5))
    v &= ~(q < 1.5)
    v &= ~(up & (np.abs(y - (lead + 3.0)) < .55) & (r > 8))  # a rim
    for t in (0, .42, .84):  # veins, from the root
        d = np.abs((x - 32) * np.sin(t) + (y - 31) * np.cos(t))
        v &= ~(up & (d < .5) & (r > 9) & (x < 27))
    for m in (38, 46):
        d = np.abs(y - (34 + (m - 34) * (32 - x) / 32 * 1.5))
        v &= ~(dn & (d < .5) & (q > 6))

    def put(v, d, gap=1.3):  # a shape, and the dark round it
        return v & ~(d < gap) | (d < 0)

    ell = lambda cy, p, q: (np.hypot(a / p, (b - cy) / q) - 1) * min(p, q)
    tail = a - I(b, (34, 5.2), (44, 4.4), (54, .6))
    v = put(v, np.where((b > 33) & (b < 54), tail, 9))
    for t in (39, 42.5, 46, 49.5):
        v &= ~((np.abs(b - t) < .65) & (a < 4.8))
    v = put(v, ell(31, 6.4, 5.6))
    comb = lambda q: I(q, (4, 13), (8, 9.5), (13, 5.5), (20, 2.5))
    v = put(v, np.where((b > 4) & (b < 20), np.abs(a - comb(b)), 9) - 1, 1.2)
    v = put(v, ell(23.5, 7.2, 6.2))
    eye = np.hypot(a - 3.7, (b - 23.8) * .95)
    return (v & (eye >= 3) | (eye < 1.35)).reshape(h, k, w, k).mean((1, 3)) > .5

# perched, half shut and open; in the air, as she beats: up twice in four
WINGS = falena(32, 64, 1, .62, 9), falena(32, 64)
FLIES = [np.hstack([v, v[:, ::-1]]) for v in (falena(24, 40, .68), falena(24, 40, .68, .68, 14, 4),
                                              falena(24, 40, .68, .9, -12, -2))]

def sing():
    """The statue on its plinth, head back, its whole face one open mouth."""
    f = Fig()
    x, y = 12, 8.0
    for s in (-1, 1):
        f.limb([(x + s * 2.4, y - 2.4), (x + s * 4.6, y - 4.6),
                (x + s * (7.4 + (s < 0)), y - 5.0)], .6, .6, 1, .8)
    f.poly([(x - 2.6, y + 3.2), (x + 2.6, y + 3.2), (x + 4.6, 24.4), (x - 4.6, 24.4)])
    # hands held out, open
    for s in (-1, 1):
        f.limb([(x + s * 2.4, y + 6), (x + s * 6.2, y + 8.6), (x + s * 7.6, y + 5.0)], 1.0, .9)
    f.poly([(5, 24), (19, 24), (20.4, 27.6), (3.6, 27.6)])
    f.limb([(5, 25.9), (19, 25.9)], .3, .3, 0, 0)
    f.ell((x, y), (4.6, 4.4))
    f.ell((x, y + .6), (2.5, 3.0), 0, 0)
    f.limb([(x - 1.4, y + 8), (x + .2, y + 10.5), (x - 1.0, y + 13), (x + .4, y + 15)], .34,
           .34, 0, 0)
    return f.out()

def urchin(k):
    """A knot of salt all points, long and then short."""
    f = Fig()
    c = (12, 8)
    for i in range(12):
        a = i * 30 + 15
        r = (7.6, 5.9)[k] + (i % 2) * (0, 1.0)[k]
        e = P(c, a, r)
        e = (12 + (e[0] - 12) * 1.42, e[1])
        f.limb([c, e], 1.7, .3, 1, .5)
    f.ell(c, (5.4, 4.2))
    f.poly([(12, 5.4), (14.6, 8), (12, 10.6), (9.4, 8)], 0, 0)
    f.poly([(12, 6.8), (13.2, 8), (12, 9.2), (10.8, 8)], 1, 0)
    return tuple(q[:16] for q in f.out())

def crab(s):
    """A crab in a shell of salt, wider than tall. Its four places are its steps."""
    f = Fig()
    y = 9.4
    for q in (-1, 1):
        for i in range(3):
            o = np.sin((s / 4 + i / 3 + (q > 0) * .5) * 2 * np.pi)
            f.limb([(12 + q * (3 + i), y + 1), (12 + q * (6.2 + i * 1.5), y + .4 + i * .5),
                    (12 + q * (6.6 + i * 1.7) + o * 1.1, 15.2)], .7, .45, 1, .5)
        # claws up
        f.limb([(12 + q * 5, y - 1), (12 + q * 8.6, y - 3.0), (12 + q * 7.8, y - 5.6)], .9, .8)
        f.ell((12 + q * 8.0, 2.9), (2.4, 2.2), 1, .7)
        f.limb([(12 + q * 7.4, .2), (12 + q * 7.8, 3.0)], .55, .4, 0, 0)
    f.poly([(12 - 6.4, y + 1.6), (12 - 4.2, y - 3.4), (12, y - 4.6), (12 + 4.2, y - 3.4),
            (12 + 6.4, y + 1.6), (12, y + 3.6)])
    f.limb([(12, y - 4), (12, y + 1)], .35, .35, 0, 0)
    for q in (-1, 1):
        f.limb([(12 + q * .4, y - 1), (12 + q * 4.4, y + .6)], .35, .35, 0, 0)
    return tuple(q[:16] for q in f.out())

def drop():
    """Oil: a point above, a belly below, one glint."""
    f = Fig()
    f.limb([(12, .6), (12, 3.4)], .5, 1.6)
    f.ell((12, 5.4), (2.7, 2.7))
    f.ell((11.1, 5.2), (.6, 1.0), 0, 0)
    return tuple(q[:9] for q in f.out())

def bellows(k):
    """A bellows on the floor, full or pressed flat, a mouth on each side."""
    f = Fig()
    top = 2.2 + k * 6.6
    n = 4
    h = (13.4 - top) / n
    for i in range(n):
        y = top + h * i
        f.poly([(6.4, y + h * .5), (8.4, y), (15.6, y), (17.6, y + h * .5), (15.6, y + h),
                (8.4, y + h)], 1, .5)
    for i in range(1, n):
        f.limb([(8.0, top + h * i), (16.0, top + h * i)], .3, .3, 0, 0)
    f.limb([(6.4, top), (17.6, top)], .9, .9)
    f.limb([(4, 14.8), (20, 14.8)], .9, .9)
    for s in (-1, 1):
        f.limb([(12 + s * 7, 12.8), (12 + s * 10.6, 12.2)], .9, 1.3)
    return tuple(q[:16] for q in f.out())

def stove(s):
    """A stove on two legs, its door a grate, its chimney tall and bent. It strides."""
    f = Fig()
    t = np.sin((s / 4) * 2 * np.pi)
    y = .5 * abs(t)
    for q in (-1, 1):
        f.limb([(11 + q * 3, 10.5), (11 + q * 3.4 + q * t * 2.2, 14.6)], 1.0, .8)
        f.limb([(11 + q * 3.4 + q * t * 2.2, 15), (13 + q * 3.4 + q * t * 2.2, 15)], .7, .7, 1,
               .6)
    f.limb([(7.6, 5), (7.6, 1.4), (4.2, 1.2)], 1.1, 1.1, 1, .7)
    f.poly([(5, 4.4 + y), (17, 4.4 + y), (18, 11.4 + y), (4, 11.4 + y)])
    f.limb([(4.2, 4.6 + y), (17.8, 4.6 + y)], .7, .7, 1, 0)
    f.poly([(9.6, 6.4 + y), (16, 6.4 + y), (16.4, 10.4 + y), (9.6, 10.4 + y)], 0, 0)
    for i in (0, 2.4):
        f.limb([(11.8 + i, 6.6 + y), (11.8 + i, 10.2 + y)], .4, .4, 1, 0)
    return tuple(q[:16] for q in f.out())

def eyes():
    """Two eyes and nothing else."""
    f = Fig()
    for s in (-1, 1):
        f.limb([(12 + s * 2.6, 4.8), (12 + s * 6.0, 4.0), (12 + s * 9.6, 2.0)], 1.9, .5)
        f.ell((12 + s * 5.4, 4.0), (.75, 1.7), 0, 0)
    return tuple(q[:8] for q in f.out())

def blind(s):
    """The pale moth: no eyes, long combs to hear with, narrow wings that beat as it goes."""
    f = Fig()
    h = (3.2, 7.0, 12.6, 8.6)[s]
    for q in (-1, 1):
        f.poly([(12 + q * 1.0, 7.2), (12 + q * 10.8, h), (12 + q * 9.0, h + 2.6),
                (12 + q * 1.0, 11.0)][::q], 1, .7)
        f.limb([(12 + q * .6, 5.4), (12 + q * 2.2, 2.0), (12 + q * 4.4, .6)], .5, .4, 1, .6)
    f.limb([(12, 6.0), (12, 13.6)], 1.8, .7)
    f.limb([(10.6, 9.4), (13.4, 9.4)], .3, .3, 0, 0)
    f.limb([(11, 11.4), (13, 11.4)], .3, .3, 0, 0)
    return tuple(q[:16] for q in f.out())

# The Choir: two of salt by the walls, the third behind the bell. A mouth fills two cells by two, so it can be lit alone.
def singer(k):
    """32 wide, 48 or 56 high: low and broad, slender, crowned. Their robes are organ pipes."""
    S = 6
    h = 56 if k == 2 else 48
    yy, xx = np.mgrid[0:h * S, 0:32 * S]
    x = (xx + .5) / S - 16
    y = (yy + .5) / S
    I = lambda *p: np.interp(y, *zip(*p))
    fy = 8 if k == 0 else 0
    top = 8 if k == 2 else 3 if k == 1 else 1
    w = (I((top, 0), (top + 2, 5), (7, 9), (16, 12.6), (30, 13), (h - 9, 14.6),
           (h, 15.4)), I((top, 0), (6, 4), (10, 8), (20, 8.6), (26, 7.4), (30, 9.4), (h, 11.4)),
         I((top, 0), (10, 6), (14, 9.4), (22, 9.4), (27, 8), (31, 11), (h, 13.6)))[k]
    v = np.abs(x) < w
    rim = np.abs(x) < w - 1.5
    if k == 2:  # five rays
        for a in (-62, -31, 0, 31, 62):
            t = np.radians(a)
            u = x * np.cos(t) + (y - 15) * np.sin(t)
            r = x * np.sin(t) - (y - 15) * np.cos(t)
            v |= (np.abs(u) < np.clip((14.5 - r) * .32, 0, 1.5)) & (r > 9)
    # feelers, laid back
    if k == 1:
        v |= (np.abs(np.abs(x) - 5.6 - np.clip(9 - y, 0, 9) * .35) < 1.0) & (y > 1) & (y < 10)
    face = np.hypot(x / 6.9, (y - 16 - fy) / 7.6)
    v &= ~((face < 1.12) & (face > .93))
    v &= ~((face < .93) & (y < 30 + fy))
    # the mouth, full of light when it sings
    v |= np.hypot(x / 3.4, (y - 19 - fy) / (3.6 if k else 2.9)) < 1
    for s in (-1, 1):
        v |= (np.abs(np.hypot(x - s * 3.7, y - 9.6 - fy) - 2.3) < .62) & (y > 10 + fy
                                                                          )  # eyes shut
    n = (3.7, 4.4, 4.0)[k]
    q = np.abs((x / n + .5 * (k == 1)) % 1 - .5) * n
    low = I((0, 99), (28, 99), (28.1, 1), (h, 1))
    # pipes, longest in the middle
    foot = 31 + fy * .55 + np.abs(np.round(x / n -
                                           (.5 if k == 1 else 0))) * (2.2 if k != 1 else 3)
    v &= ~((q > n / 2 - .55) & (y > foot - 2) & (y < h - 3))
    v &= ~((np.abs(y - foot - 1.2) < .7) & (q < n / 2 - 1) & (y < h - 3))
    v &= ~(np.abs(y - h + 3) < .6)
    return v.reshape(h, S, 32, S).mean((1, 3)) > .5

def tower():
    """The bell, 80 by 56, with its clapper."""
    S = 6
    yy, xx = np.mgrid[0:56 * S, 0:80 * S]
    x = np.abs((xx + .5) / S - 40)
    y = (yy + .5) / S
    w = np.interp(y, (7, 9, 13, 22, 34, 42, 47, 50), (0, 11, 16.5, 19.5, 22.5, 28, 35, 38.5))
    v = (x < w) & (y > 7) & (y < 50)
    for a, b in ((13.5, 14.6), (17, 17.8), (38, 39.2), (41.4, 42.2), (46.4, 47.2)):
        v &= ~((y > a) & (y < b))
    v &= ~((x < w - 3) & (x > w - 4.1) & (y > 18) & (y < 37.6))  # a line inside its edge
    r = np.hypot(x, y - 28)
    v &= ~((r > 6.4) & (r < 7.6))
    v &= ~((r > 2.4) & (r < 4))  # a ring in a ring
    v |= (np.hypot(x, y - 51) < 4.4) & (y > 50.8)
    v |= (np.abs(np.hypot(x, y - 3.6) - 3.3) < 1.1)
    return v.reshape(56, S, 80, S).mean((1, 3)) > .5

def wave():
    f = Fig()
    f.ell((12, 8), (3.6, 7.6))
    f.ell((12, 8), (1.9, 5.6), 0, 0)
    return tuple(q[:16] for q in f.out())

CHOIR = {'wave': wave()}

def flea(k):
    """A flea of the deep: all hind legs, folded high, then stretched below it."""
    f = Fig()
    y = (9.6, 5.4)[k]
    for s in (-1, 1):
        if k:
            f.limb([(12 + s * 2.6, y + 1.6), (12 + s * 7.0, y + 3.6), (12 + s * 5.0, y + 7.0),
                    (12 + s * 9.0, y + 10.0)], 1.2, .5, 1, .8)
        else:
            f.limb([(12 + s * 3.0, y + 1.0), (12 + s * 9.4, y - 7.6), (12 + s * 7.6, y + 3.0),
                    (12 + s * 10.6, y + 5.6)], 1.3, .6, 1, .8)
        f.limb([(12 + s * 2.0, y + 3.0), (12 + s * 3.4, y + 5.8 - k)], .6, .4, 1, .4)
        f.limb([(12 + s * 1.0, y - 3.4), (12 + s * 3.0, y - 5.4)], .4, .3, 1, .4)
    f.ell((12, y), (4.6, 4.0))
    f.limb([(8.4, y + 1.4), (12, y + 2.6), (15.6, y + 1.4)], .35, .35, 0, 0)
    f.ell((12, y - 1.0), (1.6, 1.4), 0, 0)
    return tuple(q[:16] for q in f.out())

def lamp(lit):
    """The lamp that keeps your place: a round glass on a foot, hung or stood."""
    f = Fig()
    f.limb([(12, .8), (12, 2.4)], .5, .5)
    f.limb([(9.6, 3.0), (14.4, 3.0)], .7, .7)
    f.ell((12, 8), (5.2, 4.7))
    f.ell((12, 8), (4.1, 3.6), 0, 0)
    if lit:
        f.ell((12, 8), (2.3, 2.3), 1, 0)
        for a in range(8):
            if a % 4 != 2:
                f.limb([P((12, 8), a * 45, 8.0 if a % 2 else 7.4),
                        P((12, 8), a * 45, 9.6)], .5, .4, 1, .5)
    else:
        f.limb([(12, 9.4), (12, 11)], .5, .5, 1, 0)
    f.limb([(12, 13), (12, 13.6)], 2.0, 2.0)
    f.limb([(8, 15), (16, 15)], .8, .8)
    return tuple(q[:16] for q in f.out())

# The creatures, and the lamps that keep your place or set a mark.
WATCH = {
    'salt': salt(-1), 'salt0': salt(0), 'salt1': salt(1), 'moth0': moth(0), 'moth1': moth(1),
    'lamp0': lamp(0), 'lamp1': lamp(1), 'spin0': spin(0), 'spin1': spin(1), 'wheel': cog(0),
    'sing': sing(), 'urch0': urchin(0), 'urch1': urchin(1), 'crab': crab(0), 'drop': drop(),
    'bell0': bellows(0), 'bell1': bellows(1), 'stove': stove(0), 'eyes': eyes(), 'blind':
    blind(0), 'flea0': flea(0), 'flea1': flea(1)
}
# each of their four places is a step
TURN = dict(wheel=cog, crab=crab, stove=stove, blind=blind)
if __name__ == '__main__':
    A |= WATCH
    n = list(A)
    im = np.full((6 * 32, 10 * 28, 3), 40, 'uint8')
    for i, k in enumerate(n):
        v, m = A[k]
        y, x = (i // 10) * 32 + 2, (i % 10) * 28 + 2
        h = v.shape[0]
        t = im[y:y + h, x:x + 24]
        t[:] = (0, 0, 90)
        t[m] = 0
        t[v] = 255
    Image.fromarray(im).resize((10 * 28 * 6, 6 * 32 * 6), 0).save('build/actors.png')
