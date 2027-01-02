# The singer of THE BELL and the bell. She is salt, old and heavy: a train that drags behind
# her, a thin neck, and a throat that fills before every note. Drawn to the right.
import numpy as np
from actors import edge

K, W = 8, 24

class Clay:
    """Shapes in dots, drawn large and reduced. What is put later cuts a dark line round itself."""
    def __init__(s, h, at=0):
        s.h = h
        s.at, s.wide = at, False
        y, x = np.mgrid[0:h * K, 0:W * K]
        s.x, s.y = (x + .5) / K - at, (y + .5) / K
        s.v = np.zeros(s.x.shape, bool)
        s.m = s.v.copy()
        s.late = []

    def put(s, d, on=1, line=.9):
        s.v[d < line] = 0
        s.m |= d < line
        s.v[d < 0] = on

    def ell(s, x, y, a, b, on=1, line=.9, rot=0):
        c, n = np.cos(rot), np.sin(rot)
        p, q = s.x - x, s.y - y
        p, q = p * c + q * n, q * c - p * n
        s.put((np.hypot(p / a, q / b) - 1) * min(a, b), on, line)

    def limb(s, pts, ra, rb=None, on=1, line=.9):
        rb = ra if rb is None else rb
        d = np.full(s.x.shape, 99.)
        n = len(pts) - 1
        for i, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])):
            dx, dy = bx - ax, by - ay
            t = np.clip(((s.x - ax) * dx + (s.y - ay) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
            d = np.minimum(d, np.hypot(s.x - ax - t * dx, s.y - ay - t * dy) - ra - (rb - ra) * (i + t) / n)
        s.put(d, on, line)

    def poly(s, q, on=1, line=.9):
        d = np.full(s.x.shape, -99.)
        for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
            dx, dy = bx - ax, by - ay
            d = np.maximum(d, ((s.x - ax) * dy - (s.y - ay) * dx) / np.hypot(dx, dy))
        s.put(d, on, line)

    def line(s, *p):
        """One dot wide, over all the rest."""
        s.late.append(p)

    def out(s, cut=.5):
        f = lambda q: q.reshape(s.h, K, W, K).mean((1, 3))
        v = f(s.v) > cut
        for on, pts in s.late:
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                n = max(abs(bx - ax), abs(by - ay), 1)
                for i in range(int(n) + 1):
                    y, x = round(ay + (by - ay) * i / n), round(ax + (bx - ax) * i / n) + s.at
                    if 0 <= y < s.h and 0 <= x < W: v[y, x] = on
        m = edge(v) | (f(s.m) > .45)
        if s.h == TALL and not s.wide:  # in 18 dots she takes three columns, wherever she is
            x = np.flatnonzero(v.any(0))
            assert x[0] >= 4 and x[-1] <= 21, (x[0], x[-1])
            m[:, :4] = m[:, 22:] = 0
        return v, m

TALL = 28

def side(head=(14, 7), lean=0, sac=1.5, mouth=0, train=0, foot=0, hands=None, eye=1, sink=0, at=2):
    """head: where; lean: her back; sac: how full the throat is; mouth: how open; foot: the one before; at: dots to the right."""
    c = Clay(TALL, at)
    hx, hy = head
    b = 11 + sink
    # the train, in folds, and the gown
    c.poly([(3 - train, 26.6), (6 + lean, b + 4), (11 + lean, b + 4), (11, 27.6), (3 - train, 27.8)])
    c.poly([(6.5 + lean, b + 1), (9 + lean, b - 1.5), (13 + lean, b - 1), (14.5 + lean * .6, b + 6), (16 + foot, 27.8), (6, 27.8)])
    for i in (0, 1) if not sink else ():
        c.line(0, [(9 + i * 3 + lean * .5, b + 7 + i * 2), (8 + i * 4 + foot * i * .6, 27)])
    # the throat
    nx, ny = (hx + 9.8 + lean) / 2 + .6, (hy + b) / 2 + 1
    c.limb([(10 + lean, b + 1), (hx - .5, hy + 2)], 2, 1.7)
    if sac > 1.6:
        x, y = nx + sac * .75, ny + 2 + sac * .2
        c.ell(x, y, sac, sac * .95)
        c.ell(x, y, sac - 1.15, sac * .95 - 1.15, 0, 0)
        c.limb([(x - sac * .35, y - sac * .35), (x - sac * .1, y - sac * .5)], .4, .4, 1, 0)
    # the crown: three needles of salt, blown back
    for a, l in ((-3, 4), (-1, 5), (1, 4)):
        x = int(hx) + a
        c.line(1, [(x, hy - 2), (x - (l > 4), hy - 2 - l)])
    c.ell(hx, hy, 4.1, 3.7)
    # the face is a hollow, with one eye in it, and the mouth a ring
    c.ell(hx + 1.5, hy - .5, 2.2, 1.7, 0, 0)
    if eye: c.ell(hx + 1.9 + .4 * (eye > 1), hy - .5 - .8 * (eye > 1), .75, .75, 1, 0)
    if mouth:
        c.ell(hx + 3.2, hy + 2.2, 1.4 + mouth, 1.5 + mouth)
        c.ell(hx + 3.6, hy + 2.2, .5 + mouth, .6 + mouth, 0, 0)
    for h in hands or ():
        c.limb([(10 + lean, b + 2), *h], 1.0, .9)
    return c.out()

def front(up=0, mouth=1.2, arms=0):
    """She turns to us: the train on both sides, two eyes."""
    c = Clay(TALL)
    c.wide = arms
    b = 11
    c.poly([(4.6, 27.8), (8.5, b), (15.5, b), (19.4, 27.8)])
    for i in (-2, -1, 0, 1, 2):
        if i % 2: c.line(0, [(11.5 + i * 2, b + 9), (11.5 + i * 4, 27)])
    for s in (-1, 1):
        if arms: c.limb([(12 + s * 3, b + 2), (12 + s * 7.5, b + 1), (12 + s * 10, b + 1 - arms)], 1.1, .8)
        else: c.limb([(12 + s * 3.4, b + 2), (12 + s * 4.6, b + 6), (12 + s * 1.2, b + 8)], 1.1, .9)
    y = 7 - up
    for a, l in ((-4, 3), (-2, 4), (0, 5), (1, 4), (3, 3)):
        c.line(1, [(12 + a, y - 2), (12 + a + (a < -2) * -1 + (a > 2), y - 2 - l)])
    c.ell(12, y, 4.4, 3.9)
    for s in (-1, 1):
        c.ell(12 + s * 1.9, y - .8, 1.4, 1.3, 0, 0)
        c.ell(12 + s * 1.7, y - .7, .55, .55, 1, 0)
    c.ell(12, y + 3.4, 1.3 + mouth, 1.2 + mouth)
    c.ell(12, y + 3.4, .3 + mouth, .3 + mouth, 0, 0)
    return c.out()

SINGER = {
    'sang0': side(),                                            # she breathes
    'sang1': side(head=(14, 7.6), sac=2.4),
    'sang2': side(head=(15, 7.2), lean=1, foot=2.5, train=-1),    # a step, and what drags
    'sang3': side(head=(13.6, 8), lean=-.5, foot=-1, train=1),
    'sang4': side(head=(11.6, 7), lean=-1.4, sac=4.8, foot=-1, at=1),    # full
    'sang5': side(head=(16, 9.4), lean=1.6, sac=0, mouth=1.5, eye=0, foot=1, train=-1, at=0),  # the note
    'sang6': side(head=(15.6, 12.6), lean=1.2, sac=0, eye=0, sink=2.5, train=1),  # spent
    'sang7': side(head=(11.4, 8.4), lean=-2, sac=0, eye=0, foot=-1, hands=([(15, 12), (15.4, 8.6)], [(16.4, 13), (12.6, 6.6)])),
    'sang8': side(head=(11.8, 7.6), lean=-1.4, sac=0, mouth=.4, eye=2, hands=([(16, 10), (17.5, 4)], [(5, 10), (4.4, 4.5)])),
    'sang9': front(),
    'sang10': front(1, 2, 5),
}

def bell(tilt=0, crack=0):
    """24 by 32, hung from the middle of its top; tilt is how far its lip has swung."""
    c = Clay(32)
    c.x = c.x - (c.y / 32 - .5) * tilt
    x, y = np.abs(c.x - 12), c.y
    w = np.interp(y, (3, 5, 9, 17, 23, 27, 29), (1, 4.4, 6, 6.8, 7.8, 9.6, 10))
    c.put(np.where((y > 3) & (y < 29), x - w, 9))
    c.put(np.where((y > 9) & (y < 23), x - w + 1.3, 9), 0, 0)
    c.put(np.where((y > 24.2) & (y < 25.2), x - w + .9, 9), 0, 0)
    c.put(np.abs(np.hypot(c.x - 12, y - 1.9) - 1.5) - .55)
    c.put(np.abs(np.hypot(c.x - 12, y - 15) - 2.9) - .6)
    c.ell(12, 30, 1.9, 1.6)
    at = lambda *q: [(a + (b / 32 - .5) * tilt, b) for a, b in q]
    for d, l in ((0, ((17, 29), (16, 25), (17, 23))), (1, ((17, 23), (15, 20), (17, 17), (15, 14), (16, 11)))) * (crack > 0) + (
            (0, ((5, 29), (7, 25), (6, 23))), (1, ((6, 23), (8, 20), (6, 17), (9, 13), (8, 10))), (0, ((8, 10), (10, 6), (9, 4)))) * (crack > 1):
        c.line(d, at(*l))
        if not d: c.line(d, [(a + 1, b) for a, b in at(*l)])
    return c.out()

BELL = {f'toll{i}': bell(0, i) for i in range(3)} | {f'swing{i}{s}': bell(t, i) for i in range(3) for s, t in (('', 5), ('_l', -5))}

if __name__ == '__main__':
    from PIL import Image
    L = list((SINGER | BELL).items())
    im = np.zeros((3 * 36, 9 * 28, 3), 'u1') + 30
    for i, (k, (v, m)) in enumerate(L):
        y, x = i // 9 * 36 + 2, i % 9 * 28 + 2
        h = len(v)
        t = np.zeros((32, 24, 3), 'u1')
        t[32 - h:][v] = (0, 255, 255) if h == 28 else (80, 80, 255)
        im[y:y + 32, x:x + 24] = t
    Image.fromarray(im).resize((9 * 28 * 6, 108 * 6), 0).save('/tmp/singer.png')
