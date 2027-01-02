# The First: the oldest light, small, in the black of NADIR. A mask of stone that looks, a crown of
# rays round it, two long arms, and a gown that is all smoke: it has no feet. Drawn to the right.
import numpy as np
from clay import Clay

TALL = 28

def mask(c, x, y, look=0, eye=1, mouth=0):
    """Long and pointed, two slits that slant; look is how far it turns, eye how wide they are."""
    k = look * .9
    c.poly([(x - 4.9, y - 4), (x - 2.6, y - 6.4), (x + 2.6, y - 6.4), (x + 4.9, y - 4), (x + 4.4 + k * .3, y + 1),
            (x + k + .7, y + 7), (x + k - .7, y + 7), (x - 4.4 + k * .3, y + 1)], line=1)
    for s in (-1, 1):
        a = x + k + s * 2.6
        n = 1.5 - .5 * (s * look < 0)
        c.poly([(a - n, y - 1 - s * .8 - eye), (a + n, y - 1 + s * -.8 * -1 - eye), (a + n * .8, y + .5 + s * .5), (a - n * .8, y + .5 - s * .5)][::1], 0, 0)
    if mouth: c.ell(x + k, y + 3.8, .9, mouth, 0, 0)

def body(head=(12, 7), look=0, hem=None, waist=(12, 18), near=None, far=None, eye=1, mouth=0, wide=4.6, still=0):
    """hem: the ends of the smoke, left to right, with the bays between; near, far: the arms."""
    c = Clay(TALL)
    hx, hy = head
    wx, wy = waist
    if far: c.limb(far, 1.2, .6)
    c.torn([(hx - 2, hy + 3), (hx + 2, hy + 3), (hx + wide, hy + 7), (wx + 3, wy)] + list(hem[::-1]) + [(wx - 3, wy), (hx - wide, hy + 7)])
    for a, b in hem[1::2]:
        c.line(0, [(a, b - 1), ((a + wx) / 2, (b + wy) / 2), ((wx + a) / 2, wy - 2)])
    if near: c.limb(near, 1.3, .7)
    mask(c, hx, hy, look, eye, mouth)
    c.wide = still
    return c.out()

def kneel():
    """Stone: bowed, on the floor, the arms about the knees. As it was found, and as it is left."""
    c = Clay(TALL)
    c.torn([(4.5, 28), (6, 20), (8, 16), (16, 16), (18, 20), (19.5, 28)])
    for x in (8, 12, 16): c.line(0, [(x, 27), (12 + (x - 12) * .7, 23)])
    c.limb([(7, 17), (5.8, 22), (12, 22.4)], 1.2)
    c.limb([(17, 17), (18.2, 22), (12, 22.4)], 1.2)
    mask(c, 12, 14.6, 0, .2)
    v, m = c.out()
    return v[7:], m[7:]  # low, or it would colour the ledges over it

A = ((7.4, 26), (9, 23.6), (11, 27.6), (13.4, 23), (16.6, 26.4))
B = ((5.4, 24.4), (8.6, 23), (9.6, 27.6), (12.6, 23), (14.4, 26.4))
FIRST = {
    'lord0': body(look=1, hem=A, near=[(16, 14), (18.4, 18), (17.4, 22.4)], far=[(8, 14), (5.8, 18), (6.4, 21.6)]),
    'lord1': body(look=1, head=(12, 7.6), hem=B, waist=(11.4, 18.4), near=[(16, 14.6), (19.4, 17.6), (19.6, 21.6)], far=[(8, 14.6), (5.2, 17), (4.9, 20.6)]),
    # a hand goes up to the crown
    'anc0': body(look=1, head=(13.2, 8.4), hem=B, waist=(11, 18.4), near=[(17, 15.4), (20, 17.4), (18, 20.6)], far=[(9, 15), (5.4, 11), (6.6, 2.6)]),
    # and throws
    'anc1': body(look=1, head=(14.4, 8.4), hem=((4.6, 21), (7.6, 21.4), (6, 26), (10, 22.6), (10.6, 27)), waist=(10.8, 17), near=[(17, 14.6), (19.4, 17), (20.8, 22.4)], far=[(10, 15), (6.4, 15.4), (4.8, 11.6)], mouth=1),
    # its arms hang, and it looks down
    'anc2': body(look=.6, head=(12.8, 11.6), eye=.1, wide=3.8, hem=((7, 27.6), (9.6, 25), (11.4, 27.8), (13.6, 25), (16.4, 27.6)), waist=(12, 21), near=[(16, 19), (17.6, 22), (17, 27)], far=[(8.4, 19), (6.6, 22), (7, 27)]),
    # away from what struck it
    'anc3': body(look=-.8, head=(10.4, 7.4), eye=1.4, mouth=1.5, hem=((10, 27), (12.6, 23.6), (15.4, 27), (16.4, 22), (20, 24)), waist=(13, 18), near=[(13.4, 14), (17.6, 12), (20, 6)], far=[(6.6, 14), (5.2, 18), (8, 21)]),
    # the last ray before it like a lance
    'lord2': body(look=1, head=(15.4, 9.4), hem=((4.6, 20), (7.6, 21), (4.6, 24.6), (8.6, 23.6), (7.4, 27.6)), waist=(10.6, 18), near=[(16.4, 16), (18.6, 20), (20.8, 19.4)], far=[(11, 16), (12.4, 20.6), (17, 20.4)], eye=1.4),
    # all of it, to her
    'anc6': body(eye=1.5, mouth=1.5, hem=((6.4, 25), (9, 23.4), (12, 27.8), (15, 23.4), (17.6, 25)), near=[(16, 14), (19, 12), (20.3, 4)], far=[(8, 14), (5, 12), (4.8, 4)]),
    'anc5': kneel(),
}

def crown(n):
    """n rays about a mask at 12, 11. The first to go are at the sides."""
    c = Clay(12)
    for i in range(7):
        k = (3, 4, 2, 5, 1, 6, 0).index(i)
        if k >= n: continue
        a = np.radians((i - 3) * 29)
        s, o = np.sin(a), -np.cos(a)
        r = 11 if i == 3 else 10.2 if i in (2, 4) else 9.6
        u = np.hypot(s, o * 1)
        x = np.clip(12 + s * r, 4.5, 19.5)
        c.limb([(12 + s * 6.4, 11.4 + o * 6.4), (x, 11.4 + o * r)], 1, .5)
    return c.out(.42)

CROWN = {f'ray{i}': crown(n) for i, n in enumerate((1, 3, 5, 7))}

# a ray that flies: along, down, and aslant
def ray(*q):
    c = Clay(8)
    c.wide = True
    c.limb(q, .55, .95)
    return c.out(.4)

SPEAR = {'rayh': ray((8.5, 4), (15.5, 4)), 'rayv': ray((12, .5), (12, 7.5)), 'rayd': ray((9, 1), (15, 7)), 'rayd_l': ray((15, 1), (9, 7))}
# where the crown goes on each picture, and on its mirror
HEADS = dict(anc0=(1, -4), anc1=(2, -4), anc2=(1, 0), anc3=(-2, -5), anc5=(0, -4), anc6=(0, -5), lord0=(0, -5), lord1=(0, -4), lord2=(3, -3))
NARROW = ('anc5', 'anc6')  # seen from before: no mirror
FIRST = {k: FIRST[k] for k in HEADS}

def heads():
    return ''.join(f' db {x},{y}\n' + f' db {-x},{y}\n' * (k not in NARROW) for k, (x, y) in HEADS.items())

if __name__ == '__main__':
    from PIL import Image
    im = np.zeros((42, 9 * 28, 3), 'u1') + 30
    R = crown(7)[0]
    for i, (k, (v, m)) in enumerate(FIRST.items()):
        t = np.zeros((40, 24, 3), 'u1')
        t[40 - len(v):][v] = 0, 255, 255
        dx, dy = HEADS[k]
        dy += 12
        for y, x in zip(*np.nonzero(R)):
            if 0 <= x + dx < 24: t[y + dy + TALL - len(FIRST[k][0]), x + dx] = 255, 255, 0
        im[1:41, i * 28 + 2:i * 28 + 26] = t
    Image.fromarray(im).resize((9 * 28 * 7, 42 * 7), 0).save('/tmp/first.png')
