# The First, drawn. One ink: the game sets the colours, cell by cell.
import numpy as np

def face():
    """The First: a face of stone, asleep, and its seven rays. 160 by 112; the eyes are eye(k), the brow is brow()."""
    k = 6
    yy, xx = np.mgrid[0:112 * k, 0:160 * k]
    x = (xx + .5) / k - 80
    y = (yy + .5) / k - 69
    ax = np.abs(x)
    # a groove round it
    q = (ax / 48)**2.6 + (np.abs(y) / np.where(y < 0, 43, 42.5))**2.4
    v = q < 1
    v &= ~((q > .76) & (q < .86))
    # nose
    v &= ~((np.abs(ax - (5.5 + 2.2 * np.clip((y - 2) / 20, 0, 1)**2)) < .8) & (y > -6) &
           (y < 20))
    v &= ~((np.abs(y - 20 - .05 * (8 - ax)**2 + 2) < .9) & (ax < 8))
    # mouth, shut
    v &= ~((np.abs(y - 28.5 - .006 * x * x) < 1.1) & (ax < 17))
    v &= ~((np.abs(y - 34.5) < .7) & (ax < 7))
    for a, r in ((0, 67), (30, 74), (60, 76), (90, 80)):
        s, c = np.sin(np.radians(a)), np.cos(np.radians(a))
        u = ax * s - (y + 4) * c
        w = np.abs(ax * c + (y + 4) * s)
        b = 1 / ((s / 48)**2.4 + (c / 39)**2.4)**(1 / 2.4) + (9 if a == 30 else 6)
        v |= (u > b) & (u < r) & (w < 5.6 * (r - u) / (r - b) + .6)
    v = v.reshape(112, k, 160, k).mean((1, 3)) > .5
    v[32:48, 72:88] = brow()
    e = eye(0)
    v[56:72, 40:72] = e
    v[56:72, 88:120] = e[:, ::-1]
    return v

def eye(k):
    """Its left eye, 32 by 16: 0 shut, 1 half open, 2 open, 3 and 4 looking left and right. The other is the mirror."""
    y, x = np.mgrid[0:16, 0:32] + .5
    x -= 16
    if k == 0: return np.abs(y - 9 - .018 * (256 - x * x) + 1.5) > 1.1
    h = np.sqrt(np.clip(1 - (x / 15.6)**2, 0, 1))
    v = np.ones((16, 32), bool)
    if k == 1:
        v[(y > 8) & (y < 8 + 7.6 * h)] = 0
        v[8:, 8:24] = 0
        return v | ((np.hypot(x, y - 8) < 6.2) & (y > 9))
    v = np.abs(y - 8) > 8.4 * h
    v[:, 8:24] = 0
    look = (0, -1, 1)[k - 2]
    r = np.hypot(x - 3.2 * look, y - 8)
    return v | (np.hypot(x - 1.4 * look, y - 8) < 6.6) & ~((r > 3) & (r < 4.4))

def brow():
    """The mark on its brow, 16 by 16: a ring in a ring."""
    y, x = np.mgrid[0:16, 0:16] - 7.5
    r = np.hypot(x, y)
    return ((r > 4.6) & (r < 7)) | (r < 2.3)

# the cells of each ray in the picture, across and down, from left to right
RAYS = (((0, 7), (0, 8), (1, 7), (1, 8), (2, 7), (2, 8), (3, 7),
         (3, 8)), ((1, 3), (2, 3), (2, 4), (3, 3), (3, 4), (3, 5),
                   (4, 4)), ((5, 0), (5, 1), (5, 2), (6, 0), (6, 1), (6, 2), (7, 1),
                             (7, 2)), ((9, 0), (9, 1), (9, 2), (10, 0), (10, 1), (10, 2)),
        ((12, 1), (12, 2), (13, 0), (13, 1), (13, 2), (14, 0), (14, 1),
         (14, 2)), ((15, 4), (16, 3), (16, 4), (16, 5), (17, 3), (17, 4), (18, 3)),
        ((16, 7), (16, 8), (17, 7), (17, 8), (18, 7), (18, 8), (19, 7), (19, 8)),
        )
