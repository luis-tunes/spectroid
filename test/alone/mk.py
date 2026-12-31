# Rooms for a test, in a line each: a floor, a ceiling, doors, and what is put in.
from world import W, H

def mk(theme, back, floor=18, left=None, right=None, top=None, bottom=None, ceil=2, put=()):
    """left/right: row where the opening's floor is; top/bottom: (x0,x1) holes."""
    g = [[' '] * W for _ in range(H)]
    for x in range(W):
        for y in range(ceil):
            g[y][x] = '#'
        for y in range(floor, H):
            g[y][x] = '#'
    for x, o in ((0, left), (1, left), (W - 2, right), (W - 1, right)):
        for y in range(H):
            g[y][x] = '#'
        if o is not None:
            for y in range(o - 5, o):
                g[y][x] = ' '
    if top:
        for y in range(ceil):
            for x in range(*top):
                g[y][x] = ' '
    if bottom:
        for y in range(H):
            for x in range(bottom[0] - 4, bottom[1] + 4):
                if floor <= y < 20: g[y][x] = ' '
            if y >= 20:
                for x in range(*bottom):
                    g[y][x] = ' '
    for x, y, s in put:
        for i, l in enumerate(s.split('|')):
            for j, c in enumerate(l):
                if c != '.': g[y + i][x + j] = ' ' if c == '_' else c
    return theme, back, [''.join(r) for r in g]

D = 'RR|RR|RR|RR|RR'
B = 'BB|BB|BB|BB|BB'
S = '####|####'
HOLE = '______|______|______|______'
P = 'pppppp|pppppp'
air = lambda h, w=6: '|'.join(['^' * w] * h)
