# What is on the wall of the four rooms where it takes part: the two lenses, and the two bosses
# that are part of the room. Everywhere else it is black. x to the right, y down, in dots.
import numpy as np
import first

Y, X = np.mgrid[0:176, 0:256] + .5
W = .62  # half a stroke: one dot

def path(*p):
    """A stroke through the points."""
    d = np.full(X.shape, 99.)
    for (a, b), (c, e) in zip(p, p[1:]):
        x, y = X - a - .5, Y - b - .5
        t = np.clip((x * (c - a) + y * (e - b)) / max((c - a)**2 + (e - b)**2, 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(x - t * (c - a), y - t * (e - b)))
    return d < W

def ring(x, y, r):
    t = np.radians(np.linspace(0, 360, 33))
    return path(*zip(x + r * np.cos(t), y + r * np.sin(t)))

def dot(x, y, r):
    return np.hypot(X - x - .5, Y - y - .5) < r

def loop(*p):
    return path(*p, p[0])

def ray(x, y, a, b, t):
    """From a to b dots out of x, y, at t degrees."""
    c, s = np.cos(np.radians(t)), np.sin(np.radians(t))
    return path((x + a * c, y + a * s), (x + b * c, y + b * s))

def every(q):
    return np.any(list(q), 0)

def lantern():
    d = ring(80, 60, 27) | ring(80, 60, 13) | dot(80, 60, 2)
    return d | loop((74, 25), (86, 25), (86, 32), (74, 32))

def lens():
    """Where Falena rests. falena.asm knows where its middle is."""
    d = ring(127, 63, 27) | ring(127, 63, 13) | dot(127, 63, 3)
    return d | every(ray(127, 63, 14, 26, t) for t in range(0, 360, 45))

def choir():
    """A rope and its knot: the bell that hangs from them is choir.asm's."""
    return (Y > 16) & (Y < 48) & (X > 123) & (X < 125) | ring(123.5, 51.5, 3) | dot(123.5, 51.5, 1.5)

def face():
    v = X < 0
    v[16:128, 48:208] = first.face()
    return v
