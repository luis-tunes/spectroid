# Plays the way out after Falena on the real tape: by a robot that knows the way, by one
# that stops to look, and by one that stands still. Then what may go wrong.
#   make flee            all at once
#   make flee A=film       flee.mp4, picture and sound
import sys
from journey import *

LAST = world.flight[1]
START = world.flight[0]
ROUTE = 'WWSS'

def begin(g=None):
    """In THE LENS, the moment she is gone."""
    if not g:
        g = Game(False)
        g.start()
    for n in ('lamp', 'house', 'hatch', 'crust', 'wick', 'falena'):
        m = sym['M_' + n.upper()]
        g.put('marks', g.b('marks', m >> 3) | 1 << (m & 7), m >> 3)
    g.put('powers', 4)
    g.visit(START, 200, FLOOR)
    w = Walker(g)
    w.god = False
    assert g.b('flee') == 1, 'it does not begin'
    return w

def var(g, n, i=0):
    return g.z.memory.banks[sym['B_EVENTS']][sym[n] - 0xC000 + i]

def said(g, row=22):
    """What is written in the middle of a row, read off the screen with the letters of the ROM."""
    out = ''
    for c in range(8, 24):
        p = [g.m[0x4000 + ((row & 24) << 8) + (y << 8) + ((row & 7) << 5) + c] for y in range(8)]
        out += next((chr(n) for n in range(32, 127)
                     if [v | v >> 1 for v in (g.m[0x3C00 + n * 8 + y] for y in range(8))] == p), '?')
    return out

def escape(w, pause=0):
    g = w.g
    for d in ROUTE:
        w.run(d, pause)
    return g.b('flee') == 128

def run(pause):
    w = begin()
    g = w.g
    step = w.f
    def look(*a):
        step(*a)
        if g.b('flee') == 1 and w.n % 7 == 0:
            r = g.b('where')
            assert said(g).startswith(('VESPER', 'RUN WEST') if r == START else 'RUN WEST'
                                      if r == 10 else 'RUN DOWN'), (r, said(g))
    w.f = look
    assert escape(w, pause), ('she does not get out', w.n, g.pos)
    w.f = step
    left = 12 - var(g, 'spent')
    n = w.n
    assert g.mark('fled') and g.b('where') == world.near[LAST][1] and g.b(
        'camp') == g.b('where') + 1
    word = lambda n: g.b(n) + 256 * g.b(n, 1)
    assert word('playing') == sym['T_WIND'], 'the music does not stop'
    while g.b('air'):
        w.f('')
        assert w.n < n + 200
    w.f('')
    assert g.b('flee') == 0, 'it goes on where she lands'
    g.visit(START, 200, FLOOR)
    w.f('')
    assert g.b('flee') == 0, 'it begins again'
    assert word('playing') != sym['T_WIND'], 'no music after it'
    return f'{"looking" if pause else "running"}: {n} frames, {left} lamps left, life {g.b("hp")} of 5, late {w.late}'

def still(_):
    """The lamps go short, short, long, a tune every four bars, and then the dark has her, and she may try again."""
    w = begin()
    g = w.g
    when = []
    tunes = []
    was = 0
    lines = []
    signs = {(16, c) for c in (5, 4, 3)}
    while g.b('flee') == 1:
        w.f('')
        g.put('hp', 5)  # the stones that look for her are for another test
        assert w.n < 1700
        if var(g, 'spent') != was:
            was += 1
            assert var(g, 'spent') == was
            when.append(w.n)
        p = g.b('playing') + 256 * g.b('playing', 1)
        if p not in tunes: tunes.append(p)
        l = said(g)
        if l not in lines: lines.append(l)
        assert {g.m[sym['ABASE'] + r * 32 + c] for r, c in signs} <= {0x46, 0x70}, 'no signs'
        assert sum(g.m[sym['ABASE'] + 4 + 2 * i] & 7 == 6 for i in range(12)) == 12 - was
    bars = [round((n - when[0]) / 96) + 1 for n in when]
    assert bars == [1, 2, 4, 5, 6, 8, 9, 10, 12, 13, 14, 16], bars
    assert tunes == [sym[f'T_ESCAPE{i}']
                     for i in (1, 2, 3, 4)] and g.b('over') == 2 and var(g, 'spent') == 12
    assert lines == ['VESPER COLLAPSES'] + [f'RUN WEST <<<  {n:02}' for n in range(29, -1, -1)], lines
    while g.b('over'):
        w.f('')
        if g.b('wait') > 10 and g.b('over'):
            assert said(g, 10).strip() == 'OUT OF TIME', said(g, 10)
            assert {g.m[0x5800 + i] for i in range(328, 344)} == {0x57}
    w.f('')
    assert g.b('where') == START and g.b('flee') == 1 and var(
        g, 'spent') == 0 and g.b('hp') == g.b('maxhp'), 'no second try'
    assert escape(w), 'the second try fails'
    return f'still: dark after {when[-1]} frames, then a second try'

def falls(_):
    """A stone hurts who is under it, is gone, and leaves the room as it was; the pause costs nothing."""
    w = begin()
    g = w.g
    g.visit(10, 226, FLOOR)
    w.f('')
    room = lambda: [
        bytes(g.m[sym[a] + i] for i in range(n))
        for a, n in (('BG', 5632), ('ABASE', 704), ('CELL', 704))
    ]
    old = room()
    assert g.b('hp') == 5
    n = 0
    while g.b('hp') == 5:
        g.put('hero', 212, 3)
        w.f('')
        n += 1
        assert n < 90, 'nothing falls'
    w.f('')
    now = room()
    diff = [[i for i, (a, b) in enumerate(zip(p, q)) if a != b] for p, q in zip(old, now)]
    assert not diff[2] and not diff[0], ('traces', diff)
    print('hurt after', n)
    b = var(g, 'spent')
    g.keys('E')
    g.to('map.draw')
    g.keys('')
    [g.to('map.draw') for _ in range(680)]  # not as a bar ends
    g.keys('P')
    g.to('main')
    g.keys('')
    w.f('')
    w.f('')
    assert var(g, 'spent') <= b + 1, 'the lamps go in the pause'
    return 'stones fall, hurt and leave no trace'

def goes(_):
    """Each room goes its own way: what is left of the colour of its rock, second by second."""
    out = []
    for r, x, y in ((11, 200, FLOOR), (10, 226, FLOOR), (9, 226, FLOOR), (12, 80, 4)):
        w = begin()
        g = w.g
        g.visit(r, x, y)
        ink = lambda: {
            i for i in range(64, 576)
            if g.m[sym['CELL'] + i] == 1 and g.m[sym['ABASE'] + i] != 0x41
        }
        all = ink()
        n = 0
        rows = []
        while len(ink()) > len(all) / 2:
            w.f('')
            n += 1
            assert n < 1200, (r, 'stays whole')
        gone = [i // 32 for i in all - ink()]
        rows = sum(gone) / len(gone) - sum(i // 32 for i in all) / len(all)
        out.append((r, n, round(rows, 1)))
    assert out[1][2] > 1 and out[3][2] < -1 and abs(out[0][2]) < 3, out
    return f'half of it is gone, room, frames, how far down: {out}'

def astray(_):
    """If she finds another way, the line says so and the time runs on."""
    w = begin()
    g = w.g
    g.visit(world.names.index('GREAT COG'), 60, 100)
    for _ in range(1700):
        w.f('')
        g.put('hp', 5)
        if g.b('flee') != 1: break
        assert said(g).startswith('TURN BACK'), said(g)
    assert g.b('over') == 2
    return 'astray: turn back'

def stays(_):
    """Who stays is looked for: a stone over her head, that breaks and leaves the room as it was."""
    out = []
    for r, x in ((11, 100), (10, 30), (12, 20)):
        w = begin()
        g = w.g
        g.visit(r, x, FLOOR)
        w.f('')
        room = lambda: [bytes(g.m[sym[a] + i] for i in range(n)) for a, n in (('BG', 5632), ('CELL', 704))]
        old = room()
        n = 0
        g.put('hp', 5)
        while g.b('hp') == 5:
            w.f('')
            n += 1
            assert n < 900, (r, 'nobody looks for her')
        for _ in range(200):
            g.put('hp', 5)
            w.f('')
        while any(var(g, 'stones', 8 * i) for i in range(4)):
            w.f('')
        assert r != 12 or room() == old, 'traces'  # elsewhere others fall too, and stay
        out.append(n)
    return f'found after {out} frames'

def ways(_):
    """However much has fallen there is a way on, from the way in and from wherever she may stand."""
    w = begin()
    g = w.g
    out = []
    seen = 0
    for r, (d, x, y) in zip((11, 10, 9, 12),
                            (('W', 200, FLOOR), ('W', 226, FLOOR), ('S', 226, FLOOR), ('S', 80, 4))):
        g.visit(r, x, y)
        p = Plan(g)
        col = lambda c, r: r * 32 + c
        for on, wait, cx, cy, wd in world.falls[r]:
            if on == 1: continue
            if on == world.ON:
                for c in range(cx, cx + wd):
                    p.c[col(c, cy)] = 0
        for on, wait, cx, cy, wd in world.falls[r]:
            if on in (1, world.ON): continue
            k = cy + 1
            while k < 22 and all(p.c[col(c, k)] in (0, 5, 6) for c in range(cx, cx + wd)):
                k += 1
            if k < 22 and p.c[col(cx, k)] != 2:
                assert k > cy + 1
                [p.c.__setitem__(col(c, k - 1), 1) for c in range(cx, cx + wd)]
        for sx in range(20, 232, 8):
            for ry in range(6, 18):
                Y = (ry + 1) * 8 - TALL
                if any(p.hard(a, b) for a in (sx + 8, sx + 15)
                       for b in range(Y, Y + TALL, 4)) or not p.floor(sx, Y + TALL, 0, Y) or p.hard(
                           sx + 8, Y + TALL - 1):
                    continue
                seen += 1
                if p.find((sx, Y << 8, 0, 0, Y, 0, 0, 0, 0), WAY[d], 60000) is None:
                    out.append((world.names[r], sx, Y))
    return f'ways on: all but {out}' if out else f'a way on from {seen} places'

def great(_):
    """The great lamp says short, short, long when she comes back, and is out for good. Who leaves before sees it again."""
    w = begin()
    g = w.g
    m = sym['M_FLED']
    g.put('flee', 0)
    g.put('marks',
          g.b('marks', m >> 3) | 1 << (m & 7), m >> 3)
    cell = 8 * 32 + 10
    ink = lambda: (g.m[sym['ABASE'] + cell], g.m[0x5800 + cell])
    see = lambda: g.visit(world.great, 150, FLOOR)
    see()
    [w.f('') for _ in range(130)]
    assert g.b('flee') == 2 and not g.mark('dim')
    g.visit(3, 100, 100)
    w.f('')
    assert g.b('flee') == 0, 'it follows her'
    see()
    lit = []
    while g.b('flee'):
        w.f('')
        a, b = ink()
        assert b in (a, 5)
        lit.append(a == 0x46)
        assert len(lit) < 400
    s = [len(k) for k in ''.join('X' if l else ' ' for l in lit).split()]
    assert len(s) == 4 and s[1] == s[2] and s[3] >= 3 * s[1] and not lit[-1] and g.mark(
        'dim'), s
    see()
    w.f('')
    assert g.b('flee') == 0 and ink()[0] == 1, 'it burns again'
    return f'the great lamp: lit {s} frames, then out for good; late {w.late}'

def one(a):
    return a[0](a[1])

if __name__ == '__main__':
    if 'film' in sys.argv:
        import film
        Game()
        w = begin()
        g = w.g
        g.p = film.Rec(g.z)
        g.z.set_tracer(g.p)
        g.p.on = True
        escape(w, 4)
        [w.f('') for _ in range(260)]
        film.write(g.p, 'flee.mp4')
        sys.exit()
    from multiprocessing import Pool
    Game()
    with Pool(4) as p:
        for l in p.imap(one,
                        ((run, 0), (run, 10), (still, 0), (falls, 0), (great, 0), (ways, 0),
                         (goes, 0), (stays, 0), (astray, 0))):
            print(l, flush=True)
