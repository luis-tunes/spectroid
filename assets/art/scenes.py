# What hangs on the wall of each room: one thing, small, in outline, in dim blue. The rest is
# black. What each says is in THE SCENERY, in NOTES.md. x to the right, y down, in dots.
import numpy as np
import first
from actors import singer, tower
from chalk import Y, X, bow, disc, line
from scipy.ndimage import binary_erosion

W = .62  # half a stroke: one dot

def path(*p):
    return line(*((x + .5, y + .5) for x, y in p), w=W)

def ring(x, y, rx, ry=None, a=0, b=360):
    return bow(x + .5, y + .5, rx, ry or rx, a, b, w=W)

def dot(x, y, r):
    return disc(x + .5, y + .5, r)

def rim(d):
    return d & ~binary_erosion(d)

def loop(*p):
    return path(*p, p[0])

def ray(x, y, a, b, t):
    """From a to b dots out of x, y, at t degrees."""
    c, s = np.cos(np.radians(t)), np.sin(np.radians(t))
    return path((x + a * c, y + a * s), (x + b * c, y + b * s))

def every(q):
    return np.any(list(q), 0)

def lamp(x, y):
    """A keeper's lantern, hung from x, y."""
    return path((x, y), (x, y + 6)) | loop((x - 4, y + 6), (x + 4, y + 6), (x + 4, y + 16),
                                           (x - 4, y + 16))

def moon():
    d = ring(176, 52, 26) | ring(186, 46, 23, 23, 62, 211)
    for x, y in ((44, 30), (76, 58), (100, 26), (122, 70), (60, 96), (222, 28), (140, 34)):
        d |= dot(x, y, .8)
    return d

def gate():
    d = ring(128, 98, 74, 76, 180, 360) | path((54, 98), (54, 119)) | path((202, 98), (202, 119))
    return d | every(ray(128, 98, 68, 74, t) for t in range(190, 360, 20))

def chair():
    d = path((40, 100), (40, 40), (60, 46), (60, 76)) | ring(50, 55, 4)
    d |= loop((40, 71), (60, 77), (82, 73), (62, 69))
    return d | path((60, 77), (60, 106)) | path((82, 73), (82, 101))

def vesper():
    d = path((26, 34), (40, 24), (54, 34), (26, 34)) | path((31, 34), (31, 46)) | path(
        (49, 34), (49, 46)) | dot(40, 40, 2)
    d |= path((22, 47), (58, 47)) | path((32, 47), (27, 118)) | path((48, 47), (53, 118))
    return d | every(path((38 + i % 2 * 4, 58 + i * 10), (38 + i % 2 * 4, 61 + i * 10)) for i in range(6))

def lantern():
    d = ring(80, 60, 27) | ring(80, 60, 13) | dot(80, 60, 2)
    return d | loop((74, 25), (86, 25), (86, 32), (74, 32))

def chain():
    d = every(ring(56, y, 8, 11) for y in (28, 64))
    return d | path((56, 36), (56, 56)) | path((56, 72), (56, 86)) | path((56, 16), (56, 20))

def landing():
    return path((200, 16), (212, 62)) | ring(217, 80, 18) | ring(217, 80, 13)

def cog():
    t = np.degrees(np.arctan2(Y - 54, X - 56))
    r = np.hypot(X - 56, Y - 54)
    d = rim(r < 24 + 4 * (np.cos(np.radians(t * 10)) > 0)) | ring(56, 54, 6)
    return d | every(ray(56, 54, 7, 23, t) for t in range(18, 360, 72))

def sand():
    d = path((112, 26), (152, 26)) | path((112, 96), (152, 96))
    for s in (-1, 1):
        f = lambda *p: path(*((132 + s * x, y) for x, y in p))
        d |= f((17, 27), (17, 40), (12, 50), (2, 60), (2, 63), (12, 72), (17, 82), (17, 95))
    return d | path((120, 95), (132, 84), (144, 95)) | path((132, 64), (132, 82))

def rope():
    y = np.arange(16, 121, 3)
    f = lambda k: path(*zip(72 + 7 * np.sin(y * .11 + k), y))
    return f(0) | f(np.pi)

def wicks():
    d = ring(60, 46, 12, 4) | path((48, 46), (48, 92)) | path((72, 46), (72, 92))
    d |= path((48, 92), (72, 92)) | path((60, 46), (60, 37), (63, 32))
    return d | path((67, 49), (67, 64)) | path((54, 49), (54, 58))

def lens():
    """Where Falena rests. falena.asm knows where its middle is."""
    d = ring(127, 63, 27) | ring(127, 63, 13) | dot(127, 63, 3)
    return d | every(ray(127, 63, 14, 26, t) for t in range(0, 360, 45))

def counter():
    d = path((152, 16), (152, 40)) | ring(152, 45, 5) | path((134, 54), (170, 54))
    return d | path((134, 54), (131, 62), (131, 78), (152, 104), (173, 78), (173, 62), (170, 54))

def void():
    """Nothing: the hot air is enough to look at."""
    return X < 0

def portrait():
    d = loop((200, 72), (232, 72), (232, 102), (200, 102)) | ring(216, 92, 6)
    return d | every(ray(216, 92, 9, 13, t) for t in range(180, 361, 30))

def coral():
    d = path((100, 100), (100, 82), (80, 62), (68, 34)) | path((80, 62), (90, 36)) | path(
        (100, 82), (120, 60), (112, 36)) | path((120, 60), (134, 38))
    d |= lamp(68, 34) | lamp(90, 36) | lamp(112, 36) | lamp(134, 38)
    for x, y in ((166, 10), ):  # the night, in the hole of the roof
        d |= dot(x, y, .8)
    return d

def palms():
    d = X < 0
    for s in (-1, 1):
        f = lambda a, b, w: line(*((124 + s * x, y) for x, y in (a, b)), w=w)
        h = f((21, 78), (21, 70), 7.5)
        for a, b in (((15, 64), (13, 47)), ((21, 62), (21, 41)), ((27, 66), (30, 47)),
                     ((15, 78), (7, 67))):
            h |= f(a, b, 2.6)
        d |= rim(h)
    return d

def choir():
    """The two that stand and the bell; the third is behind it: choir.asm shows it."""
    v = X < 0
    v[96:144, 24:56] = singer(0)
    v[64:112, 200:232] = singer(1)
    v[16:72, 88:168] = tower()
    # a pillar under the second
    r, y = np.abs(X - 216), Y - .5
    return v | (y >= 112) & (y < 144) & ((r < 13) & (y < 115) | (r < 9) & (y > 117) & (r % 6 > 2) &
                                         (y < 139) | (r < 13) & (y > 140))

def prism():
    d = loop((146, 28), (162, 48), (150, 108), (113, 108), (124, 50)) | path(
        (146, 28), (138, 54), (128, 108)) | path((124, 50), (138, 54), (162, 48))
    for s in (-1, 1):
        d |= rim(np.hypot((X - 146 - s * 4) * .9, Y - 74) < 4) | path((146, 72), (146 + s * 3, 67))
    return d

def husk():
    d = ring(152, 66, 27) | ring(156, 68, 16, 18) | path((142, 41), (134, 30))
    return d | path((160, 40), (167, 32))

def elbow():
    d = ring(226, 60, 24, 28, 180, 270) | ring(226, 60, 8, 12, 180, 270)
    d |= path((226, 32), (239, 32)) | path((226, 48), (239, 48))
    d |= path((202, 60), (202, 92)) | path((218, 60), (218, 92))
    return d | loop((199, 70), (221, 70), (221, 75), (199, 75))

def screw():
    d = path((206, 28), (206, 88)) | path((222, 28), (222, 88))
    d |= every(path((206, y + 5), (222, y)) for y in range(30, 84, 18))
    return d | loop((194, 89), (234, 89), (234, 96), (194, 96))

def fan():
    d = ring(60, 56, 30) | ring(60, 56, 4)
    for i in range(5):
        a = np.radians(i * 72 + np.linspace(0, 45, 8))
        r = np.linspace(5, 28, 8)
        d |= path(*zip(60 + r * np.cos(a), 56 + r * np.sin(a)))
    return d

def flask():
    d = ring(120, 66, 21, 21, -72, 252) | path((108, 24), (132, 24))
    d |= path((113, 24), (113, 46)) | path((127, 24), (127, 46)) | path((101, 58), (139, 58))
    return d | ring(120, 66, 9, 5, 0, 180)

def oven():
    d = ring(130, 64, 17, 17, 180, 360) | path((113, 64), (113, 104)) | path((147, 64), (147, 104))
    return d | path((125, 58), (125, 104)) | path((135, 58), (135, 104))

def cage():
    d = path((144, 28), (144, 96))
    for i, w in enumerate((14, 19, 19, 14)):
        y = 34 + i * 14
        for s in (-1, 1):
            d |= path((144, y), (144 + s * w * .6, y - 5), (144 + s * w, y + 1), (144 + s * w, y + 9))
    return d

def drop():
    d = ring(128, 72, 19, 19, -25, 205)
    d |= path((128, 24), (125, 40), (111, 64)) | path((128, 24), (131, 40), (145, 64))
    return d | ring(128, 72, 12, 12, 100, 170)

def broken():
    c, s = np.cos(.62), np.sin(.62)
    q = lambda *p: path(*((88 + u * c - v * s, 78 + u * s + v * c) for u, v in p))
    d = q((-15, -18), (15, -18), (15, 20), (-15, 20), (-15, -18)) | q((-15, -18), (0, -29), (15, -18))
    d |= q((-15, -6), (-5, 2), (-15, 9)) | q((15, -10), (6, -4), (15, 4)) | q((0, 20), (2, 12))
    return d | ring(88 + 34 * s, 78 - 34 * c, 5)

def stair():
    d = path((18, 78), (30, 78), (30, 86), (42, 86), (42, 94), (54, 94), (54, 102), (63, 102))
    return d | path((70, 104), (78, 108)) | path((82, 116), (88, 111)) | path((18, 78), (18, 84))

def gaze():
    y = 22 * (1 - np.linspace(-1, 1, 17)**2)
    x = np.linspace(168, 232, 17)
    d = path(*zip(x, 72 - y)) | path(*zip(x, 72 + y)) | ring(200, 72, 14)
    return d | ring(200, 72, 3, 11)

def egg():
    d = ring(116, 70, 25, 34, -20, 200)
    return d | path((92, 58), (100, 50), (107, 60), (117, 47), (125, 58), (134, 50), (140, 58))

def tail():
    t = np.linspace(0, 4.6 * np.pi, 60)
    r = 28 * np.exp(-.13 * t)
    return path(*zip(56 - r * np.sin(-t), 70 + r * np.cos(t))) | path((56, 98), (24, 104))

def face():
    v = X < 0
    v[16:128, 48:208] = first.face()
    return v

def sleeper():
    """Asleep about the last light. Nothing of it in columns 13 to 22 of rows 10 to 15: the
    light and she talk there."""
    d = ring(142, 112, 60, 60, 205, 360)
    d |= ring(82, 100, 16, 14, 20, 300) | ring(78, 100, 7, 4, 0, 180)
    return d | path((202, 112), (212, 116))

def dial():
    """The hours are twelve, and the shadow of the fin says which."""
    d = ring(128, 98, 40, 13) | loop((106, 96), (106, 52), (144, 98))
    return d | every(path((128 + 32 * np.cos(a), 98 + 10 * np.sin(a)), (128 + 39 * np.cos(a), 98 + 12.4 * np.sin(a)))
                     for a in np.radians(range(0, 360, 60)))
