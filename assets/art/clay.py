# Bodies for the bosses, made of soft shapes.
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

    def torn(s, q, on=1):
        """A shape of any outline, points and bays."""
        v = np.zeros(s.x.shape, bool)
        for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
            if ay != by: v ^= ((ay > s.y) != (by > s.y)) & (s.x < (bx - ax) * (s.y - ay) / (by - ay) + ax)
        s.put(np.where(v, -1., 9.), on)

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
        if not s.wide:  # in 18 dots it takes three columns, wherever it is
            x = np.flatnonzero(v.any(0))
            if x[0] < 4 or x[-1] > 21: print('too wide', x[0], x[-1])
            m[:, :4] = m[:, 22:] = 0
        return v, m
