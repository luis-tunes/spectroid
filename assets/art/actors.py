# All that moves, a dot at a time; what turns or is round is posed large and reduced to 1 bit.
import numpy as np
from PIL import Image
from world import TALL

K = 8
W, H = 24, 16
yy, xx = np.mgrid[0:H * K, 0:W * K]
X = (xx + .5) / K
Y = (yy + .5) / K

def edge(v):
    """The dark round a shape."""
    m = v.copy()
    m[1:] |= v[:-1]
    m[:-1] |= v[1:]
    m[:, 1:] |= v[:, :-1]
    m[:, :-1] |= v[:, 1:]
    return m

def stamp(v, t, x, y):
    for j, l in enumerate(t.split('|')):
        for i, c in enumerate(l):
            if c == '#': v[y + j, x + i] = 1

def draw(t, h=16, both=False):
    """A picture written out, a row a word, on the floor of its frame. both: the left half, and the right is its mirror."""
    v = np.zeros((h, 24), bool)
    t = [l + l[::-1] if both else l for l in t.split()]
    stamp(v, '|'.join(t), 12 - len(t[0]) // 2, h - len(t))
    return v, edge(v)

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

# ALVA: a moth in a round hood, two feelers, a short cape, a lantern on its handle. 12 by 20.
HOOD = '..####..|.######.|###...##|##.#.#.#|##.#.#.#|###...##|.######.'
BLINK = '..####..|.######.|###...##|##.....#|##.#.#.#|###...##|.######.'
FRONT = '..####..|.######.|##....##|#.#..#.#|#.#..#.#|##....##|.######.'
SHUT = '..####..|.######.|###...##|##.....#|##.....#|###...##|.######.'
LAMP = '.##.|#..#|####|#..#|#..#|####'
FEEL = {
    'up': '#.....#|.#...#.', 'low': '.......|##...##', 'back': '##.##...|..#..#..|...#..#.',
    'bend': '........|###.##..|...#..#.', 'swept': '##......|..#.##..|...#..#.',
    'high': '#..#...|.#..#..', 'wild': '#......#|.##..##.', 'dive': '##.#####..|..#...####',
    'both': '#......#|.#....#.', 'ahead': '...##.##|..#..#..|.#...#..', 'limp': '.##.##...|#..#..#..'
}
CAPE = {
    'still': '..####...|..#####..|.######..|.###.###.|.###.###.|########.',
    'breath': '..####...|..#####..|.######..|.###.###.|####.####|########.',
    'run0': '...####..|..######.|.#######.|####.###.|###.####.|#...###..',
    'run1': '...####..|..######.|..######.|.###.###.|####.###.|##.####..',
    'run2': '...####..|..######.|.#######.|.###.###.|###.####.|##..###..',
    'jump': '..####...|..#####..|.######..|.###.###.|.###.###.|.######..|..#..#...',
    'fall': '...####...|..######..|.########.|####..####|##......##',
    'shot': '..####...|..#####..|.######..|.###.###.|###.####.|########.',
    'dash': '.........###|......#######|...#########.|#######.####.|..####.#####.|#####.#####..|'
            '..########...|.....####....',
    'hurt': '...###....|..#####...|..######..|..###.###.|.####.####|.########.',
    'turn': '...####...|..######..|.########.|.########.|.########.|##########',
    'skid': '..####....|..#####...|.#######..|.###.###..|####.####.|.########.',
    'kneel': '..#####...|.#######..|.###.####.|####.####.|#########.',
    'sunk': '..#####...|.#######..|.###.####.|####.####.|##########',
    'pool': '..###...|.#######|###.####|########'
}
LEGS = {
    'stand': '.#...#..|.#...#..|.##..##.', 'run0': '..#...#...|.#.....#..|#.......##',
    'run1': '...#..#..|##...#...|.....##..', 'run2': '...##...|.###....|...##...',
    'run4': '...#.#...|##...#...|.....##..', 'run5': '...##...|.##.#...|....##..',
    'jump': '..#..##|.#...#.|#......', 'fall': '..#..#..|.#...#..|.#....#.|......#.',
    'shot': '..#...#..|.#.....#.|.##....##', 'dash': '......###.|..#####...|##........',
    'hurt': '..#...#..|.#.....#.|.#......#',
    'turn': '..#..#..|..#..#..|.##..##.', 'skid': '..#...#...|.#.....#..|##......##',
    'kneel': '.###..##.|####..##.', 'none': '.'
}

def alva(hood, feel, cape, legs, arm, lamp, face=HOOD):
    """Each part and where it goes; arm is dots."""
    v = np.zeros((TALL, 24), bool)
    for t, (k, x, y) in ((LEGS, legs), (CAPE, cape), (FEEL, feel)):
        stamp(v, t[k], x, y)
    x, y = hood
    v[y:y + 7, x:x + 8] = 0
    stamp(v, face, x, y)
    dark = np.zeros_like(v)
    if lamp:
        a, b = lamp
        dark[b:b + 6, a + 1:a + 3] = dark[b + 1:b + 6, a:a + 4] = 1
        v &= ~edge(dark)
        stamp(v, LAMP, a, b)
    for i, j in arm:
        v[j, i] = 1
    m = edge(v) | edge(dark)
    m[y:y + 7, x + 1:x + 7] = m[y + 1:y + 6, x:x + 8] = 1
    return v, m

# She keeps to 16 columns, 4 to 19, but where she dives or flies: see spr in pack.py
A = {
    'idle': alva((7, 3), ('up', 8, 1), ('still', 7, 10), ('stand', 8, 16), ((14, 11), (15, 10), (16, 10)), (15, 11)),
    'idle2': alva((7, 4), ('low', 8, 2), ('breath', 7, 10), ('stand', 8, 16), ((14, 12), (15, 11), (16, 11)), (15, 12), BLINK),
    'run0': alva((9, 3), ('back', 5, 1), ('run0', 5, 10), ('run0', 7, 16), ((14, 10), (15, 10)), (14, 11)),
    'run1': alva((9, 4), ('bend', 5, 1), ('run1', 5, 11), ('run1', 7, 17), ((15, 10), (16, 10)), (15, 11)),
    'run2': alva((9, 3), ('bend', 5, 0), ('run2', 5, 10), ('run2', 7, 16), ((15, 10), (16, 10)), (16, 10)),
    'run3': alva((9, 3), ('back', 5, 1), ('run0', 5, 10), ('run0', 7, 16), ((15, 10), (16, 10)), (16, 10)),
    'run4': alva((9, 4), ('bend', 5, 1), ('run1', 5, 11), ('run4', 7, 17), ((15, 10), (16, 10)), (16, 11)),
    'run5': alva((9, 3), ('bend', 5, 0), ('run2', 5, 10), ('run5', 7, 16), ((14, 10), (15, 10)), (15, 11)),
    'jump': alva((8, 2), ('swept', 4, 0), ('jump', 7, 9), ('jump', 8, 16), ((14, 10), (15, 10)), (15, 10)),
    'fall': alva((8, 3), ('up', 9, 0), ('fall', 7, 10), ('fall', 8, 15), ((15, 10), (16, 9), (17, 8)), (16, 7)),
    'dash': alva((13, 4), ('dive', 5, 3), ('dash', 2, 9), ('dash', 3, 16), ((16, 12), (17, 11), (18, 10)), (18, 10)),
    'shot': alva((7, 3), ('swept', 4, 0), ('shot', 7, 10), ('shot', 7, 16), ((14, 11), (15, 11), (16, 12), (17, 12)), (16, 7)),
    'aimu': alva((7, 4), ('high', 6, 2), ('still', 7, 11), ('stand', 8, 17), ((14, 11), (15, 10), (16, 9), (16, 8)), (15, 2)),
    # she turns through this, brakes, lands from high up; her light falls, and she beside it
    'turn': alva((8, 3), ('both', 8, 1), ('turn', 7, 10), ('turn', 8, 17), ((9, 12), (14, 12)), (10, 12), FRONT),
    'skid': alva((6, 4), ('ahead', 9, 1), ('skid', 6, 11), ('skid', 7, 17), ((13, 12), (14, 11), (15, 10)), (16, 10)),
    'kneel': alva((8, 7), ('low', 8, 5), ('kneel', 7, 13), ('kneel', 7, 18), ((15, 14), (16, 13)), (16, 14), BLINK),
    'sunk': alva((8, 8), ('limp', 9, 6), ('sunk', 6, 15), ('none', 6, 19), (), None, SHUT),
    'fallen': alva((12, 13), ('limp', 12, 11), ('pool', 7, 16), ('none', 6, 19), (), None, SHUT),
    'hurt': alva((9, 4), ('wild', 9, 2), ('hurt', 7, 11), ('hurt', 7, 17), ((15, 11), (16, 11)), (16, 12)),
}

for k in A:
    if k != 'dash':
        for q in A[k]:
            q[:, :4] = q[:, 20:] = 0

def sail():
    """The cape held open at both sides: the wings of a moth. The lantern hangs below."""
    v, _ = draw("""#......... ###....... #####..... ########## .######### .####.#### ..##..#### ......####
        .......### ........#. ........#. ........##""", TALL, True)
    v[3:10, 8:16] = 0
    stamp(v, FEEL['up'], 9, 1)
    stamp(v, HOOD, 8, 3)
    v[13:, 13:20] = 0
    stamp(v, '.#|.#', 14, 12)
    stamp(v, LAMP, 14, 14)
    m = edge(v)
    m[4:9, 8:16] = m[14:, 13:19] = 1
    return v, m

A['sail'] = sail()

def tile(rows):
    """A small picture, 8 wide, its middle at row 4."""
    v = np.zeros((9, 24), bool)
    stamp(v, '|'.join(rows.split()), 8, 0)
    m = edge(v)
    m[:, :8] = m[:, 16:] = 0
    return v, m

# her flame: how it leaves the lamp, and a dart of light along and up
A['flash'] = tile('........ ...#.... .#.#.#.. ..###... .#####.. ..###... .#.#.#.. ...#....')
A['dart0'] = tile('........ ........ ........ .######. .######.')
A['dart1'] = tile('........ ...##... ...##... ...##... ...##... ...##... ...##...')
# her lamp, let go: it stands, or lies
A['roll0'] = tile('........ ........ ........ ...##... ..#..#.. ..####.. ..#..#.. ..#..#.. ..####..')
A['roll1'] = tile('........ ........ ........ ........ ........ .#####.. #.#..#.. #.#..#.. .#####..')
# an ember gathers, and burns
A['glow0'] = tile('........ ........ ........ ...#.... ..###... ...#.... ........ ........')
A['glow1'] = tile('........ ...#.... ........ ..###... .#####.. ..###... ........ ...#....')
A['spark'] = tile('........ .#...#.. ........ ...#.... ..#.#... ...#.... ........ .#...#..')
A['ember0'] = tile('........ ........ ........ ........ ...#.... ..##.... ..###... .##.##.. ..###...')
A['ember1'] = tile('........ ........ ........ ........ ....#... ...##... ..###... .##.##.. ..###...')
A['dust0'] = tile('........ ........ ........ ........ ........ ..#..... .###.#.. .######. ..####..')
A['dust1'] = tile('........ ........ ........ ......#. .#....#. .##..... ..#.#... ....#... ........')
A['dust2'] = tile('........ ......#. ........ .#...... ........ ....#... ........ ........ ........')
A['life'] = tile('........ ....#... ...##... ...##... ..####.. ..#.##.. ..#.##.. ...##...')
A['orb0'] = tile('........ ........ ...##... ..#..#.. ..#..#.. ...##...')
# a flame that hits: a thin star, then its points alone
A['hit0'] = tile('...#.... .#.#.#.. ..###... ######## ..###... .#.#.#.. ...#....')
A['hit1'] = tile('...#.... .#...#.. ........ #.....#. ........ .#...#.. ...#....')

def boom(k):
    """What fire does: a star, a crown of tongues, the crown torn, motes. 16 by 16."""
    x, y = X[::K, ::K] + .5 - .5 / K - 12, Y[::K, ::K] + .5 - .5 / K - 8
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    t = np.abs((a * 4 / np.pi + .5) % 1 - .5) * 2  # 0 on each of eight rays, 1 between
    odd = np.round(a * 4 / np.pi) % 2
    v = [
        r < 3 + (5 - 1.6 * odd) * (1 - t)**1.5,
        (r < 5 + 3 * (1 - t)) & (r > 2.6 + 1.8 * (1 - t)),
        (r < 8 - odd) & (r > 5 + 2.4 * t) & (t < .72),
        (t * r < 1.3) & (r > 6.8 - 1.4 * odd) & (r < 8 - 1.4 * odd)][k]
    return v, edge(v)

for k in range(4):
    A[f'boom{k}'] = boom(k)

# what is found: eight by eight, on a cell of its own, and its colour stays in it
for k, t in dict(
        wing='#......# ##....## ###..### ######## .######. ..####.. ..#..#.. ........',
        ember='...#.... ...##... ..####.. .###.##. .##..##. .#....#. .##..##. ..####..',
        haste='#..#.... ##.##... .##.##.. ..##.##. ..##.##. .##.##.. ##.##... #..#....',
        tank='..####.. ...##... ...##... ..#..#.. .#....#. .####.#. .######. ..####..',
        cape='..####.. .######. ######## #.#..#.# .#.#..#. ..#..#.. ...##... ...##...',
        snuff='........ #......# ##....## .######. ..####.. .#.##.#. #..##..# ........').items():
    v, m = tile(t)
    A[k] = v[:8], m[:8] | (v[:8] | True) & (np.abs(np.arange(24) - 11.5) < 4)

# One of the moths, turned to salt: Alva's shape with nobody in the hood, a feeler broken, a crack down the cape
SALT = """...#........ ....#..#.... ...######... ..########.. ..##....##.. ..#......#.. ..#......#..
    ..##....##.. ...######... ....####.... ...######... ..###.####.. ..###.####.. ..####.###.. .#####.####.
    .####.#####. .##########. """
STEPS = {
    -1: '............ ############ .##########.',
    0: '..###..###.. ..##....##.. .###....###.', 1: '...######... ....####.... ...#####....'
}

def salt(step):
    """-1 stands on its plinth. The others feel their way."""
    v, m = draw(SALT + STEPS[step], TALL)
    if step >= 0:
        v[11:14, 15:20] = 0
        stamp(v, ('.####.#|######.|.....##', '....#.#|######.|###...#')[step], 14, 11)
        m = edge(v)
    m[3:9, 8:16] = 1
    return v, m

def front():
    """It turns: for a moment it faces you, and there is something in the hood."""
    v, m = draw("""...#........ ....#..#.... ...######... ..########.. ..##....##.. ..#......#.. ..#.#..#.#..
        ..##....##.. ...######... ....####.... ...######... ..########.. .##.####.##. .##.####.##.
        .#..####..#. .#.######.#. ...######... ...##..##... ...##..##... ..###..###..""", TALL)
    m[3:9, 8:16] = 1
    return v, m

def sing():
    """The statue on its plinth, its whole face one open mouth, its hands held out."""
    v, m = draw("""#..... .#.... ..#### .##### .##... ##.... ##.... ##.... .##... .##### ..#### ...### #.#### ##.###
        .##### ..#### ..#### .##### ...... ######""", TALL, True)
    m[4:9, 8:16] = 1
    return v, m

# The creatures that only change place or beat
SMALL = {
    'moth0': '##....#. ###..#.. ####..#. ##.##.## #.#.#### ####.### .####### ..####.# ...##..# ....#..# .......#',
    'moth1': '......#. .....#.. ......## ..###### .#####.# ###.#### ##.#.### ####.#.# .###...# ..#....#',
    'urch0': '....# #..#. .#.## .#### ##### .###. ##### .#### .#.## #..#.',
    'urch1': '...#. #.### .#### ###.. .##.# .###. #.### ...#.',
    'flea0': '..#... .#.... .#..## ##.### #.##.# #.#### .#.### ##.#.. #..#..',
    'flea1': '....## ...### ..##.# ...### ..#### .#..#. .#.#.. ..#... .#.... ##....',
    # before they come: the flea folds, the moth that hears rests, the eyes are not quite shut
    'flea2': '##..... #.#..## #.##### #.##.## ####### .###### ##.##..',
    'blind0': '..#... ...#.. ....## ...### ..#### ..#### .##### .##### .##.## .#..## .....#',
    'slit': '#..... .##... ...### ......'
}

def spin(k):
    """The clockwork spider on its thread: a key on its back, one eye, legs that open and close."""
    v, _ = draw(('.#..## #.#### #.##.. .###.. ..##.. .#.### #..### .#..#.',
                 '..#.## .##### #.##.. #.##.. .###.. ..#### .#.### ..#.#.',
                 '..##..## .#..#### #..###.. #..###.. ..#.##.. .#...### #...#### #..#..#.')[k], 16, True)
    if k == 2: k = 0  # about to come down
    v[:8, 12] = 1
    v[6, 10:15] = v[5, 10 + k] = v[5, 14 - k] = 1
    v[12, 11 + k] = 1
    return v, edge(v)

def cog(s):
    """A wheel of seven teeth, turned by a quarter of a tooth for each of its four places."""
    f = Fig()
    c = (12, 8)
    n = 7
    for i in range(n):
        a = 360 / n * (i - s / 4)
        f.limb([P(c, a, 4.5), P(c, a, 6.7)], 1.3, 1.1)
    f.ell(c, (5.4, 5.4), 1, .3)
    f.ell(c, (2.6, 2.6), 0, 0)
    return f.out()

def crab(s, up=0):
    """A crab in a shell of salt, wider than tall. Its four places are its steps. up: its claws are."""
    v, _ = draw(('.#.#.... .###.... ..#..... ..#..### ...##### .####### #.##.### #.###.## ..###### ........ ........',
                 '#.#..... #.#..... .##..... ..#..... ..##.### ...##### ..###### ..##.### ..###.## ..###### ........ ........')[up],
                16, True)
    for q in (0, 1):
        t = ('..#.#.#.|.#..#...', '..#.#.#.|..#.#.#.', '...#.##.|..#..#..', '..#.#.#.|.#.#.#..')[(s + 2 * q) % 4]
        stamp(v, '|'.join(l[::-1] for l in t.split('|')) if q else t, 4 + 8 * q, 14)
    return v, edge(v)

def drop():
    """Oil: a point above, a belly below. 4 by 6."""
    return tile('........ ........ ...#.... ...#.... ..###... ..####.. ..####.. ...##...')

def bellows(k):
    """A bellows on the floor, full or pressed flat, a mouth on each side."""
    f = Fig()
    top = 2.2 + k * 6.6
    n = 4
    h = (13.4 - top) / n
    for i in range(n):
        y = top + h * i
        f.poly([(6.9, y + h * .5), (8.6, y), (15.4, y), (17.1, y + h * .5), (15.4, y + h),
                (8.6, y + h)], 1, .5)
    for i in range(1, n):
        f.limb([(8.0, top + h * i), (16.0, top + h * i)], .3, .3, 0, 0)
    f.limb([(6.4, top), (17.6, top)], .9, .9)
    f.limb([(5.2, 14.8), (18.8, 14.8)], .9, .9)
    for s in (-1, 1):
        f.limb([(12 + s * 5.5, 12.8), (12 + s * 7.4, 12.4)], .8, 1)
    return tuple(q[:16] for q in f.out())

def stove(s, wide=0):
    """A stove on two legs, its door a grate, its chimney tall and bent. It strides. wide: open, a coal in it."""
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
    if wide:
        f.ell((13, 8.4), (2, 1.5), 1, 0)
        f.limb([(4, 12.6), (18, 12.6)], .6, .6, 1, 0)
    for i in () if wide else (0, 2.4):
        f.limb([(11.8 + i, 6.6 + y), (11.8 + i, 10.2 + y)], .4, .4, 1, 0)
    return tuple(q[:16] for q in f.out())

def eyes():
    """Two eyes and nothing else. 12 by 5."""
    return draw('#..... ###... ##..#. .#..## ..####', 16, True)

def blind(s):
    """The pale moth: no eyes, long combs to hear with, narrow wings that beat as it goes."""
    return draw('.....#.. ......#. ' + (
        '##....## .###..## ..###### ....#### .......# ......## .......# .......#',
        '......## ......## ######## .####### .......# ......## .......# .......#',
        '......## ......## ...##### .####### ###....# ##....## .......# .......#',
        '......## ......## ######## .####### .......# ......## .......# .......#')[s], 16, True)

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
WATCH = {k: draw(t, 16, True) for k, t in SMALL.items()} | {
    'salt': salt(-1), 'salt0': salt(0), 'salt1': salt(1), 'lamp0': lamp(0), 'lamp1': lamp(1), 'spin0': spin(0),
    'spin1': spin(1), 'wheel': cog(0), 'sing': sing(), 'crab': crab(0), 'drop': drop(), 'bell0': bellows(0),
    'bell1': bellows(1), 'stove': stove(0), 'eyes': eyes(), 'blind': blind(0),
    # what they look like when they are about to
    'front': front(), 'spin2': spin(2), 'bell2': bellows(.5), 'claws': crab(0, 1), 'open': stove(0, 1)
}
# each of their four places is a step
TURN = dict(wheel=cog, crab=crab, stove=stove, blind=blind, claws=lambda s: crab(s, 1), open=lambda s: stove(s, 1))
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
