# What hangs behind each sculpture. No two are alike.
import numpy as np
from actors import singer, tower
import first
from scipy.ndimage import gaussian_filter

INK = {1: (0, 0, 1), 2: (1, 0, 0), 3: (1, 0, 1), 5: (0, 1, 1)}
ONE = ('chair', 'lantern', 'chain', 'vesper', 'landing', 'cog', 'wicks', 'counter', 'sand', 'rope',
       'lens', 'dial', 'void', 'portrait', 'coral', 'palms', 'prism', 'husk', 'elbow', 'screw',
       'fan', 'flask', 'oven', 'cage', 'drop', 'broken', 'stair', 'gaze', 'egg', 'tail',
       'sleeper', 'choir', 'face')  # scenes of one shape

def sky(back, th, xx, yy, R, an, img):
    ink = np.array(INK[1 if th == 1 else 2 if th == 2 else 3], float)
    f = lambda a: np.clip(a, 0, 1)[..., None] * ink
    ring = lambda r, w: np.exp(-((R - r) / w)**2)
    fade = np.clip(1 - R / 118, 0, 1)
    if back == 'moon':
        n = np.random.default_rng(2).standard_normal(xx.shape)
        n = gaussian_filter(n, 5, mode='wrap')
        n /= n.std()
        q = np.hypot(xx - 176, yy - 52)
        sh = np.clip(.35 + (176 - xx) / 60 + (52 - yy) / 90, 0, 1) * (1 + .18 * n)
        img = np.where(q < 37, sh,
                       np.exp(-(q - 37) / 16) * .35)[..., None] * np.array((1, .15, 1))
        st = np.random.default_rng(4).random(xx.shape) > .9975
        img[st & (q > 45) & (yy < 130)] = 1
        return img
    if back == 'gate':  # the light in the gate, a fan that opens from the floor
        x, y = xx - 127.5, yy - 142
        t = np.arctan2(x, -y) * 20 / np.pi
        q = np.hypot(x, np.minimum(yy - 78, 0) * 1.32)
        v = (np.abs(t - np.round(t)) < .27) & (q < 45) & (np.hypot(x, y) > 26) & (yy < 144)
        return f(v * np.clip(1.05 - np.hypot(x, y) / 150, 0, 1))
    if back == 'lens':  # cut in rings, finer and finer, with a bead in the middle
        q = np.hypot(xx - 127.5, yy - 63.5)
        v = q < 9.5
        for a, b in ((13, 21.5), (24.5, 31.5), (34, 39.5), (41.5, 44), (46, 47.6)):
            v |= (q > a) & (q < b)
        v &= ~((q > 13) & (q < 39.5) &
               (np.abs((an2 := np.arctan2(yy - 63.5, xx - 127.5) * 4 / np.pi) - np.round(an2)) *
                q * np.pi / 4 < 1.1))
        v &= ~(np.hypot(xx - 124, yy - 60) < 2.6)
        return v[..., None] * np.array(INK[3 if th == 4 else 1], float)
    if back == 'dial':  # a sundial, leaning to be read: a round stone, its hours, and the fin
        X = xx - 127.5
        e = lambda a, b, y: np.hypot(X / a, (yy - y) / b)
        u, w = X / 74, (yy - 104) / 21
        q = np.hypot(u, w)
        h = np.arctan2(w, u) * 12 / np.pi
        v = (q < 1) & ~((q > .62) & (q < .92) &
                        (np.abs(h - np.round(h)) * q * np.pi / 12 * 74 < 2.6))
        s = (e(74, 21, 114) < 1) | (np.abs(X) < 74) & (yy > 104) & (yy < 114)
        v = v * .9 + (s & (q > 1.06)) * np.clip(.62 - X / 190, .2, 1)
        p = (np.abs(X) < 13 + np.clip(yy - 134, 0, 9) * 1.6) & (yy > 126) & (yy < 144) & (e(
            74, 21, 114) > 1.1)
        v = v + p * np.clip(.5 - X / 60, .15, 1)
        fin = (X > -46) & (X < 40) & (yy < 106) & (yy > 24 + (X + 46) * .95)
        rim = (X > -50) & (X < 46) & (yy < 109) & (yy > 18 + (X + 50) * .95)
        v = np.where(rim, 0, v)
        v = np.where(fin, 1, v)
        return (v * .98)[..., None] * np.array(INK[3], float)
    if back == 'face':
        v = xx < 0
        v[16:128, 48:208] = first.face()
        return v[..., None] * np.array(INK[1], float)
    if back == 'choir':  # the third is behind the bell: choir.asm shows it
        v = xx < 0
        v[96:144, 24:56] = singer(0)
        v[64:112, 200:232] = singer(1)
        v[16:72, 88:168] = tower()
        # a pillar under the second
        r = np.abs(xx - 215.5)
        v |= (yy >= 112) & (yy < 144) & ((r < 13) & (yy < 115) | (r < 9) & (yy > 117) &
                                         (r % 6 > 2) & (yy < 139) | (r < 13) & (yy > 140))
        return v[..., None] * np.array(INK[1], float)
    if back == 'coral':  # the night comes in by the hole over the tree: that is the way on
        l, r = xx - 153 + yy * .22, 199 - yy * .06 - xx
        v = np.clip(np.minimum(l, r) / 5, 0, 1) * np.clip(.62 - yy / 230, 0, 1)
        return v[..., None] * np.array(INK[1], float)
    if back in ONE: return img  # one shape, and the dark
    return img
