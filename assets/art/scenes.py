# Sculptures behind the rooms, as distance fields.
import numpy as np

N = np.newaxis

def sm(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)

def smax(a, b, k):
    return -sm(-a, -b, k)

def ell(p, c, r):
    return (np.linalg.norm((p - np.array(c)) / np.array(r), axis=-1) - 1) * min(r)

def cap(p, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float)
    ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - a - t[..., N] * ab, axis=-1) - (ra + (rb - ra) * t)

def box(p, c, r, e=.03):
    q = np.abs(p - np.array(c)) - np.array(r)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - e

def tor(p, c, R, r):
    q = p - np.array(c)
    return np.hypot(np.hypot(q[..., 0], q[..., 1]) - R, q[..., 2]) - r

def mir(p):
    p = p.copy()
    p[..., 0] = np.abs(p[..., 0])
    return p

def at(p, x, y):
    """Where p is in dots of the screen, from the dot x, y, and down."""
    return p[..., 0] * 42.6 + 128 - x, 91.5 - y - p[..., 1] * 42.6

def bar(x, y, a, b, w):
    """A stroke of width w from a to b, flat."""
    u, v = b[0] - a[0], b[1] - a[1]
    t = np.clip(((x - a[0]) * u + (y - a[1]) * v) / (u * u + v * v), 0, 1)
    return np.hypot(x - a[0] - t * u, y - a[1] - t * v) - w

def cut(d, z, t):
    """A flat shape in dots, t thick."""
    return np.maximum(d / 42.6, np.abs(z) - t)

def moon(p):
    d = np.full(p.shape[:-1], 9.)
    for x, h, r, z in ((-2.6, .7, .35, -.6), (-1.9, -.1, .25, 0), (1.7, .3, .3, -.3),
                       (2.5, 1.5, .42, -.8), (3.2, .4, .3, 0), (.9, -.5, .22, .2)):
        d = np.minimum(d, cap(p, (x, -2.2, z), (x + .25, h, z), r * 1.5, .03) * .9)
        d = np.minimum(
            d,
            cap(p, (x + .1, -.6 + h * .3, z), (x + .7, h * .6 + .1, z + .2), r * .4, .02) * .9)
    # wreck
    d = sm(d, cap(p, (-1.7, -1.55, 1.0), (-.2, -1.15, 1.0), .36, .12), .05)
    d = np.minimum(d, cap(p, (-1.5, -1.5, .9), (-2.1, -.6, .5), .10, .03))
    return d

def gate(p):
    """The way into Vesper: three arches, one inside the other, and light from below."""
    x, y = at(p, 128, 78)
    z = p[..., 2] * 42.6
    x = np.abs(x)
    d = np.full(x.shape, 99.)
    for R, w, f in ((86, 9, 22), (68, 6, 8), (54, 4, -6)):
        r = np.where(y < 0, np.hypot(x, y * 1.32), x)
        b = np.maximum(np.abs(r - R) - w, np.maximum(np.abs(z - f) - 7, y - 66))
        a = np.where(y < 0, np.arctan2(y * 1.32, x) * R, y)
        if w > 5: b = np.maximum(b, 1.1 - np.abs((a + 8) % 17 - 8.5))  # its stones
        d = np.minimum(d, b)
    return d / 42.6 * .6

def vesper(p):
    """The whole lighthouse: the lamp, the ground, and under it six floors, one a zone."""
    x, y = at(p, 60, 0)
    z = p[..., 2] * 42.6
    r = np.hypot(x, z)
    d = np.maximum(r - np.interp(y, (18, 30), (1, 17)), np.abs(y - 24) - 6)
    d = np.minimum(d, np.maximum(np.maximum(np.abs(np.abs(x) - 11) - 2, np.abs(z) - 5), np.abs(y - 38) - 9))
    d = np.minimum(d, np.hypot(r, y - 39) - 5)
    d = np.minimum(d, np.maximum(r - 21, np.abs(y - 48) - 2))
    d = np.minimum(d, np.maximum(r - np.interp(y, (50, 144), (13, 21)), np.abs(y - 97) - 47))
    d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - 42, np.abs(z) - 20), np.abs(y - 60) - 2.5))
    for i in range(6):
        d = np.maximum(d, 2.4 - np.hypot(x - (-6, 5)[i % 2], np.maximum(np.abs(y - 70 - i * 13) - 1.2, 0)))
    return d / 42.6 * .7

def chair(p):
    """One empty chair, a round hole in its tall back."""
    p = (p - np.array([-1.5, -.1, 0])) / .95
    c = np.cos(.95)
    s = np.sin(.95)
    p = np.stack([p[..., 0] * c + p[..., 2] * s, p[..., 1], p[..., 2] * c - p[..., 0] * s], -1)
    d = smax(box(p, (-.5, .6, 0), (.07, 1.05, .52)),
             .24 - np.hypot(p[..., 1] - 1.05, p[..., 2]), .02)
    d = np.minimum(d, box(p, (.1, -.5, 0), (.62, .08, .52)))
    for x in (-.5, .62):
        for z in (-.44, .44):
            d = np.minimum(d, cap(p, (x, -.5, z), (x, -2.3, z), .08, .08))
    return d * .7

def lantern(p):
    """The great lamp: one bulb of glass, ring inside ring."""
    p = (p - np.array([-.94, .28, 0])) / .86
    y = p[..., 1]
    r = np.hypot(p[..., 0], p[..., 2])
    q = np.hypot(p[..., 0], y)
    d = np.linalg.norm(p, axis=-1) - 1.12 + .07 * np.clip(np.cos(q * 17), -.3, 1)
    d = np.minimum(d, ell(p, (0, 0, 1.0), (.24, .24, .2)))
    for h, a, b in ((1.12, .50, .13), (-1.12, .55, .13)):
        d = np.minimum(d, np.maximum(r - a, np.abs(y - h) - b))
    return np.minimum(d, np.maximum(r - .24, np.maximum(y + 1.2, -2.8 - y))) * .6

def lens(p):
    """Flat, as the choir is: skies.py draws them."""
    return np.full(p.shape[:-1], 9.)

choir = face = dial = lens

def chain(p):
    """One great chain; its open links hang between the ledges."""
    d = np.full(p.shape[:-1], 9.)
    for i in range(8):
        k = p - np.array([0, 1.82 - .47 * i, .2])
        q = np.hypot(k[..., 0], np.maximum(np.abs(k[..., 1]) - .05, 0))
        e = np.hypot(q - .31, k[..., 2]) - .115
        d = np.minimum(d, cap(k, (0, -.2, 0), (0, .2, 0), .12, .12) if i % 2 < 1 else e)
    return d * .85

def landing(p):
    """The great pendulum, stopped at the end of its swing."""
    d = cap(p, (1.02, 1.9, 0), (1.72, .25, 0), .055, .055)
    q = p - np.array([1.80, .04, 0])
    d = np.minimum(
        d,
        smax(
            np.linalg.norm(q / np.array([1, 1, .45]), axis=-1) - .68,
            -(np.abs(np.hypot(q[..., 0], q[..., 1]) - .53) - .035), .02) * .45)
    return d

def cog(p):
    """One great wheel, more than the room can hold."""
    q = p - np.array([-2.45, -.12, 0])
    r = np.hypot(q[..., 0], q[..., 1])
    a = np.arctan2(q[..., 1], q[..., 0])
    z = np.abs(q[..., 2])
    k = np.clip(np.cos(a * 18) * 2.2, -1, 1)
    d = np.maximum(np.maximum(r - 1.72 - .13 * k, 1.18 - r), z - .16)
    s = np.abs(np.sin(a * 2.5)) * r / 2.5
    d = np.minimum(d, np.maximum(np.maximum(s - .11, z - .09), r - 1.3))
    return np.minimum(d, np.maximum(r - .45, z - .22)) * .55

def wicks(p):
    """One candle, never lit. It stands on the ledge."""
    q = p - np.array([-1.62, 0, 0])
    r = np.hypot(q[..., 0], q[..., 2])
    a = np.arctan2(q[..., 2], q[..., 0])
    y = q[..., 1]
    d = smax(r - .38, y - 1.02 + .08 * np.cos(a - .6), .06)
    for t, l in ((.5, -.1), (1.25, .45), (1.9, -.4), (2.7, .2)):
        c, s = .38 * np.cos(t), .38 * np.sin(t)
        d = sm(d, cap(q, (c, .96, s), (c, l, s), .06, .10), .05)
    return np.minimum(np.maximum(d, -.70 - y), cap(q, (0, 1.0, 0),
                                                   (.07, 1.40, 0), .05, .04)) * .7

def counter(p):
    """One weight, hanging still, its point down."""
    q = p - np.array([.45, .1, 0])
    y = q[..., 1]
    r = np.hypot(q[..., 0], q[..., 2])
    w = np.interp(y, (-1.25, -.35, .25, .42, .55), (.02, .70, .70, .55, .2))
    d = np.maximum(r - w, np.maximum(-1.27 - y, y - .55)) * .6
    d = np.maximum(d, .04 - np.hypot(r - .72, y + .02))
    d = np.minimum(d, tor(q, (0, .72, 0), .17, .055))
    return np.minimum(d, cap(q, (0, .88, 0), (0, 2.4, 0), .045, .045)) * .85

def sand(p):
    """An hourglass on its stone, nearly run out."""
    q = p - np.array([.19, .40, 0])
    x = np.abs(q[..., 0])
    y = q[..., 1]
    r = np.hypot(x, q[..., 2])
    z = np.abs(q[..., 2])
    w = .07 + .62 * np.sin(np.clip(np.abs(y) / 1.0, 0, 1) * 2.25)**.9
    d = np.maximum(np.maximum(np.abs(x - w) - .045, z - .05),
                   np.abs(y) - 1.0) * .6
    for h in (-1.05, 1.05):
        d = np.minimum(d, np.maximum(r - .78, np.abs(y - h) - .075))
    d = np.minimum(d, np.maximum(r - w + .13, np.maximum(-.96 - y, y + .42 + r * .6)) * .5)
    return np.minimum(d,
                      np.maximum(r - w + .13, np.maximum(.1 - y, y - .30)) * .5)

def rope(p):
    """One great rope of three strands, down through the floor."""
    x = p[..., 0] + 1.31
    z = p[..., 2]
    a = p[..., 1] * 3.2
    d = np.full(x.shape, 9.)
    for k in range(3):
        b = a + k * 2 * np.pi / 3
        d = np.minimum(d,
                       np.hypot(x - .21 * np.cos(b), z - .21 * np.sin(b)) - .235)
    return d * .7

def void(p):
    """Nothing: the hot air is enough to look at."""
    return np.full(p.shape[:-1], 9.)

def portrait(p):
    """Who built Vesper, in a frame: a face with seven rays. It is seen again."""
    x, y = at(p, 216, 90)
    d = np.abs(np.maximum(np.abs(x) - 20, np.abs(y) - 30)) - 2
    y = y - 6
    f = np.hypot(x * 1.15, y) - 11.5
    for i in (-1, 1):  # eyes shut
        f = np.maximum(f, 1 - np.maximum(np.abs(x - i * 5) - 3, np.abs(y + 1)))
    f = np.maximum(f, 1 - np.maximum(np.abs(x) - 3, np.abs(y - 6)))
    for i in range(7):
        a = np.radians(30 * i - 90)
        u, v = np.sin(a), -np.cos(a)
        f = np.minimum(f, bar(x, y, (14.5 * u, 14.5 * v), (17 * u, 20 * v), 1.5))
    return cut(np.minimum(d, f), p[..., 2], .08) * .7

def coral(p):
    """A tree of salt. Four keepers went no further, and hung their lanterns on it."""
    d = np.full(p.shape[:-1], 9.)
    ends = []

    def grow(a, g, l, w, n):
        nonlocal d
        b = (a[0] + l * np.sin(g), a[1] + l * np.cos(g), 0)
        d = sm(d, cap(p, (a[0], a[1], 0), b, w, w * .74), .03)
        if n:
            for s in (-1, 1):
                grow(b, g + s * (.46 + .05 * n), l * .74, w * .72, n - 1)
        else:
            ends.append(b)

    grow((-.48, -1.5), 0, 1.15, .24, 3)
    for i in (2, 3, 4, 5):
        x, y = at(p, 128 + ends[i][0] * 42.6, 91.5 - ends[i][1] * 42.6)
        y = 11 - y
        f = np.maximum(np.abs(x) - .6, np.abs(y - 6) - 5)
        f = np.minimum(f, np.abs(np.maximum(np.abs(x) - 5, np.abs(y + 5) - 6)) - 1)
        f = np.minimum(f, np.maximum(np.abs(x) - 1.2, np.abs(y + 5) - 2))
        d = np.maximum(d, 2 - np.maximum(np.abs(x) - 6, np.abs(y + 5) - 7) / 42.6 - 2)
        d = np.minimum(d, cut(f, p[..., 2] - .1, .05))
    return d * .8

def palms(p):
    """Two hands, open, and nothing in them."""
    q = mir(p)
    d = sm(cap(q, (.68, -1.6, 0), (.70, -.60, .1), .19, .23),
           ell(q, (.68, -.22, .15), (.36, .44, .17)), .15)
    for i, (x, l, t) in enumerate(
        ((.42, .72, -.02), (.62, .88, .06), (.83, .80, .16), (1.02, .60, .28))):
        d = sm(d, cap(q, (x, .05, .15), (x + t, .05 + l, .22), .105, .085), .03)
    return np.maximum(sm(d, cap(q, (.42, -.35, .25),
                                (.13, .12, .35), .11, .09), .05), -1.28 - p[..., 1]) * .9

def prism(p):
    """One crystal of salt, leaning, and a small moth that never got out."""
    x = p[..., 0] - .25
    y = p[..., 1] + .1
    z = p[..., 2]
    c, s = np.cos(.30), np.sin(.30)
    x, y = x * c - y * s, x * s + y * c
    d = np.full(x.shape, -9.)
    for i in range(6):
        a = i * np.pi / 3 + .35
        n = np.cos(a) * x + np.sin(a) * z
        d = np.maximum(d, np.maximum(n - .62, (n + (y - 1.65) * .62) * .85))
    d = np.maximum(d, -1.95 - y)
    x, y = at(p, 139, 82)
    x, y = np.abs(x * c + y * s) / 1.2, (y * c - x * s) / 1.2
    y = -y
    m = np.maximum(np.abs(x) - 1.6, np.abs(y) - 9)
    m = np.minimum(m, np.hypot((x - 8) * .8 - (y - 5) * .3, (y - 5) * 1.1) - 6)
    m = np.minimum(m, np.hypot(x - 6, y + 6) - 4.4)
    m = np.minimum(m, bar(x, y, (1, 9), (5, 15), .9))
    return np.maximum(d, -m / 42.6) * .8

def husk(p):
    """A keeper's hood, all salt, and nobody in it."""
    q = p - np.array([0, .30, 0])
    x, y, z = q[..., 0], q[..., 1], q[..., 2]
    d = ell(q, (0, 0, 0), (1.12, 1.05, .95))
    d = sm(d, cap(q, (-.75, -1.5, -.1), (.75, -1.5, -.1), .42, .42), .30)
    d = np.maximum(d, .74 - np.hypot(x - .20, (y + .10) * 1.06))
    # it has split
    k = np.abs(x + .50 + .10 * np.sign(np.sin(y * 13))) - .025
    d = np.maximum(d, -np.maximum(k, .35 - y))
    d = np.minimum(d, cap(q, (-.38, .9, 0), (-.68, 1.30, 0), .09, .07))
    d = np.minimum(d, cap(q, (.38, .9, 0), (.70, 1.34, 0), .09, .07))
    return np.minimum(d, cap(q, (.70, 1.36, 0), (1.40, 1.30, 0), .07, .05)) * .8

def elbow(p):
    """One pipe: out of the wall, and down."""
    x = 1.95 - p[..., 0]
    y = p[..., 1]
    z = p[..., 2]
    q = np.hypot(x + .30, y - .55) - .62
    r = np.where((x > -.30) & (y > .55), np.hypot(q, z), 9.)
    r = np.minimum(r, np.where(y <= .55, np.hypot(x - .32, z), 9.))
    r = np.minimum(r, np.where(x <= -.30, np.hypot(y - 1.17, z), 9.))
    d = r - .36
    for h in (-.95, .42):
        d = np.minimum(d, np.maximum(r - .47, np.abs(y - h) - .08))
    return np.minimum(d, np.maximum(np.maximum(r - .47, np.abs(x + .36) - .08), .6 - y)) * .7

def screw(p):
    """The screw of the press, and the plate it drives."""
    p = p - np.array([1.66, 0, 0])
    x = p[..., 0]
    z = p[..., 2]
    y = p[..., 1]
    r = np.hypot(x, z)
    a = np.arctan2(x, z)
    t = (y * 2.6 + a / (2 * np.pi)) % 1
    d = np.maximum(r - .30 - .18 * (1 - np.abs(t * 2 - 1)), -.45 - y) * .55
    d = np.minimum(d, np.maximum(r - .92, np.abs(y + .76) - .17))
    return np.minimum(d, np.maximum(r - .48,
                                    np.abs(y + .50) - .10))

def fan(p):
    """The wheel of the turbine in its ring of iron. The air has to come back to turn it."""
    q = (p - np.array([-1.57, .68, 0])) / .56
    r = np.hypot(q[..., 0], q[..., 1])
    a = np.arctan2(q[..., 0], q[..., 1])
    d = ell(q, (0, 0, .1), (.30, .30, .25))
    w = 2 * np.pi / 9
    b = (a - .55 * r + w / 2) % w - w / 2
    s = b * np.clip(r, .2, 9)
    d = np.minimum(
        d,
        np.maximum(np.maximum(np.abs(s) - .07 - .13 * r, r - 1.42),
                   np.abs(q[..., 2] - s * .8) - .05) * .5)
    t = np.maximum(np.abs(r - 1.70) - .14, np.abs(q[..., 2]) - .2)
    k = np.abs((a + w / 2) % w - w / 2) * r
    t = np.maximum(t, .055 - np.hypot(k, r - 1.70))
    return np.minimum(d, t * .8) * .5

def flask(p):
    """A bottle of oil. What they took is asleep in it."""
    q = p - np.array([-.19, .27, 0])
    y = q[..., 1]
    x = np.abs(q[..., 0])
    w = np.interp(y, (-1.35, -1.2, -.9, -.5, -.1, .25, .5, .7, 1.25, 1.35),
                  (.55, .85, 1.02, 1.03, .86, .52, .28, .22, .22, .36))
    d = np.maximum(np.maximum(np.abs(x - w) - .05,
                              np.abs(q[..., 2]) - .05),
                   np.abs(y) - 1.35) * .6
    z = np.abs(q[..., 2]) - .05
    oil = np.maximum(np.maximum(x - w + .13, np.maximum(-1.3 - y, y - .02)), z)
    lid = np.maximum(np.abs(y + .22 + .20 * (1 - (x / .5)**2)) - .045, x - .5)
    for i in (0, .27):
        lid = np.minimum(lid, bar(x, y, (i, -.42 + i * .22), (i * 1.4, -.58 + i * .3), .03))
    return np.minimum(d, np.maximum(oil, -lid) * .6)

def oven(p):
    """One mouth of iron, shut."""
    x = p[..., 0] - .10
    y = p[..., 1] - .45
    z = np.abs(p[..., 2])
    r = np.hypot(x, np.maximum(y, 0))
    d = np.maximum(np.maximum(np.abs(r - .54) - .095, z - .2), -2.2 - y)
    g = np.abs((x + .13) % .26 - .13) - .05
    return np.minimum(d, np.maximum(np.maximum(g, z - .06), np.maximum(r - .5, -2.2 - y))) * .8

def cage(p):
    """The ribs of something that swam, as tall as the room: a spine and seven pairs."""
    x, y = at(p, 144, 0)
    x = np.abs(x)
    z = p[..., 2] * 42.6
    d = np.maximum(np.hypot(x, z) - 3.8 - 1.7 * np.cos(y * np.pi / 5), np.maximum(18 - y, y - 138))
    for i in range(7):
        w = 31 - 1.15 * (i - 2.5)**2
        t = np.clip(x / w, 0, 1)
        h = 24 + 15.5 * i - 8 * np.sin(t * np.pi) + 22 * t**3
        d = np.minimum(d, np.maximum(np.hypot((y - h) * .75, z - 14 * np.sin(t * 2.6)) - 3.9 * (1 - .6 * t), x - w))
    return d / 42.6 * .55

def drop(p):
    """One drop of oil, about to fall."""
    y = p[..., 1] - .42
    r = np.hypot(p[..., 0], p[..., 2])
    w = np.interp(y, (-.98, -.93, -.80, -.55, -.25, .1, .5, .9, 1.3, 1.7),
                  (.02, .26, .52, .72, .77, .66, .42, .22, .13, .18))
    return np.maximum(r - w, -.98 - y) * .55

def broken(p):
    """The fifth lantern, fallen, its glass broken. Someone came this far."""
    x, y = at(p, 84, 98)
    c, s = np.cos(.62), np.sin(.62)
    u, v = x * c + y * s, y * c - x * s
    f = np.maximum(np.abs(u) - 27, np.abs(v - 34) - 4)
    f = np.minimum(f, np.maximum(np.abs(np.abs(u) - 21) - 3, np.abs(v - 4) - 28))
    f = np.minimum(f, np.maximum(np.abs(u) - 27 - (v + 24) * 1.1, np.abs(v + 32) - 8))
    f = np.minimum(f, np.abs(np.hypot(u, v + 51) - 9) - 2.2)
    f = np.minimum(f, np.maximum(np.abs(u) - 6, np.abs(v - 26) - 5))
    # what is left of the glass, and the cold wick
    f = np.minimum(f, bar(u, v, (0, 22), (3, 14), 1.3))
    for a, b, e in (((-19, -10), (-7, 2), (-19, 14)), ((19, -20), (4, -16), (19, -4)), ((19, 8), (10, 14), (19, 24))):
        for i, j in ((a, b), (b, e)):
            f = np.minimum(f, bar(u, v, i, j, .9))
    for i, h in ((60, 5), (70, 9), (82, 4)):
        f = np.minimum(f, np.maximum(np.abs(x - i) - (y - 45 + h) * .4, np.abs(y - 45 + h / 2) - h / 2))
    return cut(f, p[..., 2], .12) * .6

def stair(p):
    """A stair seen from the side, step after step, until it breaks and falls."""
    x, y = at(p, 18, 88)
    d = np.full(x.shape, 99.)
    q = [(0, 0), (13, 0), (13, 11), (26, 11), (26, 22), (39, 22), (39, 33), (47, 33)]
    for a, b in zip(q, q[1:]):
        d = np.minimum(d, np.maximum(np.maximum(min(a[0], b[0]) - 3 - x, x - max(a[0], b[0]) - 3),
                                     np.maximum(min(a[1], b[1]) - 3 - y, y - max(a[1], b[1]) - 3)))
    for a, b, g, w in ((61, 39, .45, 6.5), (75, 46, -.5, 5), (86, 51, .8, 3)):
        c, s = np.cos(g), np.sin(g)
        u, v = (x - a) * c + (y - b) * s, (y - b) * c - (x - a) * s
        d = np.minimum(d, np.maximum(np.abs(u) - w, np.abs(v) - 2.8))
    return cut(d, p[..., 2], .2) * .6

def gaze(p):
    """One eye, wide open in the dark, its pupil a slit."""
    x, y = at(p, 200, 76)
    h = 28 * np.clip(1 - (x / 38)**2, 0, 1)
    r = np.hypot(x, y)
    d = np.maximum(np.abs(np.abs(y) - h) - 2.6, np.abs(x) - 38)
    i = np.maximum(r - 21, 1.3 - np.abs(r - 17))
    i = np.maximum(i, 4.5 * np.sqrt(np.clip(1 - (y / 15)**2, 0, 1)) - np.abs(x))
    i = np.maximum(np.maximum(i, 3.5 - np.hypot(x + 9, y + 9)), np.abs(y) - h + 5)
    return cut(np.minimum(d, i), p[..., 2], .1) * .55

def egg(p):
    """One egg, and what was in it is gone."""
    q = p - np.array([-.55, .12, 0])
    x = q[..., 0]
    y = q[..., 1]
    d = ell(q, (0, 0, 0), (1.0, 1.38, 1.0))
    c = .38 + .24 * np.abs((x * 2.6) % 2 - 1) + .30 * x
    return np.maximum(np.maximum(d, -d - .07), y - c) * .7

def tail(p):
    """The end of something very long, curled up asleep."""
    x = p[..., 0] + 1.62
    y = p[..., 1] - .10
    z = p[..., 2]
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    d = np.full(r.shape, 9.)
    for k in range(3):
        t = (-np.pi / 2 - a) % (2 * np.pi) + 2 * np.pi * k
        R = .90 * np.exp(-.115 * t)
        w = .21 * np.exp(-.125 * t)
        d = np.minimum(d, np.where(t < 15,
                                   np.hypot(r - R, z) - w, 9.))
    return np.minimum(d, cap(p, (-1.62, -.80, 0), (-2.9, -1.0, 0), .21, .25)) * .7

def sleeper(p):
    """What the lamp has burned: it lies round the light, one eye closed."""
    x = .28 - p[..., 0]
    y = p[..., 1] + 1.0
    z = p[..., 2]
    r = np.hypot(x, y)
    t = np.clip(np.arctan2(y, x) / np.pi, 0, 1)
    w = .46 * (1 - t)**.75 + .05
    d = np.where(
        y > -.4,
        np.hypot(r - 1.50 - .10 * np.sin(t * np.pi), z) - np.where((y < 0) & (x < 0), .05, w),
        9.)
    q = np.stack([x, p[..., 1], z], -1)
    d = sm(d, ell(q, (1.55, -.62, .15), (.80, .56, .45)), .15)
    e = np.hypot(x - 1.62, p[..., 1] + .42)
    return smax(d, -np.maximum(np.maximum(np.abs(e - .27) - .05, p[..., 1] + .50), -z),
                .01) * .6
