# Six kinds of stone, each a picture of 128x64. Past its right side it goes on 32 lines
# lower, so a floor as wide as the room never shows the same stone twice.
# Here a stone is worked 256 wide, twice itself; pack() keeps the left half.
# The Spectrum lays it over the solid cells of a room. lay() here is what it does.
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

W, H = 256, 64
yy, xx = np.mgrid[0:H, 0:W]
B = np.tile(
    np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32,
    (H // 4, W // 4))

def twice(a):
    return np.hstack([a, np.roll(a, 32, 0)])

def both(p):
    return np.concatenate([p, (p + (32, 128)) % (H, W)])

def noise(s, seed):
    n = gaussian_filter(twice(np.random.default_rng(seed).standard_normal((H, W // 2))),
                        s,
                        mode='wrap')
    return n / n.std()

def grad(h):
    return (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2, (np.roll(h, -1, 1) -
                                                        np.roll(h, 1, 1)) / 2

def light(h, rough=.8):
    gy, gx = grad(h)
    return np.clip((.55 * gx + .75 * gy + .62) / np.sqrt(gx**2 + gy**2 + rough), 0, 1.3)

def cells(p, w=(1, 1)):
    """Nearest stone and how far its edge is, on a torus."""
    q = np.concatenate([p + (a * H, b * W) for a in (-1, 0, 1) for b in (-1, 0, 1)])
    w = np.array(w, float)
    d, i = cKDTree(q * w).query(np.stack([yy.ravel(), xx.ravel()], 1) * w, k=2)
    return (d[:, 1] - d[:, 0]).reshape(H, W), (i[:, 0] % len(p)).reshape(H,
                                                                         W), d[:,
                                                                               0].reshape(H, W)

def blocks(rows, widths, seed):
    """Laid courses, 32 lines of them: distance to the joint, and whose block it is."""
    r = np.random.default_rng(seed)
    e = np.zeros((32, W))
    own = np.zeros((32, W), int)
    y = 0
    k = 0
    for h in rows:
        x = int(r.integers(0, W))
        left = W
        while left > 0:
            w = int(r.choice(widths))
            w = left if left - w < min(widths) else w
            i = np.arange(w)
            j = np.arange(h)[:, None]
            c = (x + i) % W
            e[y:y + h, c] = np.minimum(np.minimum(i + .5, w - i - .5),
                                       np.minimum(j + .5, h - j - .5))
            own[y:y + h, c] = k
            x += w
            left -= w
            k += 1
        y += h
    return np.vstack([e, np.roll(e, 128, 1)]), np.vstack([own, np.roll(own, 128, 1) + k]), k

def yv(o):
    """How far down its own stone a point is."""
    d = np.zeros((H, W))
    run = np.zeros(W)
    for y in range(2 * H):
        run = np.where(o[y % H] == o[(y - 1) % H], run + 1, 0)
        d[y % H] = run
    return d

def watch():  # worn stones, laid in courses
    r = np.random.default_rng(6)
    p = np.array([(j * 10.67 + 5, i * 18.29 + (j % 3) * 6.1) for j in range(6)
                  for i in range(7)]) + r.uniform(-1.7, 1.7, (42, 2))
    p = both(p)
    e, o, d = cells(p, (1.55, 1))
    l = light(np.minimum(e, 3.6) * .9 +
              .2 * noise(1.6, 2)) * (.95 + .5 * r.random(42)[o % 42]) - .018 * yv(o) + .08
    l[e < 1.1] = 0
    return np.clip(l, 0, 1.3)

def pendulum():  # bronze plates, riveted, streaked with green
    e, o, n = blocks((16, 16), (24, 32, 40), 4)
    r = np.random.default_rng(3)
    l = light(np.minimum(e, 3) * .9) * (.85 + .55 * r.random(n)[o % n])
    run = gaussian_filter(
        (twice(np.random.default_rng(8).random(
            (H, W // 2))) > .985) * 1., (6, .8), mode='wrap') * 8
    l = l - .55 * np.clip(run, 0, 1) - .012 * yv(o)
    for k in range(o.max() + 1):
        ys, xs = np.where((o == k) & (e > 4) & (e < 5))  # a rivet in each corner
        if np.ptp(ys) % 32 < 6: continue  # thin ones have none
        X = np.unique(xs)
        X = X if X[-1] - X[0] < 60 else np.sort((X + W // 2) % W) - W // 2
        for cy in (ys.min(), ys.max()):
            for cx in (X[0], X[-1]):
                dy, dx = yy - cy, (xx - cx + W // 2) % W - W // 2
                q = np.hypot(dy, dx)
                l = np.where(q < 3.2, 0, l)
                l = np.where(q < 2, 1.1 - .5 * (dy + dx > 1), l)
        if k % n % 2:
            cy, cx = (ys.min() + ys.max()) / 2, (X[0] + X[-1]) / 2
            R = (ys.max() - ys.min()) / 2 + 1.5
            q = np.hypot(yy - cy, (xx - cx + W / 2) % W - W / 2)
            l = np.where(q < R + 1, 0, l)
            l = np.where(q < R, .25 + .9 * (np.abs(q - R + 1) < 1) + .9 * (q < R * .4), l)
            l = np.where(np.abs(q - R * .4 - 1) < .9, 0, l)
    l[e < 1] = 0
    return np.clip(l, 0, 1.2)

def salt():  # facets
    r = np.random.default_rng(12)
    p = both(np.stack([r.uniform(0, H, 58), r.uniform(0, W // 2, 58)], 1))
    e, o, d = cells(p, (1, 1.25))
    a = r.uniform(0, 2 * np.pi, 58)[o % 58]
    cy, cx = p[o][..., 0], p[o][..., 1]
    Y = (yy - cy + H / 2) % H - H / 2
    X = (xx - cx + W / 2) % W - W / 2
    s = np.sign(np.cos(a) * X + np.sin(a) * Y)
    l = .62 + .30 * r.uniform(-1, 1, 58)[o % 58] + s * .30 - .03 * Y
    l[np.abs(np.cos(a) * X + np.sin(a) * Y) < .6] = 1.1
    l[e < .9] = 0
    return np.clip(l, 0, 1.2)

def press():  # herringbone brick, burnt
    u, v = xx // 8, yy // 8
    k = (u - v) % 4
    i, j = xx % 8, yy % 8
    flat = k < 2
    e = np.where(
        flat, np.minimum(np.minimum(i + 8 * k, 15 - i - 8 * k), np.minimum(j, 7 - j)),
        np.minimum(np.minimum(i, 7 - i), np.minimum(j + 8 * (k == 2), 15 - j - 8 *
                                                    (k == 2)))) + .5
    # each brick's own first cell
    u, v = (u - k * flat) % 32, (v - (k == 2)) % 8
    v = np.where(u > 15, v - 4, v) % 8
    o = u % 16 + 16 * v
    r = np.random.default_rng(4)
    l = light(np.minimum(e + .3 * noise(1.3, 5), 2.5) * .8 + .12 * noise(1, 7))
    l *= .85 + .75 * r.random(128)[o]
    l[e < 1] = 0
    return l

def pitch():  # nothing but rims
    r = np.random.default_rng(7)
    p = both(np.stack([r.uniform(0, H, 26), r.uniform(0, W // 2, 26)], 1))
    e, o, d = cells(p)
    g = light(np.minimum(e, 4) * 1.2, .5)
    l = np.where((e > 1) & (e < 3.2), np.clip(g - .62, 0, 1) * 2.4, 0)
    return l

def nadir():  # stone that has run like water, ring inside ring
    d = np.full((H, W), 1e9)
    for cy, cx in both(np.array([(20, 30), (46, 92), (2, 78), (52, 8)])):
        Y = (yy - cy + H / 2) % H - H / 2
        X = (xx - cx + W / 2) % W - W / 2
        d = np.minimum(d, np.hypot(Y * 1.15, X))
    d = d + 1.3 * noise(5, 9)
    s = np.sin(d * 2 * np.pi / 6.5)
    return np.clip(.45 + .75 * s, 0, 1.1) * np.clip(1.15 - .012 * d, .4, 1)

KINDS = dict(watch=watch, pendulum=pendulum, salt=salt, press=press, pitch=pitch, nadir=nadir)

def cap(k):
    """What lies on top of the stone, where you walk: 16 cells of 8 lines."""
    x, y = np.mgrid[0:8, 0:128][::-1]
    r = np.random.default_rng(21)
    n = gaussian_filter(r.standard_normal(128), 2, mode='wrap')
    n /= n.std()
    bb = B[:8, :128]
    if k == 'watch':
        e = np.minimum(x % 32, (x + 11) % 32)
        l = np.where(y == 0, 1, np.where(y == 1, .0, .85 - .09 * y)) * (e > 0)
        l[7] = 0
    if k == 'pendulum':
        l = np.where(y < 2, 1, 0) + (y >= 3) * (y < 6) * ((x % 8) < 5) * .9  # a rack of teeth
    if k == 'salt':
        h = 3.6 + 1.7 * n
        l = np.where(y < h, 1.1, 0)  # crust
    if k == 'press':
        e = x % 16
        l = np.where(y == 0, 1, np.where(y < 6, .95 - .12 * y, 0)) * (e > 0) * (1 - .25 * (
            (x // 16) % 3 == 1))
    if k == 'pitch':
        l = np.where(y == 0, 1, np.where((y == 2) & (np.sin(x * .4 + n) > .2), 1, 0))
    if k == 'nadir': l = np.where(y == 0, 1, .5 + .75 * np.sin(y * 2 * np.pi / 3.4 + .5 * n))
    return l > bb

#          stone, top. Not used before the rooms of the zone are there
INKS = dict(watch=(1, 5),
            pendulum=(4, 5),
            salt=(5, 5),
            press=(2, 3),
            pitch=(1, 1),
            nadir=(3, 5))
ROCK = '#Lp%&'  # cells that look like rock

# How a ceiling ends in each zone: the last four lines of the stone, two cells wide. It only
# takes stone away, so nothing hangs that could hurt.
HEMS = {
    'watch': '#####......##### ###..........### ##............## ##............##',  # arches
    'pendulum': '################ ######..######.. ######..######.. ######..######..',  # a rack
    'salt': '######.######### .####...#######. ..##.....####... ..#.......##....',  # broken
    'press': '################ ########.####### ########........ ########........',  # bricks
    'pitch': '################ #.####.########. #.##.#..#.####.. #..#....#..#....',  # drips
    'nadir': '################ .######..######. ..####....####.. ...##......##...'  # waves
}

def hem(k):
    return np.array([[c == '#' for c in l] for l in HEMS[k].split()])

def pack(k):
    """What the Spectrum keeps of a stone, a cell at a time: 16 by 8, 16 tops, and the hem
    of two cells, from the bottom up."""
    h = np.packbits(hem(k)[::-1], axis=1)
    return b''.join(
        np.packbits(t[y:y + 8, x:x + 8], axis=1).tobytes() for t in (KINDS[k]() > B, cap(k))
        for y in range(0, len(t), 8) for x in range(0, 128, 8)) + h.T.tobytes()

def start(n):
    return n * 5 & 15, n * 3 & 7  # where room n begins in the picture

def lay(n, k, art, ink):
    """Pixels and colours of the rock of room n, as the game lays it. ink: body, tops."""
    s = np.array([[c in ROCK for c in r] for r in art])
    p = np.pad(s, 1, mode='edge')
    ox, oy = start(n)
    T, top = KINDS[k]() > B, cap(k)
    up, dn, lf, rt = (~p[:-2, 1:-1], ~p[2:, 1:-1], ~p[1:-1, :-2], ~p[1:-1, 2:])
    deep = s.copy()
    for _ in range(2):
        e = np.pad(deep, 1, mode='edge')
        deep = deep & e[:-2, 1:-1] & e[2:, 1:-1] & e[1:-1, :-2] & e[1:-1, 2:]
    bits = np.zeros((176, 256), bool)
    at = np.zeros((22, 32), int)
    for y, x in np.argwhere(s):
        X = (x + ox) % 16 * 8
        Y = (y + oy + (x + ox) // 16 * 4) % 8 * 8
        t = (top[:, X:X + 8] if up[y, x] else T[Y:Y + 8, X:X + 8]).copy()
        if deep[y, x]: t &= np.indices((8, 8)).sum(0) % 2 == 0
        if dn[y, x]: t[4:] &= hem(k)[:, x % 2 * 8:x % 2 * 8 + 8]
        if lf[y, x]: t[:, 0] = 0
        if rt[y, x]: t[:, 7] = 0
        bits[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = t
        at[y, x] = ink[int(up[y, x])] | (0 if deep[y, x] else 0x40)
    return s, bits, at
