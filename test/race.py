# What the hidden ways save: the same walk on the real tape by a robot that knows the way,
# with and without them.   make race
from multiprocessing import Pool
from journey import *

HAS = 'lamp house crust wick falena fled hatch salt choir furnace'.split()
LEGS = {
    'from the gleam to the snuff': (('GLASSWORKS', 150, FLOOR),
                                    dict(open='glassW N N N E E glassE S S E SNUFF',
                                         hidden='E N glassE E SNUFF')),
    'from the sail to the rope': (('TWO HANDS', 150, 100), dict(open='S E E N N',
                                                                hidden='E E N'))
}

def walk(leg, kind):
    (n, x, y), ways = LEGS[leg]
    w = new()
    g = w.g
    for m in HAS:
        v = sym['M_' + m.upper()]
        g.put('marks', g.b('marks', v >> 3) | 1 << (v & 7), v >> 3)
    g.put('powers', 4 | 2 | 16)
    g.visit(room(n), x, y)
    m = w.n
    for s in ways[kind].split():
        if s[:5] == 'glass':
            r = g.b('where')
            if r == room('GLASSWORKS') and s[5] == 'W':  # two walls of it
                w.near(112, 'the first glass')
                dash(w, 'O')
                w.near(8, 'the second')
            w.go(
                lambda t: t[3] == 0 and (abs(t[0] - (26 if s[5] == 'W' else 206
                                                     if r != room('HOURGLASS') else 190)) < 13
                                         if r != room('THE RIBS') else t[0] >= 214),
                'the glass')
            dash(w, 'O' if s[5] == 'W' else 'P')
            assert g.b('where') != r, ('the glass holds', g.pos)
        elif s == 'SNUFF':
            w.item('SNUFF')
        else:
            w.side(s, s)
    return leg, kind, w.n - m, g.pos[0]

if __name__ == '__main__':
    Game()
    with Pool(4) as p:
        out = p.starmap(walk, [(l, k) for l in LEGS for k in ('open', 'hidden')])
    for l in LEGS:
        a, b = [o for o in out if o[0] == l]
        assert a[3] == b[3], (a, b)
        print(f'{l}: {a[2]/50:.0f} s, by the hidden way {b[2]/50:.0f} s')
