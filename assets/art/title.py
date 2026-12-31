# The title: the T of the name goes on down, a lighthouse with a window for each zone.
# scr is what the tape loads.
import numpy as np
from paint import B

tb = np.zeros((192, 256), bool)
ta = np.full((24, 32), 0x47)
yy, xx = np.mgrid[0:192, 0:256]

def poly(p):
    r = np.zeros((192, 256), bool)
    j = len(p) - 1
    for i in range(len(p)):
        (xi, yi), (xj, yj) = p[i], p[j]
        if yi != yj:
            r ^= ((yi > yy + .5) != (yj > yy + .5)) & (xx + .5 < (xj - xi) * (yy + .5 - yi) /
                                                       (yj - yi) + xi)
        j = i
    return r

# letters 34 by 44: outlines, holes last
L = dict(S=[[(7, 0), (34, 0), (34, 8), (10, 8), (8, 10), (8, 16), (10, 18), (28, 18), (34, 24),
             (34, 37), (27, 44), (0, 44), (0, 36), (24, 36), (26, 34), (26, 28), (24, 26),
             (6, 26), (0, 20), (0, 7)]],
         P=[[(0, 0), (27, 0), (34, 7), (34, 20), (27, 27), (8, 27), (8, 44), (0, 44)],
            [(8, 8), (24, 8), (26, 10), (26, 17), (24, 19), (8, 19)]],
         E=[[(0, 0), (34, 0), (34, 8), (8, 8), (8, 18), (27, 18), (27, 26), (8, 26), (8, 36),
             (34, 36), (34, 44), (0, 44)]],
         C=[[(8, 0), (34, 0), (34, 8), (12, 8), (8, 12), (8, 32), (12, 36), (34, 36), (34, 44),
             (8, 44), (0, 36), (0, 8)]],
         T=[[(0, 0), (34, 0), (34, 8), (21, 8), (21, 44), (13, 44), (13, 8), (0, 8)]],
         R=[[(0, 0), (27, 0), (34, 7), (34, 19), (28, 26), (34, 44), (25, 44),
             (19, 27), (8, 27), (8, 44), (0, 44)],
            [(8, 8), (24, 8), (26, 10), (26, 17), (24, 19), (8, 19)]],
         O=[[(8, 0), (26, 0), (34, 8), (34, 36), (26, 44), (8, 44), (0, 36), (0, 8)],
            [(12, 8), (22, 8), (26, 12), (26, 32), (22, 36), (12, 36), (8, 32), (8, 12)]],
         I=[[(13, 0), (21, 0), (21, 44), (13, 44)]],
         D=[[(0, 0), (24, 0), (34, 10), (34, 34), (24, 44), (0, 44)],
            [(8, 8), (21, 8), (26, 13), (26, 31), (21, 36), (8, 36)]])
x = 12
for c in 'SPECTROID':
    r = np.zeros((192, 256), bool)
    for p in L[c]:
        r ^= poly([((a - 13 * (c == 'I')) * .68 + x, b + 14) for a, b in p])
    e = r & ~np.roll(r, (1, 1), (0, 1))
    sh = 1.05 - (yy - 14) / 52
    tb |= (r & (sh > B[yy % 8, xx % 8])) | e
    x += 13 if c == 'I' else 28
ta[1:3] = 0x47
ta[3:5] = 0x45
ta[5:8] = 0x41
X, Y = xx - 135.5, yy - 143.5
r = np.hypot(X, Y)
w = np.interp(yy, (66, 76, 124), (3, 28, 6))
u = X / w
edge = (yy - 66) % 14 < 2
body = (yy > 65) & (yy < 124) & (abs(X) < w + 2 * edge)
tb |= (yy > 56) & (yy < 67) & (abs(X) < 3)
# a drum, narrower at each floor
tb |= body & ((.95 - .75 * (u + .5)**2 > B[yy % 8, xx % 8]) |
              (abs(X) > w - 1.5) | edge) & ~((yy - 66) % 14 == 2)
# and what asks, at the bottom of it
tb |= (r < 5) | (abs(r - 14) < 1.3) | (abs(r - 24)
                                       < .8) | (abs(r - 31) < .8) & (xx + yy & 1 > 0)
ta[8:] = 0x41
ta[16:20, 15:19] = 0x45
ta[17:19, 16:18] = 0x47
for x, y in ((128, 72), (136, 88), (128, 104)):  # somebody left the light on
    tb[y:y + 8, x:x + 8] = 0
    tb[y + 1:y + 7, x + 2:x + 6] = 1
    tb[y + 1, x + 2] = tb[y + 1, x + 5] = 0
    ta[y // 8, x // 8] = 0x46
raw = bytearray(6912)
pk = np.packbits(tb, axis=1)
for y in range(192):
    o = (y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2
    raw[o:o + 32] = pk[y].tobytes()
raw[6144:] = bytes(ta.astype('uint8').ravel())
scr = bytes(raw)
