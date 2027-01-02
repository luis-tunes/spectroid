# Measures how the hero moves, on the real tape, and holds it to numbers.
import random, world
from journey import *

def alone(g):
    for o in ('foe0', 'foe1', 'foe2', 'foe3', 'orb0', 'orb1', 'orb2'):
        g.put(o, 0)
    g.put('lair', 0)

def place(w, x, y):
    g = w.g
    alone(g)
    g.put('hero', 0, 8)
    g.put('hero', 0, 9)
    for n in ('pace', 'part', 'want', 'edge', 'squat', 'stun', 'air', 'safe', 'dash', 'cool'):
        g.put(n, 0)
    g.put('hero', x, 3)
    g.put('hero', 0, 4)
    g.put('hero', y, 5)
    w.f('')
    assert g.b('air') == 0, (x, y)

def meter(w):
    """Flat ground: start, stop, turn, jump."""
    g = w.g
    X = lambda: g.b('hero', 3)
    Y = lambda: g.b('hero', 5)
    r = {}
    place(w, 40, FLOOR)
    w.f('P')
    r['first step'] = X() - 40
    n = 1
    while s8(g.b('pace')) < FAST:
        w.f('P')
        n += 1
    r['frames to full speed'] = n
    for _ in range(8):
        w.f('P')
    x = X()
    [w.f('') for _ in range(12)]
    r['pixels to stop'] = X() - x
    for _ in range(8):
        w.f('P')
    x = X()
    w.f('O')
    r['turn'] = X() - x
    for _ in range(6):
        w.f('O')
    x = X()
    w.f('OP')
    r['last key wins'] = X() - x
    cell = sym['CELL']
    old = [g.m[cell + i] for i in range(704)]
    for i in range(18 * 32):
        g.m[cell + i] = 0
    for name, hold in (('tap', 2), ('held', 60)):
        place(w, 60, FLOOR)
        y = []
        while not y or g.b('air'):
            w.f('PQ' if len(y) < hold else 'P')
            y.append(Y())
        r[name] = (FLOOR - min(y), len(y), X() - 60)
    for i, v in enumerate(old):
        g.m[cell + i] = v
    return r

def windows(w):
    """Frames before landing and after an edge when a jump still counts."""
    g = w.g
    early = late = 0
    place(w, 40, FLOOR)
    n = 0
    w.f('Q')
    while g.b('air'):
        w.f('Q')
        n += 1
    for k in range(1, 12):
        place(w, 40, FLOOR)
        w.f('Q')
        for i in range(n + 2):
            w.f('Q' if i < n - k - 1 or i >= n - k else '')
        early += g.b('air')
    for k in range(1, 12):
        place(w, 178, 112 - TALL)  # the ledge in the first room
        while not g.b('air'):
            w.f('P')
        for _ in range(k - 1):
            w.f('P')
        w.f('PQ')
        late += s16(g.b('hero', 8) + 256 * g.b('hero', 9)) < 0
    return early, late

def wings(w):
    """Just above the ground a jump waits for it, and the wings are kept."""
    g = w.g
    g.put('powers', 1)
    for hold, want in ((3, 1), (30, 2)):
        place(w, 40, FLOOR)
        [w.f('Q') for _ in range(25)]
        while g.b('hero', 5) < FLOOR - hold or s16(g.b('hero', 8) + 256 * g.b('hero', 9)) < 0:
            w.f('')
        while g.b('air') == 1 and s16(g.b('hero', 8) + 256 * g.b('hero', 9)) > 0:
            w.f('Q')
        w.f('Q')
        assert g.b('air') == want, (hold, g.b('air'))
    g.put('powers', 0)

def sail(w):
    """Held in the air, the jump glides, and climbs in hot air; let go, she falls. The plan agrees."""
    g = w.g
    X = lambda: g.b('hero', 3)
    Y = lambda: g.b('hero', 5)
    g.put('powers', 16)
    r = {}
    place(w, 40, FLOOR)
    [w.f('PQ') for _ in range(19)]
    y = Y()
    while g.b('air'):
        w.f('PQ')
    r['glide'] = X() - 40
    assert r['glide'] > 110, r
    for k in range(1, 6):  # a jump asked k frames before the ground opens no sail
        place(w, 40, FLOOR)
        [w.f('Q') for _ in range(20)]
        n = 0
        while g.b('air'):
            w.f('')
            n += 1
        place(w, 40, FLOOR)
        [w.f('Q') for _ in range(20)]
        [w.f('') for _ in range(n - k)]
        [w.f('Q') for _ in range(k + 1)]
        assert g.b('air') == 1 and s16(g.b('hero', 8) + 256 * g.b('hero', 9)) < -0x400, (
            'the sail eats the jump', k)
    for row in range(8, 18):
        for c in range(9, 15):
            g.m[sym['CELL'] + row * 32 + c] = 5
    place(w, 88, FLOOR)
    [w.f('Q') for _ in range(90)]
    y = set()
    for _ in range(60):
        w.f('Q')
        y.add(Y())
    assert max(y) - min(y) <= 2, ('trembles over the hot air', y)
    for row in range(2, 18):
        for c in range(9, 15):
            g.m[sym['CELL'] + row * 32 + c] = 5
    place(w, 88, FLOOR)
    n = 0
    while Y() > 16:
        w.f('Q')
        n += 1
        assert n < 120, ('does not climb', Y())
    r['frames to climb'] = n
    w.f('Q')
    w.f('Q')
    [w.f('') for _ in range(20)]
    assert Y() > 40, 'does not fall'
    q = random.Random(5)
    p = Plan(g)
    old = 0
    for i in range(900):
        if i % 90 == 0:
            place(w, q.choice((40, 88, 130)), FLOOR)
            st = w.state()
            old = 0
        if i % 9 == 0:
            d = q.choice((-1, 0, 0, 1))
            j = q.random() < .75
        if X() + d * 8 not in range(12, 220): d = -d
        alone(g)
        st = p.tick(st, d, j, j and not old)
        old = j
        w.f({1: 'P', -1: 'O', 0: ''}[d] + 'Q' * j)
        assert st == w.state(), (i, st, w.state())
    g.put('powers', 0)
    return r

def thrown(w):
    """A foe throws the hero away from it, and only so far."""
    g = w.g
    for side, way in ((-8, 1), (8, -1)):
        for _ in range(60):
            w.f('')
        place(w, 60, FLOOR)
        g.put('hp', 5)
        g.put('foe0', 20)
        g.put('foe0', 60 + side, 3)
        g.put('foe0', 128, 5)
        g.put('foe0', 3, 28)
        for _ in range(3):
            w.f('')
        assert g.b('hp') == 4 and g.b('stun'), 'not hurt'
        g.put('foe0', 0)
        for _ in range(40):
            w.f('')
        d = (g.b('hero', 3) - 60) * way
        assert 12 <= d <= 40 and g.b('air') == 0, (side, d)

def visit(w, n):
    """Into room n from next door, on some ground."""
    g = w.g
    [g.put(v, 0) for v in ('pace', 'part', 'freeze')]
    north, south, west, east = world.near[n]
    if west is not None:
        g.put('where', west)
        g.put('hero', 230, 3)
    elif east is not None:
        g.put('where', east)
        g.put('hero', 0, 3)
    elif north is not None:
        g.put('where', north)
        g.put('hero', 176 - TALL, 5)
        g.put('hero', 1, 9)
    else:
        g.visit(south, 60, 60)
        g.put('hero',
              min(world.rooms[south][2][0].find(c) % 99 for c in ' ^') * 8 + 8, 3)
        g.put('hero', 0, 5)
        g.put('hero', 252, 9)
    w.f('')
    assert g.b('where') == n, (n, g.pos, w.state(), g.b('freeze'), g.b('stun'))
    p = Plan(g)
    place(
        w,
        *next((x, y) for x in range(60, 200, 8) for y in range(4, 174 - TALL)
              if p.floor(x, y + TALL, 0, 0) and not any(
                  p.hard(x + i, y + k) for i in (7, 16) for k in (3, TALL // 2 + 1, TALL - 1))))

def same(w, n, frames=500):
    """Any keys at all, in room n: the plan's physics and the machine's never part."""
    g = w.g
    r = random.Random(n)
    g.put('powers', 1)
    visit(w, n)
    new = True
    for i in range(frames):
        # what is found or lit would change the plan
        alone(g)
        g.put('item', 0)
        for v in range(3):
            g.put('places', 0, 4 * v)
        if g.b('where') != n:
            visit(w, n)
            new = True
        if new:
            w.f('')
            for v in ('item', 'fest', 'mend'):
                g.put(v, 0)
            for v in range(3):
                g.put('places', 0, 4 * v)
            p = Plan(g)
            st = w.state()
            new = False
            old = 0
            d = j = 0
            left = 0
        if left == 0:
            left = r.choice((1, 3, 7, 12, 30))
            d = r.choice((-1, 1, 1, -1, 0))
            j = r.random() < .6
        left -= 1
        k = (d, j, j and not old)
        was = st
        st = p.tick(st, *k)
        old = j
        w.f({1: 'P', -1: 'O', 0: ''}[d] + 'Q' * j)
        assert g.b('where') != n or st == w.state(), (n, i, k, was, st, w.state())

def feel(w):
    w.god = False
    r = meter(w)
    e = windows(w)
    print('feel', r, 'jump early, late', e)
    assert r['first step'] == 2 and r['frames to full speed'] <= 6 and r[
        'pixels to stop'] <= 4 and r['turn'] == -2 and r['last key wins'] == 2
    assert 14 <= r['tap'][0] <= 22 and 46 <= r['held'][0] <= 50 and r['held'][1] <= 40
    assert e == (5, 5)
    wings(w)
    print('sail', sail(w))
    w.side('E', 'out of the hot air')
    w.side('W', 'back')
    yard(w)
    thrown(w)
    w.god = True
    for n in range(len(world.rooms)):
        same(w, n)
    print('thrown fairly; model and machine agree')

if __name__ == '__main__':
    Game()
    feel(new())
