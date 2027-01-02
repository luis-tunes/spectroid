# Paints every room and packs it: pixels, colours, cells, things.
import numpy as np, sys, os
from PIL import Image
import rock, scenes, world
from actors import WATCH

S = 2
PW, PH = 256, 176
C = lambda *c: np.array(c, float)
B = np.tile(
    np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32,
    (2, 2))

def pal(i, b):
    return np.array([(i >> 1) & 1, (i >> 2) & 1, i & 1], float) * (1 if b else .80)

# by theme, the inks of the stone and of what one walks on: rock.INKS
THEME = {t: rock.INKS[world.zones[t][0]] for t in (0, 4, 5, 6, 7, 8)}
BOSSES = ('choir', )  # theirs, and drawn to be shot at
BLUE = 1  # the wall behind, and the air that rises

def clear(a):
    """Where nothing hangs: rock, the three cells over whatever one walks on, and what stands
    or waits there."""
    s = np.isin(a, ('#', '=', 'z'))
    c = a != ' '
    for y in range(3, 22):
        c[y - 3:y] |= s[y] & ~s[y - 1]
    for y, x in np.argwhere(np.char.islower(a) & (a != 'n') & (a != 'a') & (a != 'z') & (a != 'p')):
        c[max(y - 1, 0):y + 1, max(x - 1, 0):x + 2] = 1
    return c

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
    body, tops = THEME[th]
    a = np.array([list(r) for r in art])
    for y, x in np.argwhere(a == 'y'):
        if world.knot(n, x, y): a[y, x] = '~'
    yy, xx = np.mgrid[0:PH, 0:PW]
    d = getattr(scenes, back)() if back else np.zeros((PH, PW), bool)
    if back not in BOSSES:
        d &= np.kron(clear(a), np.ones((8, 8))) == 0
        c, k = d.reshape(22, 8, 32, 8).any((1, 3)).sum(), d.sum()
        assert c <= 48 and k <= 500, ('too much on the wall', back, c, k)
    img = d[..., None] * pal(BLUE, 0)
    s, rb, ra = rock.lay(n, world.zones[th][0], art, (body, tops))
    m = np.kron(s, np.ones((8, 8))) > 0
    led = np.kron(a == '=', np.ones((8, 8))) > 0
    img[m] = 0
    img = np.where(led[..., None], np.tile(rock.cap(), (22, 32))[..., None] * pal(tops, 1), img)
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
            (yy + c * 13) % 32 < 20) & (c % 3 < 2)
        img = np.where(k[..., None], t[..., None] * pal(BLUE, 1), img)
    silk = np.kron(np.isin(a, ('X', 'Z')), np.ones((8, 8))) > 0  # as .web in room.asm has it
    img = np.where(silk[..., None],
                   ((xx % 8 == yy % 8) | (xx % 8 == 7 - yy % 8))[..., None] * pal(7, 1), img)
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
                    ((xx + yy) % 2 > 0))[..., None] * pal(tops, 1), img)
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
        if on:  # three arches over the last light, an answer each
            for r in world.arches:
                d = np.abs(np.hypot(xx - cx * 8 - 3.5, yy - cy * 8) - r) < .8
                d &= yy < cy * 8
                img[d] = pal(1, 0)
                lamps[d.reshape(22, 8, 32, 8).any((1, 3))] = 1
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
        gm = m[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8].mean()
        if lamps[cy, cx]: return [(lamps[cy, cx] & 7, 0, dim if lamps[cy, cx] < 8 else (1, ))]
        if a[cy, cx] in 'XZ': return [(7, 0, (1, ))]
        if sun[cy, cx] or moon[cy, cx]: return [(6, 0, (1, )) if sun[cy, cx] else (1, 0, dim)]
        if a[cy, cx] == 'H': return [(tops, 0, lit)]
        if a[cy, cx] in 'RB': return [(2 if a[cy, cx] == 'R' else 3, 0, lit)]
        if a[cy, cx] == '~': return [(6, 0, dim)]
        if gm > 0 or a[cy, cx] == '=': return [(tops, 0, lit)]
        if a[cy, cx] == '^': return [(BLUE, 0, lit)]
        return [(BLUE, 0, dim)]

    bits, at = fit(img, allow)
    # the counterweight: a board on a frame, a round weight in it, and chains all the way. The
    # slots on both sides of the weight are for its arrows: see points in weight.asm
    if (a == 'p').any():
        for c, x in ((13, 2), (18, 4)):
            k = (a[:, c] == ' ') & (at[:, c] == 0x47)
            at[k, c] = 4
            bits[:, c * 8:c * 8 + 8] |= (np.repeat(k, 8) & (np.arange(PH) % 4 < 3))[:, None] & (
                np.arange(8) // 2 == x // 2)
        y, x = np.mgrid[0:16, 0:48]
        r = np.hypot(x - 23.5, y - 9.5)
        side = np.minimum(x, 47 - x)
        bits[128:144, 104:152] = ((y < 3) | (y == 15) | (side < 4) & (side != 2) |
                                  (r < 5.6) & (r > 1.5) | (side == 23) & (y < 5))
        at[16:18, 13:19] = 0x44
    # the fire of THE FURNACE goes by a pipe to the air it heats, and that lights with it
    if n in world.whole:
        y, x = np.argwhere(a == 'y')[0]
        for c in range(x + 2, 32):
            if a[y, c] == '^': break
            if a[y, c] == '#': continue  # behind the rock
            bits[y * 8 - 8:y * 8 + 8, c * 8:c * 8 + 8] = 0
            bits[[y * 8 - 6, y * 8 + 5], c * 8:c * 8 + 8] = 1
            if c % 3 == 0: bits[y * 8 - 7:y * 8 + 7, c * 8 + 3:c * 8 + 5] = 1
            at[y - 1:y + 1, c] = BLUE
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
