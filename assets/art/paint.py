# Paints every room and packs it: pixels, colours, cells, things.
import numpy as np, sys, os
from PIL import Image
from scipy.ndimage import gaussian_filter, binary_dilation
import chalk, rock, scenes, skies, world
from actors import WATCH

S = 2
PW, PH = 256, 176
C = lambda *c: np.array(c, float)
B = np.tile(
    np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32,
    (2, 2))

def pal(i, b):
    return np.array([(i >> 1) & 1, (i >> 2) & 1, i & 1], float) * (1 if b else .80)

def march(f):
    y, x = np.mgrid[0:PH * S, 0:PW * S]
    u = (x - PW * S / 2 + .5) / (96 * S)
    v = -(y - 96 * S + .5) / (96 * S)
    ro = np.array([0, -.15, 6.2])
    rd = np.stack([u, v + .02, np.full(u.shape, -2.75)], -1)
    rd /= np.linalg.norm(rd, axis=-1, keepdims=True)
    t = np.full(u.shape, 3.2)
    for _ in range(80):
        t += np.clip(f(ro + rd * t[..., None]), -.2, .4) * .85
    p = ro + rd * t[..., None]
    hit = (t < 9.5) & (np.abs(f(p)) < .06)
    e = .004
    n = np.stack([f(p + np.eye(3)[i] * e) - f(p - np.eye(3)[i] * e) for i in range(3)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    ao = np.ones(u.shape)
    for k in (.06, .14, .3):
        ao -= np.clip(k - f(p + n * k), 0, k) / k * .33
    l = np.array([-2.6, 3.0, 4.0]) - p
    r = np.linalg.norm(l, axis=-1, keepdims=True)
    key = np.clip((n * l / r).sum(-1), 0, 1) * 2.3 / (1 + r[..., 0]**2 * .12)
    rim = np.clip(1 - np.abs((n * -rd).sum(-1)), 0, 1)**2.2
    q = lambda a: a.reshape(PH, S, PW, S).mean((1, 3))
    return q(hit * 1.) > .5, q(key * np.clip(ao, 0, 1)**1.6), q(rim * np.clip(ao, 0, 1)), q(
        p[..., 2])

# ink ramps, dark to light: ground, sculpture, sky
THEME = [
    dict(g=(1, 5, 7), s=(1, 5), sky=3),
    dict(g=(4, 6, 7), s=(5, ), sky=1),
    dict(g=(2, 6, 7), s=(3, ), sky=2),
    dict(g=(1, 5, 7), s=(1, 5), sky=3),
    dict(g=(4, 5, 7), s=(3, ), sky=1),
    dict(g=(5, 5, 7), s=(1, ), sky=1),
    dict(g=(2, 3, 7), s=(2, ), sky=1),  # pendulum, salt, press
    dict(g=(1, 1, 7), s=(4, ), sky=1),
    dict(g=(3, 5, 7), s=(1, ), sky=1)
]  # pitch, nadir

def noise(shape, s, seed):
    r = np.random.default_rng(seed)
    n = gaussian_filter(r.standard_normal(shape), s, mode='wrap')
    return n / n.std()

def calm(a):
    """1 where the hero stands on something, fading out: the scenery steps back there."""
    s = np.isin(a, ('#', '='))
    c = np.zeros(s.shape)
    for y in range(4, 22):
        top = s[y] & ~s[y - 1]
        c[y - 4:y] = np.maximum(c[y - 4:y], top)
    c[s] = 0
    return np.clip(gaussian_filter(np.kron(c, np.ones((8, 8))), 4), 0, 1)

def fit(img, allow):
    bits = np.zeros((PH, PW), bool)
    at = np.zeros((22, 32), int)
    for cy in range(22):
        for cx in range(32):
            t = np.clip(img[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8], 0, 1)
            best = None
            if t.max() < .06:
                at[cy, cx] = 0x47
                continue
            for i, q, bs in allow(cy, cx, t):
                for b in bs:
                    A, P = pal(i, b), pal(q, b)
                    d = A - P
                    f = np.clip(((t - P) @ d) / (d @ d), 0, 1)
                    k = f > B
                    e = ((P + f[..., None] * d - t)**2).sum() + 22 * (
                        (P + k[..., None] * d - t).mean((0, 1))**2).sum() + (.25 if q else 0)
                    if best is None or e < best[0] - 1e-9: best = (e, i | q << 3 | b << 6, k)
            _, at[cy, cx], bits[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8] = best
            if not best[2].any(): at[cy, cx] = 0x47
    return bits, at

def ramp(l, cols):
    """Luminance to colour along a ramp of inks."""
    c = [C(0, 0, 0)] + [pal(i, 1) for i in cols]
    n = len(cols)
    x = np.clip(l, 0, .999) * n
    k = x.astype(int)
    f = (x - k)[..., None]
    c = np.array(c)
    return c[k] * (1 - f) + c[k + 1] * f

# the flame of the map and of life
FLAME = np.array([0x08, 0x18, 0x1C, 0x3C, 0x3E, 0x36, 0x1C, 0], 'u1')
def sign():
    """The sign of a boss, 16 by 16."""
    half = ('.....#..', '......#.', '.#####.#', '########', '##...###', '#.....##', '#..#..##',
            '#.....##', '##...###', '.######.', '..####.#', '.#####.#', '.##.##.#', '.#####.#',
            '..###..#', '........')
    v = np.array([[c == '#' for c in l] for l in half])
    return np.hstack([v, v[:, ::-1]])

SIGN = sign()

def wick(a, xx, yy):
    """A twisted cord from cell to cell."""
    w = np.zeros((PH, PW), bool)
    on = a == '~'
    for y, x in zip(*np.nonzero(on)):
        for dy, dx in ((0, 1), (1, 0), (0, 0)):
            if y + dy < 22 and x + dx < 32 and on[y + dy, x + dx]:
                w |= (abs(xx - x * 8 - 3.5 - dx * 4)
                      <= 1 + dx * 4) & (abs(yy - y * 8 - 3.5 - dy * 4) <= 1 + dy * 4)
    return w & ((xx + yy) % 4 > 0)

def paint(n):
    th, back, art = world.rooms[n]
    T = THEME[th]
    a = np.array([list(r) for r in art])
    yy, xx = np.mgrid[0:PH, 0:PW]
    hit, key, rim, z = march(getattr(scenes, back))
    one = back in skies.ONE  # one shape, one ink
    img = np.zeros((PH, PW, 3))
    cx, cy = 128, 62
    R = np.hypot(xx - cx, yy - cy)
    an = np.arctan2(yy - cy, xx - cx)
    sky = pal(T['sky'], 1)
    img = skies.sky(back, th, xx, yy, R, an, img)
    lum = np.clip(key * 1.25 + .10 * rim + .05, 0, 1.4)
    lum = np.clip(lum + 1.1 * (lum - gaussian_filter(lum, 2.5)), 0, 1.5)
    if one: body = ramp(lum * (3 if back in ('portrait', 'stair', 'gaze', 'cage') else 1.5), T['s'][:1])
    else: body = ramp(lum * .62, T['s']) * np.clip((150 - yy) / 70, .25, 1)[..., None]
    img = np.where((binary_dilation(hit, iterations=2) & ~hit)[..., None], 0, img)
    img = np.where(hit[..., None], body, img)
    s, rb, ra = rock.lay(n, world.zones[th][0], art, (T['g'][0], T['g'][1]))
    m = np.kron(s, np.ones((8, 8))) > 0
    led = np.kron(a == '=', np.ones((8, 8))) > 0
    if back not in ('lens', 'choir', 'face'):
        img *= 1 - (.2 if back in ('dial', 'chain', 'portrait', 'coral', 'egg', 'tail',
                                   'sleeper') else .55) * calm(a)[..., None]
    img = np.where((binary_dilation(m | led, iterations=3) & ~m)[..., None], 0, img)
    img[m] = 0
    ly = yy % 8
    lc = ramp(
        np.where(ly == 0, .99,
                 np.where(ly == 1, 0, np.where(ly < 6, .75 * (1 - ly / 9) * (xx % 16 > 1), 0))),
        T['g'][:2])
    hang = led & (ly < 6)
    img = np.where(led[..., None], 0, img)
    img = np.where(hang[..., None], lc, img)
    for ch, col in (('R', 2), ('B', 3)):
        k = np.kron(a == ch, np.ones((8, 8))) > 0
        if k.any():
            pat = (((yy // 2 + xx // 2) % 4 < 2) * .45 + .5 * (yy % 16 < 2) + .55 *
                   (np.abs(xx % 16 - 8) < 2)) if ch == 'R' else (
                       .5 + .5 * np.sin(xx * 1.6 + np.sin(yy * .5) * 2))
            img = np.where(k[..., None], pat[..., None] * pal(col, 1), img)
    # hot air: threads that rise and waver, broken off here and there
    k = np.kron(a == '^', np.ones((8, 8))) > 0
    if k.any():
        c = xx // 8
        t = (np.round(xx % 8 - 3.5 - 2.4 * np.sin(yy / 7 + c * 2.2)) == 0) & (
            (yy + c * 13) % 32 < 20)
        img = np.where(k[..., None], t[..., None] * pal(T['s'][0], 1), img)
    silk = np.kron(a == 'X', np.ones((8, 8))) > 0
    img = np.where(silk[..., None],
                   ((yy + xx // 3 + (xx // 5) % 2) % 4 < 1)[..., None] * pal(5, 1), img)
    # rock of light, flames that burn as long as hers; and floor of dark, a new moon
    r = np.hypot(xx % 8 - 3.5, yy % 8 - 3.5) < 3.6
    burn = np.tile(np.unpackbits(FLAME[:, None], axis=1) > 0, (22, 32))
    sun = a == 'N'
    moon = a == 'z'
    for w, v, i in ((sun, burn, 6), (moon, r & (np.hypot(xx % 8 - 5.5, yy % 8 - 2.5) > 2.6), 1)):
        img = np.where(
            np.kron(w, np.ones((8, 8)))[..., None] > 0, v[..., None] * pal(i, i == 6), img)
    # a hatch, planks between two bars
    lid = np.kron(a == 'H', np.ones((8, 8))) > 0
    img = np.where(lid[..., None],
                   ((yy % 16 < 2) | (yy % 16 > 12) & (yy % 16 < 15) | (xx % 16 > 1) &
                    (xx % 16 < 14) & (yy % 16 > 3) & (yy % 16 < 11) &
                    ((xx + yy) % 2 > 0))[..., None] * pal(T['g'][1], 1), img)
    lamps = np.zeros(a.shape, int)
    for cy, cx in np.argwhere(a == 'S')[:1]:  # a moth with rings in its wings, cut in the stone
        img[cy * 8:cy * 8 + 16, cx * 8:cx * 8 + 16] = SIGN[..., None] * pal(6, 0)
        lamps[cy:cy + 2, cx:cx + 2] = 6
    # a lamp not lit yet: k and h stand, y hangs from the rock. q burns
    for cy, cx in np.argwhere(np.isin(a, ('k', 'y', 'h', 'q'))):
        c = a[cy, cx]
        ink = 1 if c == 'h' else 6
        on = c == 'q'
        v, q = WATCH['lamp1' if on else 'lamp0']
        o = img[cy * 8 - 8:cy * 8 + 8, cx * 8 - 8:cx * 8 + 16]
        o[:] = np.where(v[..., None], pal(ink, int(on)), np.where(q[..., None], 0, o))
        lamps[cy - 1:cy + 1, cx - 1:cx + 2] = ink + 8 * on
        if a[cy, cx] == 'y':
            for y in range(cy - 2, 0, -1):
                if s[y, cx]: break
                img[y * 8:y * 8 + 8, cx * 8:cx * 8 + 8] = 0
                img[y * 8:y * 8 + 8, cx * 8 + 4] = pal(6, 0)
                lamps[y, cx] = 6
    if (a == '~').any():
        w = wick(a, xx, yy)
        img = np.where(
            np.kron(a == '~', np.ones((8, 8)))[..., None] > 0, w[..., None] * pal(6, 0), img)

    def allow(cy, cx, t):
        dim = (0, )
        lit = (1, 0)
        h = hit[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8].mean()
        gm = m[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8].mean()
        if lamps[cy, cx]: return [(lamps[cy, cx] & 7, 0, dim if lamps[cy, cx] < 8 else (1, ))]
        if a[cy, cx] == 'X': return [(5, 0, lit)]
        if sun[cy, cx] or moon[cy, cx]: return [(6, 0, (1, )) if sun[cy, cx] else (1, 0, dim)]
        if a[cy, cx] == 'H': return [(T['g'][1], 0, lit)]
        if a[cy, cx] in 'RB': return [(2 if a[cy, cx] == 'R' else 3, 0, lit)]
        if a[cy, cx] == '~': return [(6, 0, dim)]
        if gm > 0 or a[cy, cx] == '=': return [(i, 0, lit) for i in T['g']]
        if a[cy, cx] == '^': return [(T['s'][0], 0, lit)]
        if one: return [(T['s'][0], 0, dim)]
        if h > .3: return [(i, 0, dim) for i in T['s'][:1 + (th == 0)]]
        return [(T['sky'], 0, lit if back == 'moon' else dim)
                ] + ([(7, 0, lit)] if back == 'moon' else [])

    bits, at = fit(img, allow)
    # what is drawn on the wall has cells of its own, and goes behind the rest
    free = (at == 0x47) & ~s & (a == ' ')
    for d, i in chalk.draw(back):
        c = d.reshape(22, 8, 32, 8).any((1, 3)) & free
        at[c] = i
        free &= ~c
        bits |= d & (np.kron(c, np.ones((8, 8))) > 0)
    return np.where(m, rb, bits), np.where(s, ra, at), a

def show(bits, at):
    o = np.zeros((PH, PW, 3))
    for cy in range(22):
        for cx in range(32):
            v = at[cy, cx]
            m = bits[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8]
            o[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8] = np.where(m[..., None],
                                                               pal(v & 7, v >> 6 & 1),
                                                               pal(v >> 3 & 7, v >> 6 & 1))
    return Image.fromarray((o * 255).astype('uint8'))

if __name__ == '__main__':
    from multiprocessing import Pool
    todo = [int(x) for x in sys.argv[1:]] or world.changed or range(len(world.rooms))
    os.chdir(world.DIR)
    with Pool() as p:
        res = p.map(paint, todo)
    old = dict(np.load('rooms.npz')) if os.path.exists('rooms.npz') else {}
    for n, (b, a, c) in zip(todo, res):
        old[f'b{n}'] = b
        old[f'a{n}'] = a
    np.savez_compressed('rooms.npz', **old)
    sheet = Image.new('RGB', (4 * 260, (len(world.rooms) + 3) // 4 * 180), (50, 50, 50))
    for n in range(len(world.rooms)):
        if f'b{n}' in old:
            sheet.paste(show(old[f'b{n}'], old[f'a{n}']), (n % 4 * 260, n // 4 * 180))
    sheet.resize((1560, sheet.height * 3 // 2), 0).save('sheet.png')
    sheet.save('sheet1.png')
