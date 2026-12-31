# Plans each leg of the journey with a copy of the physics, then plays it on the real tape.
import sys
from collections import deque
from game import *
import world

GRAV, FALL, LEAP = 0x40, 0x60, -0x500
KICK, FAST, RUN, STEER, STOP, DRIFT = 32, 64, 8, 12, 16, 8
HOVER = 0x40

def s8(v):
    return v - 256 if v & 0x80 else v

def s16(v):
    return v - 65536 if v & 0x8000 else v

class Plan:
    def __init__(s, g):
        s.c = [g.m[sym['CELL'] + i] for i in range(704)]
        s.c = [0 if c == 5 and g.b('cold') else c for c in s.c]
        d = g.b('dark')
        s.c = [(0 if d else 1) if c == 12 else (2 if d else 0) if c == 7 else c for c in s.c]
        p = g.b('powers')
        s.wings = p & 1
        s.sail = p & 16

    def at(s, x, y):
        return s.c[(y >> 3) * 32 + ((x & 255) >> 3)] if 0 <= y < 176 else 0

    def hard(s, x, y):
        c = s.at(x, y)
        return c in (1, 3, 4) or c > 7

    def floor(s, x, fy, air, was):
        for bx in (x + 8, x + 15):
            if s.hard(bx, fy): return True
            if s.at(bx, fy) == 2 and (not air or ((was + 27) ^ fy) & 0xF8): return True
        return False

    def step(s, x, y, d):
        if any(s.hard(x + 2 * d + (16 if d > 0 else 7), y + k) for k in range(3, 28, 6)):
            return None
        n = x + 2 * d
        return n if 0 <= n < 231 else x

    def tick(s, st, d, hold, press):
        x, yy, vy, air, was, pace, part, want, edge = st
        want = 6 if press else max(want - 1, 0)
        edge = max(edge - 1, 0)
        if d:
            if pace == 0 or not air and pace * d < 0: pace = part = KICK * d
            else: pace = max(-FAST, min(FAST, pace + (STEER if air else RUN) * d))
        else:
            k = DRIFT if air else STOP
            pace = max(pace - k, 0) if pace > 0 else min(pace + k, 0)
            if pace == 0: part = 0
        part += pace
        k = (part >= 64) - (part <= -64)
        if k:
            part -= 64 * k
            y = yy >> 8
            n = s.step(x, y, k)
            t = ((y + 27) & 0xF8) - 28
            if n is None and air and vy >= 0 and 0 <= y - t < 4:  # climb
                n = s.step(x, t, k)
                if n is not None:
                    m = s.step(n, t, k)
                    n = n if m is None else m
                    yy = t << 8
            if n is None: pace = part = 0
            else: x = n
        y = yy >> 8
        if want:
            if air == 0 or air == 1 and edge:
                air = 1
                vy = LEAP
                want = edge = 0
            elif air == 1 and s.wings and (want == 1 or vy < 0
                                           or not s.floor(x, y + 28 + (vy >> 8) * 3, air, was)):
                air = 2
                vy = LEAP
                want = edge = 0
        if air == 0 and not s.floor(x, y + 28, air, was):
            air = 1
            vy = 0
            edge = 6
        if air:
            vy += FALL if vy >= 0 else GRAV * 3 if not hold else GRAV // 2 if vy >= -128 else GRAV
            if vy >= 0x600: vy = 0x5FF
            if s.sail and hold:
                y = yy >> 8
                # she wants the ground
                if want and vy >= 0 and any(
                        s.floor(x, y + 28 + d, air, was)
                        for d in range(8,
                                       max((vy >> 8) * want, 1) + 8, 8)):
                    pass
                elif s.at(x + 12, y + 27) == 5:
                    vy = max(vy - 0xC0, -0x200)
                    if -0x100 <= vy < -HOVER and s.at(x + 12, y + 19) != 5: vy = -HOVER
                elif vy >= 0x100: vy = max(vy - 0xE0, 0x100)
            was = yy >> 8
            n = yy + vy
            if vy < 0:
                n = max(n, 0)
                c = (n >> 8) + 2
                l, r = s.hard(x + 8, c), s.hard(x + 15, c)
                if l or r:
                    yy = was << 8
                    n = None if l and r or s.hard(x + (12 if l else 11), c) else s.step(
                        x, was, 1 if l else -1)
                    if n is None: vy = 0
                    else: x = n
                else: yy = n
            else:
                yy = n
                if s.floor(x, (yy >> 8) + 28, air, was):
                    yy = ((((yy >> 8) + 28) & 0xF8) - 28) << 8
                    vy = 0
                    air = 0
        return x, yy, vy, air, was, pace, part, want, edge

    def find(s, st, goal, limit=400000):
        q = deque([(st, False)])
        par = {(st, False): None}
        seen = {}
        M = 4
        while q and len(par) < limit:
            cur = q.popleft()
            st0, held = cur
            for d in (1, -1, 0):
                for j in (0, 1):
                    st = st0
                    done = False
                    n = 0
                    for f in range(M):
                        st = s.tick(st, d, j, j and not held and f == 0)
                        n += 1
                        if goal(st):
                            done = True
                            break
                        if st[1] >> 8 >= 148 or st[0] == 0 or st[0] >= 230 or (st[1] >> 8 < 2
                                                                               and st[2] < 0):
                            break
                    out = st[1] >> 8 >= 148 or st[0] == 0 or st[0] >= 230 or (st[1] >> 8 < 2
                                                                              and st[2] < 0)
                    k = (st[0] >> 2, st[1] >> 10, st[2] >> 8, st[3], j)
                    if done or not out and k not in seen:
                        seen[k] = 1
                        nx = (st, bool(j))
                        if nx in par and not done: continue
                        if done:
                            path = [(d, j, n)]
                            c = cur
                            while par[c]:
                                path.append(par[c][1])
                                c = par[c][0]
                            return path[::-1]
                        par[nx] = (cur, (d, j, n))
                        q.append(nx)
        return None

WAY = dict(W=lambda t: t[0] == 0,
           E=lambda t: t[0] >= 230,
           S=lambda t: t[1] >> 8 >= 148,
           N=lambda t: t[1] >> 8 < 2 and t[2] < 0)

class Walker:
    def __init__(s, g, rec=None):
        s.g = g
        s.rec = rec
        s.n = 0
        s.late = 0
        s.god = True

    def f(s, k=''):
        if s.god: s.g.put('hp', max(s.g.b('hp'), 3))
        t = s.g.frame(k)
        s.n += 1
        s.late += t > 70908 and t < 200000
        if s.rec: s.rec(s.g)

    def state(s):
        g = s.g
        w = lambda a: g.m[a] + 256 * g.m[a + 1]
        h = sym['hero']
        return g.m[h + 3], w(h + 4), s16(w(h + 8)), g.b('air'), g.b('wasy'), s8(
            g.b('pace')), s8(g.b('part')), g.b('want'), g.b('edge')

    def go(s, goal, name):
        """Follow a plan; make another if a foe throws us off it."""
        g = s.g
        room = g.b('where')
        s.f('')
        for _ in range(20):
            while g.b('stun') or g.b('freeze'):
                s.f('')
            if g.b('where') != room: break  # a blow took her there
            p = Plan(g)
            st = s.state()
            path = p.find(st, goal)
            if path is None:
                shot(g.scr(), 'stuck.png')
                raise RuntimeError(f'no way: {name} from {g.pos}')
            old = 0
            for k, (d, j, n) in enumerate((d, j, i) for d, j, n in path for i in range(n)):
                s.f({1: 'P', -1: 'O', 0: ''}[d] + ('Q' if j else ''))
                st = p.tick(st, d, j, j and not old)
                old = j
                if g.b('where') != room: break
                if g.b('stun') or g.b('freeze'): break
                assert st == s.state(), ('plan and game differ', name, g.pos, st, s.state())
            else:
                break
            if g.b('where') != room: break
        else: raise RuntimeError('thrown off too often: ' + name)
        s.f('')
        print(f'{name:28} {s.n:6} frames  at {s.g.pos} hp {s.g.b("hp")} late {s.late}')

    def run(s, way, pause=0):
        """Out by one side while things fall: plans again whenever the room has changed. pause: frames it stops to look, every so often."""
        goal = WAY[way]
        g = s.g
        r = g.b('where')
        n = 0
        while g.b('where') == r and g.b('flee') == 1:
            if g.b('stun') or g.b('freeze'):
                s.f('')
                continue
            path = Plan(g).find(s.state(), goal, 40000)
            if path is None:
                s.f('')
                n += 1
                assert n < 200, ('no way', g.pos)
                continue
            k = 0
            for d, j, c in path:
                for i in range(c):
                    s.f({1: 'P', -1: 'O', 0: ''}[d] + ('Q' if j else ''))
                    k += 1
                    if g.b('where') != r or g.b('flee') != 1 or g.b('stun'): break
                else:
                    if k >= 10 and not j and not g.b('air'): break
                    continue
                break
            for _ in range(pause):
                if g.b('where') == r and g.b('flee') == 1: s.f('')

    def side(s, w, name):
        r = s.g.b('where')
        s.go(WAY[w], name)
        assert s.g.b('where') != r, ('did not leave', s.g.pos)

    def item(s, name):
        i = sym['item']
        ix, iy = s.g.m[i + 3] + 12, s.g.m[i + 5] + 8
        assert s.g.m[i], 'no item'
        s.go(
            lambda t: abs(t[0] + 12 - ix) < 12 and abs(
                (t[1] >> 8) + 15 - iy) < 18 and t[3] == 0, name)
        for _ in range(3):
            s.f('')
        assert s.g.m[i] == 0, ('not taken', s.g.pos)

    def near(s, x, name):
        s.go(lambda t: t[3] == 0 and abs(t[0] - x) < 3 and t[1] >> 8 == 116, name)

def room(name):
    return world.names.index(name)

def gifts(w):
    """The sail and the snuff are there to take."""
    g = w.g
    for k, bit in ((61, 16), (59, 8)):
        w.f('')
        g.put('named', 0)
        for i, v in enumerate((k, g.b('hero', 3), g.b('hero', 5) + 8, 255)):
            g.m[sym['THINGS'] + i] = v
        g.call('things')
        assert g.b('item') == k
        [w.f('') for _ in range(3)]
        assert g.b('powers') & bit and not g.b('item'), ('not given', k)
    print('sail and snuff are there to take')

def heart(w):
    """Where hers is the last light she puts it out, the room goes dark, and the game is over."""
    g = w.g
    g.put('powers', 8)
    w.f('')
    g.put('named', 0)
    for i, v in enumerate((255, )):
        g.m[sym['THINGS'] + i] = v
    g.call('things')
    w.f('F')
    w.f('')
    assert g.b('dark') and not g.b('over'), 'it ends anywhere'
    [w.f('') for _ in range(30)]
    w.f('F')
    w.f('')
    assert not g.b('dark')
    for i, v in enumerate((58, 0, 0, 255)):
        g.m[sym['THINGS'] + i] = v
    g.call('things')
    w.f('F')
    w.f('')
    assert g.b('over') == 3, 'it still burns'
    for _ in range(100):
        w.f('P')
    assert all(g.m[sym['ABASE'] + i] == 1 for i in range(704)), 'some light is left'
    n = 100
    while g.b('over') == 3:
        w.f('')
        n += 1
        assert n < 260
    w.f('')
    assert g.b('over') == 1 and g.b('wait') == 0, (g.b('over'), g.b('wait'))
    print('the last light goes out, and it is over')

def shade(w):
    """Shade is rock and dusk is nothing while the lamp burns; put out, they change places. No lamp is lit inside shade."""
    g = w.g
    g.put('powers', 31)
    w.f('')
    x, y = g.b('hero', 3) // 8, (g.b('hero', 5) + 28) // 8
    g.put('named', 0)
    C, A = sym['CELL'], sym['ABASE']
    for r in range(4):
        g.m[C + (y - 4 + r) * 32 + x + 4] = 12  # a wall of it, and a ledge
    for i in range(3):
        g.m[C + (y - 3) * 32 + x - 4 + i] = 7
    for i, v in enumerate((60, 0, 0, 255)):
        g.m[sym['THINGS'] + i] = v
    g.call('things')
    W, D = (y - 3) * 32 + x + 4, (y - 3) * 32 + x - 4
    ink = lambda: (g.m[A + W], g.m[A + D], g.m[0x5800 + W], g.m[0x5800 + D])
    assert ink()[:2] == (0x46, 1), ink()
    for _ in range(40):
        w.f('P')
    assert g.b('hero', 3) + 18 < (x + 4) * 8 + 1, ('through the lit shade', g.pos)
    w.f('F')
    w.f('')
    assert g.b('dark') and (*ink()[:2], ink()[3]) == (1, 0x46, 0x46), ink()
    for _ in range(20):
        if g.b('hero', 3) + 12 < (x + 4) * 8: w.f('P')
    assert g.b('hero', 3) + 12 >= (x + 4) * 8, ('the shade is shut', g.pos)
    [w.f('') for _ in range(4)]
    for k in 'F ':
        w.f(k)
        w.f('')
        assert g.b('dark'), 'a lamp lit inside the shade'
    for _ in range(12):
        w.f('P')
    for _ in range(12):
        w.f('P')
    w.f('')
    w.f('F')
    w.f('')
    assert not g.b('dark') and ink() == (0x46, 1, 0x46, 1), ink()
    print('the shade opens in the dark, and the dusk holds')

def walls(w):
    """What is drawn on the walls is seen while the lamp is out, and only then. The two places fill by their marks."""
    import numpy as np
    g = w.g
    z = np.load('rooms.npz')
    g.put('powers', 31)
    A, S = sym['ABASE'], 0x5800
    seen = 0
    n40 = lambda b, v: sum(g.m[b + i] == v for i in range(704))
    for n in range(len(world.rooms)):
        k = int((z[f'a{n}'] == 0x40).sum())
        if not k: continue
        g.visit(n, 100, 100)
        [w.f('') for _ in range(9)]
        assert n40(A, 0x40) == k and not n40(S, 7), ('seen by lamplight', n)
        w.f('F')
        w.f('')
        assert g.b('dark') and n40(A, 7) == k and n40(S, 7) > k * .6, ('not seen in the dark',
                                                                       n)
        g.call('enter')
        assert n40(A, 7) == k, ('not seen on the way in', n)
        w.f('F')
        w.f('')
        assert not g.b('dark') and n40(A, 0x40) == k and not n40(A, 7), ('it stays', n)
        seen += 1
    # an eye, for a moment
    c = next(i for i in range(704) if g.m[A + i] == 0x47 and i < 200)
    g.m[A + c] = 0
    for i, v in enumerate((60, 1, 0, 255)):
        g.m[sym['THINGS'] + i] = v
    g.call('things')
    w.f('F')
    t = []
    for _ in range(60):
        w.f('')
        t.append(g.m[A + c])
    assert t[0] == 0 and t[25] == 6 and t[-1] == 0, t
    w.f('F')
    for n, q in world.glows.items():
        for m, (a, b) in q.items():
            k = sym['M_' + m.upper()]
            old = g.b('marks', k >> 3)
            g.put('marks', old & ~(1 << (k & 7)), k >> 3)
            g.visit(n, 100, 100)
            p = n40(A, a)
            e = n40(A, b)
            assert p
            g.put('marks', old | 1 << (k & 7), k >> 3)
            g.visit(n, 100, 100)
            assert not n40(A, a) and n40(A, b) == e + p, ('still empty', n, m)
    print(seen, 'drawings in the dark, and an eye that opens;', w.late, 'late frames of', w.n)

def journey(w, show=lambda: None):
    g = w.g
    at = lambda n: g.b('where') == room(n)
    w.f('_')
    assert not g.b('shot0'), 'shoots before the lamp'
    w.side('E', 'cliff')
    w.side('E', 'gate')
    w.near(40, 'the lamp to come back to')
    assert g.b('camp') == room("KEEPER'S HOUSE") + 1
    w.side('E', 'house')
    w.side('N', 'stair')
    assert at('THE LANTERN')
    w.go(
        lambda t: g.b('marks', lamp >> 3) >>
        (lamp & 7) & 1 or t[3] == 0 and 66 <= t[0] <= 82 and t[1] >> 8 == 100,
        'THE LAMP') if (lamp := sym['SHOT']) else 0
    w.f('')
    assert g.mark('lamp'), 'the lamp does not light'
    w.side('S', 'lantern')
    w.side('W', 'stair down')
    w.near(98, 'under the small lamp')
    while g.b('freeze'):
        w.f('')
    for i in range(60):
        w.f('P' if i % 20 == 0 else 'W_' if i % 20 == 9 else 'W')
        if g.mark('house'): break
    assert g.mark('house'), 'the floor is shut'
    while at("KEEPER'S HOUSE"):
        w.f('')  # the lamp takes its time, then the floor goes
    ride(w, 'D')
    w.side('E', 'landing')
    w.side('E', 'great cog')
    w.item('EMBER')
    w.side('W', 'back')
    w.near(56, 'before the crust')
    [w.f('P') for _ in range(3)]
    throw(w)
    [w.f('') for _ in range(60)]
    if g.b('where') == room('GREAT COG'): w.side('S', 'through the crust')
    assert g.mark('crust') and at('WICKWORKS'), 'the crust holds'
    if 'wick' in world.gives.values(): burn(w)
    w.side('E', 'wickworks')
    n = 0
    while not g.mark('falena'):
        w.f('')
        n += 1
        assert n < 4000, 'Falena never goes'
    print('Falena goes after', n)
    [w.run(d) for d in 'WWSS']
    assert at('THE FALL') and g.mark('fled'), 'no way out'
    while g.b('air'):
        w.f('')
    print('out of Pendulum after', w.n)
    w.side('W', 'the fall')
    w.go(lambda t: t[3] == 0 and abs(t[0] - 72) < 3 and t[1] >> 8 == 28, 'before the crust')
    [w.f('O') for _ in range(3)]
    throw(w)
    [w.f('') for _ in range(90)]
    assert g.mark('salt'), 'the crust holds'
    w.side('W', 'the gallery')
    w.side('N', 'up the tree')
    w.item('SAIL')
    w.side('S', 'two hands')
    w.side('E', 'down the tree')
    w.side('S', 'over the pillar')
    assert at('THE BELL')
    sing(w)
    w.side('E', 'the bell')
    w.side('E', 'the chimney')
    w.side('E', 'pipeworks')
    w.side('E', 'under the screw')
    assert at('THE FURNACE')
    burn(w, 32, 'furnace')
    assert g.m[sym['ABASE'] + 10 * 32 + 16] == 0x46, 'the oven stays cold'
    w.side('W', 'the furnace')
    w.side('N', 'up the screw')
    w.side('W', 'the turbine')
    w.item('GLEAM')
    w.near(26, 'the glass')
    dash(w, 'O')
    assert at('THE FALL'), g.pos
    w.side('N', 'the fall')
    w.side('N', 'counterweight')
    w.go(lambda t: t[3] == 0 and t[1] >> 8 == 116 and 182 <= t[0] <= 194, 'under the hatch')
    while not g.mark('hatch'):
        w.f('Q')
        assert w.n < 20000, 'the hatch holds'
    [w.f('') for _ in range(90)]
    w.side('N', 'the hatch')
    w.side('E', 'landing')
    w.side('E', 'great cog')
    w.near(190, 'the glass')
    dash(w, 'P')
    assert at('PITCH DARK'), g.pos
    w.side('S', 'pitch dark')
    w.side('S', 'no floor')
    w.side('E', 'many eyes')
    w.item('SNUFF')
    w.side('W', 'the nest')
    w.side('N', 'up the shaft')
    assert at('NO FLOOR')
    w.near(40, 'the wall of light')
    w.f('F')
    w.f('')
    assert g.b('dark')
    while at('NO FLOOR'):
        w.f('O')
        assert w.n < 30000, 'the shade holds'
    w.f('F')
    duel(w, lure, 'falena2', 'Falena stays after')
    w.side('W', 'the lens')
    w.side('W', 'wickworks')
    w.side('N', 'up the rope')
    assert at('WEIGHT LANDING')
    ride(w, 'D')
    assert at('THE BOTTOM'), g.pos
    w.side('E', 'the bottom')
    duel(w, climb, 'first', 'the First looks away after')
    w.side('E', 'nadir')
    answer(w)
    w.f('F') if g.b('dark') else 0
    w.side('W', 'the heart')
    w.side('W', 'nadir')
    lifted(w)
    assert at('WEIGHT HOUSE') and not any(g.b(f'foe{i}') for i in range(4))
    w.side('N', 'the counterweight')
    w.side('E', 'house')
    w.side('N', 'stair')
    assert at('THE LANTERN')
    print('the great lamp', w.n)
    w.near(144, 'under the great lamp')
    while g.b('flee') & 2:
        w.f('')
    assert at('THE LANTERN') and g.b('playing') + 256 * g.b('playing', 1) == sym['T_RISE']
    w.f('F')
    w.f('')
    assert g.b('over') == 3, 'it still burns'
    n = 0
    while g.b('over') == 3:
        w.f('')
        n += 1
        assert n < 400
    print('the light is out', w.n)

def keepers(w):
    """Her touch lights a keeper, and it burns ever after. The one at the cliff is not there before the snuff."""
    g = w.g
    put = lambda n, v: (k := sym['M_' + n.upper()],
                        g.put('marks',
                              g.b('marks', k >> 3) & ~(1 << (k & 7)) | v << (k & 7), k >> 3))
    found = 0
    put('snuff', 0)
    g.visit(0, 200, 116)
    w.f('')
    assert not g.b('places'), 'too soon'
    put('snuff', 1)
    w.god = True
    for n, (_, _, art) in enumerate(world.rooms):
        for y, r in enumerate(art):
            if 'g' not in r: continue
            x = r.index('g')
            lit = lambda: sum(g.m[sym['ABASE'] + (y + j) * 32 + x + i] == 0x46 for j in (0, 1)
                              for i in (0, 1))
            g.visit(n, x * 8 - 8 & 254, y * 8 - 12)
            assert lit() == 0 and not g.mark(f'k{n}')
            [w.f('') for _ in range(60)]
            assert g.mark(f'k{n}') and lit() == 4, ('it stays cold', n, lit())
            g.visit(n, 100, 100)
            w.f('')
            assert lit() == 4 and 10 not in [g.b('places', 4 * i)
                                             for i in range(3)], ('it went cold', n, lit())
            found += 1
    assert found == 5
    print(found, 'keepers light again')

def hollow(w):
    """False rock is rock until she is out of Pendulum. Then the light of the signal goes through it, and so does she; where glass
    is behind, only with the gleam. The map does not tell."""
    g = w.g
    m = sym['M_FLED']
    put = lambda v: g.put('marks',
                          g.b('marks', m >> 3) & ~(1 << (m & 7)) | v << (m & 7), m >> 3)
    found = 0
    w.god = True
    for n, (_, _, art) in enumerate(world.rooms):
        for col, side, k in ((0, 2, 'O'), (31, 3, 'P')):
            if art[15][col] not in '%&': continue
            glass = art[15][col] == '&'
            o = world.near[n][side]
            x = 40 if side == 2 else 190
            near = 8 if side == 2 else 222
            cell = lambda y: g.m[0x5800 + y * 32 + col]
            g.put('powers', 18)

            def push(keys, frames=60):
                g.visit(n, near, 116)
                [w.f('') for _ in range(35)]
                g.put('hero', near, 3)
                w.f('')
                for i in range(frames):
                    w.f(k + (keys if i == 2 else ''))
                return g.b('where')

            put(0)
            g.visit(n, near, 116)
            assert push('') == n and push('S') == n, ('no rock', n)
            for i in range(480):
                w.f('')
                assert cell(15) != 7, ('it is given away too soon', n)
            put(1)
            g.visit(n, near, 116)
            lit = []
            for i in range(480):
                w.f('')
                lit.append((cell(15) == 7, cell(12) == 7))
            assert any(a for a, _ in lit) and not any(b for _, b in lit), ('no light', n)
            assert push('') == (n if glass else o) and push('S') == o, (
                'she does not go through', n)
            assert not g.m[sym['plan'] + 3 * n + 2] >> side & 1, 'the map tells'
            found += 1
    print(found, 'false walls')

def night(w):
    """The hours run with the interrupt, stop in the pause, and are told by the sundial; not to who came by a code."""
    g = w.g
    time = lambda: sum(
        g.b('digits', i) * k
        for i, k in enumerate((1, 10, 60, 600, 3600, 36000))) * 50 + g.b('jiffy')
    at = sym['hour.text'] - 0xC000
    told = lambda: bytes(g.z.memory.banks[sym['B_FAR']][at:at + 16]).decode()
    w.f('')
    a = time()
    t = w.late
    [w.f('') for _ in range(500)]
    assert 500 <= time() - a <= 500 + 2 * (w.late - t) + 1, (time() - a, w.late - t)
    a = time()
    g.keys('E')
    g.to('map.draw')
    g.keys('')
    [g.to('map.draw') for _ in range(200)]
    g.keys('P')
    g.to('main')
    g.keys('')
    w.f('')
    assert time() - a < 20, 'it runs in the pause'
    for i, v in enumerate((8, 5, 9, 5, 9, 0)):
        g.put('digits', v, i)
    g.visit(world.dial, 40, 116)
    assert told() == '    00:00:00    '
    [w.f('') for _ in range(260)]
    line = lambda: any(g.m[0x4000 + 0x1000 + 6 * 32 + 256 * k + 12] for k in range(8))
    assert told()[4:9] == '10:00' and g.b('named') >= 40 and line(), (told(), g.b('named'))
    was = told()
    g.visit(0, 60, 116)
    [w.f('') for _ in range(120)]
    assert told() == was
    g.put('coded', 1)
    g.visit(world.dial, 40, 116)
    [w.f('') for _ in range(300)]
    assert told() == was and not g.b('named'), 'it tells what it does not know'
    print('the night is told:', was.strip())

def answer(w):
    """The last light says short, short, long. Said back wrong it does nothing; said back right the sea comes in."""
    g = w.g
    f = lambda n, k='': [w.f(k) for _ in range(n)]
    f(60)
    assert g.b('flee') == 8

    def say(l):
        if not g.b('dark'): f(1, 'F')
        f(80)
        for n in l:
            f(1, 'F')
            f(n)
            f(1, 'F')
            f(14)

    say((14, 70))
    say((14, 14, 14))
    assert not g.mark('rise') and not g.b('over'), 'any word will do'
    say((14, 14, 90))
    assert g.mark('rise') and g.b('flee') == 4, 'she is not heard'

def lifted(w):
    """Up from THE BOTTOM, through every zone, to the top of the shaft."""
    g = w.g
    seen = []
    w.go(lambda t: t[3] == 0 and t[1] >> 8 == 100 and 100 <= t[0] <= 130, 'the counterweight')
    n = w.n
    while not seen or g.b('ride') or seen[-1] != 5:
        w.f('' if g.b('ride') else 'W')
        r = g.b('where')
        assert w.n < n + 1800, ('stuck', g.pos)
        if seen[-1:] != [r]: seen.append(r)
    assert seen == [*world.climb, 5] and not g.b('weight') & 128 and g.b('playing') + 256 * g.b(
        'playing', 1) == sym['T_RISE'], seen
    print('up through', len(seen), 'rooms in', w.n - n, 'frames')

def throw(w, k=''):
    """Hold until the ember is ready, and let go."""
    for _ in range(22):
        w.f(k + 'A')
    w.f(k)

def ride(w, k):
    g = w.g
    r = g.b('where')
    w.go(lambda t: t[3] == 0 and t[1] >> 8 == 100 and 100 <= t[0] <= 130, 'the counterweight')
    n = 0
    while g.b('where') == r or g.b('ride'):
        w.f(k if g.b('where') == r else '')
        n += 1
        assert n < 200, 'it does not move'

def burn(w, x=104, m='wick'):
    g = w.g
    w.near(x, 'the end of the wick')
    w.f('P')
    throw(w)
    n = 0
    while not g.mark(m):
        w.f('')
        n += 1
        assert n < 400, 'the wick does not burn'
    [w.f('') for _ in range(90)]  # what opens takes its time

def hymn(s, arm):
    """What a careful player does: be there for the long note, and away when it leaves."""
    g = s.g
    go = lambda x: '' if abs(g.b('hero', 3) - x) < 4 else 'P' if g.b('hero', 3) < x else 'O'
    x, y, t, who, air = g.b('hero', 3), g.b('hero', 5), g.b('beat'), g.b('act'), g.b('air')
    st = g.b('stage')
    for o in ('orb0', 'orb1'):  # a note at this height
        if st == 1 and g.b(o) == 1 and g.b(
                o, 5) > 90 and 0 < g.b(o, 3) - 8 - x + 60 < 70 and abs(g.b(o, 3) + 4 - x -
                                                                       12) < 34:
            s.up = s.n
            return 'Q'
    if air and st == 1: return 'Q' * (s.n - s.up < 16)
    # a shard, and then a note
    if st == 1 and who & 1 and t > 48 and g.b('orb2') == 1:
        return go(100 if g.b('orb2', 3) < 90 else 60)
    if st == 1 and t > 40 and g.b('orb2') == 1 and abs(g.b('orb2', 3) + 4 - x - 12) < 22:
        return 'O' if x > 60 else 'P'
    if st == 1 and who & 1 and s.high and g.b('strip', 1): return go(150)
    if st == 1 and who & 1:
        d = go(60)
        if t < 34: return d or ('O' if g.b('face') < 128 else '')
        return arm if t in (34, 35, 48) and g.b('face') > 127 else ''
    if st == 1 and who & 2:
        d = go(150 if s.high else 198)
        return d or ('P' * s.high + 'W' +
                     arm if t > 35 and t % 8 < 2 and t < 58 else 'W' if t < 60 else '')
    if st == 2: return go(168 if g.b('furl') == 72 else 116 if s.under else 60)
    if st == 3:
        d = go(168)
        if d: return d + ('Q' if air else '')
        if t < 34 or t > 84:
            return ('Q' if y > 18 else '') + (
                'O' if g.b('face') < 128 else '') if air else 'Q' * (t % 8 < 6)
        if t < 38: return 'O' * (g.b('face') < 128) + arm * (t in (35, 36)) + 'Q'
        return ''
    return ''

def choir(s, arm):
    """The keys of this frame, with flames ('_') or an ember ('')."""
    k = hymn(s, arm)
    return k + 'A' * (arm == '' and s.g.b('stage') in (1, 3) and 8 < s.g.b('beat') < 37)

def sing(w):
    g = w.g
    n = w.n
    w.up = 0
    w.high = w.under = False
    while not g.mark('choir'):
        w.f(choir(w, '_'))
        assert w.n < n + 6000, 'the Choir never stops'
    print('the Choir answers after', w.n - n)
    while g.b('lair'):
        w.f('')
    [w.f('') for _ in range(90)]

LAMPS = ((44, 104), (212, 104), (124, 136))

def go(s, x, near=4):
    h = s.g.b('hero', 3)
    return '' if abs(h - x) < near else 'P' if h < x else 'O'

def lure(s, dark):
    """What a careful player does: light a lamp, put out her own, walk away, and shoot her while she drinks."""
    g = s.g
    x, y, air, out, beat = g.b('hero', 3), g.b('hero', 5), g.b('air'), g.b('dark'), g.b('beat')
    sip, burn = g.b('sip'), g.b('burn', 1)
    home = g.b('perch')
    st = g.b('stage')
    if st or g.b('did') == 255: return ''
    fx, fy, time = g.b('foe0', 3), g.b('foe0', 5), g.b('foe0', 10)
    right = g.b('foe0', 7) < 128
    for o in ('orb0', 'orb1'):
        if g.b(o) and abs(g.b(o, 3) + 4 - x - 12) < 18:
            return 'P' if (g.b(o, 3) + 4 < x + 12 and x < 206) or x < 20 else 'O'
    i = next(
        (i for i in (0, 2, 1) if g.m[sym['ABASE'] +
                                     (LAMPS[i][1] // 8 - 1) * 32 + LAMPS[i][0] // 8 - 1] != 1),
        None)
    if i is None: return ''
    # where to wait, clear of her way out
    lx, ly = LAMPS[i]
    side = -1 if i == 1 or i == 2 and home == 2 else 1
    far = lx - 12 + side * 56
    if burn:
        if dark and not out and sip == 0: return 'F' if s.n % 2 else ''
        if sip == 2:
            if side * (x - far) < -8: return 'OP'[side > 0]
            if (g.b('face') > 127) != (side > 0): return 'PO'[side > 0]
            if ly > 120: return '_' if s.n % 12 == 0 else ''
            if air: return 'Q' * (y > 90) + '_' * (76 < y < 92 and s.n % 10 == 0)
            return 'Q' if s.n % 2 else ''
        return go(s, far)
    if time: return ('Q' if air or 0 < (x - fx if right else fx - x) < 46 and fy > 70 else '')
    if beat > 34 and g.b('act') & 2 and not dark: return ''
    if abs(x - lx + 12) < 10 and (ly > 120 or y < 100): return 'A' if g.b('charge') < 40 else ''
    if air: return 'Q' + go(s, lx - 12)
    if ly < 120 and y > 100: return go(s, lx - 12 + side * 28) or 'Q'
    return go(s, lx - 12)

def climb(s, dark):
    """What a careful player does: be under the open eye, off the light when it burns, and climb in the dark."""
    g = s.g
    x, y, air, out, t = g.b('hero', 3), g.b('hero', 5), g.b('air'), g.b('dark'), g.b('beat')
    st, look, does = g.b('stage'), g.b('act'), g.b('perch')
    if st < 2 or st == 5: return ''
    ex = 92 if look & 1 or not look else 140
    fire = 'W_' if s.n % 10 == 0 else 'W'
    for o in ('orb0', 'orb1'):
        if st < 4 and g.b(o) and g.b(o, 5) < 120 and abs(g.b(o, 3) + 4 - x - 12) < 20:
            return 'P' if g.b(o, 3) + 4 < x + 12 and x < 150 or x < 76 else 'O'
    if st == 2:
        if does & 1 and 48 <= t < 92:  # out of the light
            c = g.b('strip', 7) * 8 - 12
            out = c - 22 if x < c + 16 and c >= 32 or c > 170 else c + 54
            return go(s, out) if g.b('strip', 6) and c - 14 < x < c + 46 else ''
        return go(s, ex, 3) or (fire if 37 < t < 48 else '')
    if st == 3:
        inside = 62 < x < 178
        left = x < 120
        if not inside:
            return go(s, 44 if left else 196) if t >= 47 or t < 3 else (
                'S' if s.n % 4 == 0 and
                (36 < x < 62 or 178 <= x < 204) else '') + ('P' if left else 'O')
        if inside:
            if t >= 47 or t < 3:
                if t > 66: return 'Q' if s.n % 2 else ''
                return ('S' if s.n % 4 == 0 and
                        (x < 80 or x > 158) else '') + ('O' if left else 'P')
            return go(s, ex, 3) or (fire if 37 < t < 47 else '')
    if st == 4:
        left = x < 120
        if not dark: return go(s, 30 if left else 200)
        if y > 100:
            return go(s, 56 if left else 176) or 'Q' if t > 94 or t < 20 else go(
                s, 56 if left else 176) or 'Q'
        if not out and y > 70: return 'F' if s.n % 2 else ''
        tx, ty = (32, 60) if y > 75 else (56, 36)
        if not left: tx = 232 - tx
        if not air and y == 36: return '_' + ('P' if left else 'O')
        return go(s, tx, 3) + ('Q' if air or s.n % 2 else '')
    return ''

def duel(w, keys, m, say):
    """Until the mark of this boss is there, and what it opens is open."""
    g = w.g
    n = w.n
    while not g.mark(m):
        w.f(keys(w, True))
        assert w.n < n + 9000, (m, 'never comes')
    print(say, w.n - n)
    while g.b('lair'):
        w.f('')
    [w.f('') for _ in range(90)]

def dash(w, k):
    w.f(k)
    w.f('')
    for _ in range(30):
        w.f('')
    w.f(k + 'S')
    for _ in range(26):
        r = w.g.b('where')
        w.f(k)
        if w.g.b('where') != r: break
    for _ in range(20):
        w.f('')

def death(w):
    """Without the safety net: the hero can die, and starts the room again."""
    g = w.g
    w.god = False
    g.put('hp', 1)
    g.put('safe', 0)
    g.put('hero', 150, 3)
    for i in range(1500):
        w.f('')
        if g.b('over') == 2: break
    assert g.b('over') == 2, 'cannot die'
    for _ in range(130):
        w.f('')
    assert g.b('over') == 0 and g.b('hp') == g.b('maxhp')
    print('died and came back')

def aims(w):
    """A shot goes where the lamp points, flame and ember, both ways."""
    g = w.g
    g.put('powers', 4)
    sg = lambda v: (v > 0) - (v < 0)
    word = lambda n, o: s16(g.b(n, o) + 256 * g.b(n, o + 1))
    for keys, air, way in (('P', 0, (1, 0)), ('W', 0, (0, -1)), ('PW', 0, (1, -1)),
                           ('OW', 0, (-1, -1)), ('O', 0, (-1, 0)), ('D', 1, (0, 1)),
                           ('PD', 1, (1, 1)), ('OD', 1, (-1, 1))):
        for shoot in '_A':
            for _ in range(70):
                w.f('')
            g.put('hero', 152, 3)
            g.put('shot2', 0)
            w.f('')
            assert g.b('air') == 0
            if keys in ('W', 'D'): w.f('P')
            if air: [w.f('Q') for _ in range(12)]
            w.f(keys)
            if shoot == '_':
                w.f(keys + shoot)
                got = sg(word('shot0', 6)), sg(word('shot0', 8))
            else:
                w.f(keys + shoot)
                assert g.b('shot2') == 4
                g.put('charge', 40)
                w.f(keys)
                assert g.b('shot2') == 2, (keys, 'not thrown')
                got = sg(word('shot2', 6)), sg(word('shot2', 8) + 0x180 - 0x28)
            assert got == way, (keys, shoot, got, way)
    print('aims eight ways')

def light(w):
    """The signal lights the scenery, never the rock, and leaves nothing behind."""
    g = w.g
    w.side('E', 'cliff')
    lit = dark = rest = 0
    for i in range(600):
        w.f('')
        hot = set()
        for o in range(14):
            h = sym['hero'] + o * sym['OBJ']
            for c in (12, 20):
                x, y, n = g.m[h + c], g.m[h + c + 1], g.m[h + c + 2]
                if n:
                    hot |= {
                        r * 32 + k
                        for r in range(y // 8, (y + n + 7) // 8)
                        for k in range(x, x + 5)
                    }
        d = [
            c for c in range(704)
            if c not in hot and g.m[sym['CELL'] + c] != 5 and g.m[0x5800 + c] != g.m[0x7600 + c]
        ]
        assert all(
            g.m[0x5800 + c] == {1: 5, 2: 3}[g.m[0x7600 + c]] and g.m[sym['CELL'] + c] == 0
            for c in d), i
        lit = max(lit, len(d))
        rest = 0 if d else rest + 1
        dark = max(dark, rest)
    assert lit > 40 and dark > 250, (lit, dark)
    print('light falls on', lit, 'cells')

def edges(w):
    """Rock stops a dash that starts inside a barrier; nobody jumps out over the edge."""
    g = w.g
    g.put('powers', 7)
    g.visit(room('THE FALL'), 226, 100)
    [w.f('') for _ in range(6)]
    w.f('P')
    w.f('PS')
    [w.f('') for _ in range(40)]
    assert g.b('dash') == 0, ('frozen', g.pos)
    g.visit(room('THE CLIFF'), 170, 84)
    [w.f('') for _ in range(20)]
    for i in range(60):
        w.f('' if i == 17 else 'Q')
        assert g.b('where') == room('THE CLIFF'), ('left by the sky', g.pos)
    print('edges hold')

AY = (0, 1, 8, 11, 12, 2, 3, 9, 6, 7, 4, 5, 10)

def tunes(w):
    """The machine plays every tune as it was written, twice through where it goes round."""
    import music
    # nothing else to do
    g = w.g
    m = g.m
    g.to('main')
    m[0x5B00] = 0x76
    m[0x5B01] = 0x18
    m[0x5B02] = 0xFD
    g.r[24] = 0x5B00
    for n, (bars, loop) in music.TUNES.items():
        F = music.frames(bars, (2 * len(bars) - loop) * music.BAR, loop)
        g.to('isr.quiet')
        a = sym['T_' + n.upper()]
        for v in range(sym['va'], sym['noise'] + 1):
            m[v] = 0
        for k, v in dict(song=a & 255, left=0, sfx=0, next=0).items():
            g.put(k, v)
        g.put('song', a >> 8, 1)
        g.put('sfx', 0, 1)
        g.put('next', 0, 1)
        for i, f in enumerate(F):
            g.p.env = -1
            g.to('isr')
            g.to('isr.quiet')
            got = [g.p.ay[r] for r in AY]
            want = [int(f[r]) for r in AY]
            assert got == want and g.p.env == f[13], (n, i, got, want, g.p.env, f[13])
    g.r[24] = sym['main']
    print('plays every tune')

def pulse(w):
    """A new zone waits for the pulse, then starts on its first note."""
    import music
    g = w.g
    first = music.frames(music.TUNES['salt'][0], 1)[0]
    # a silent voice may have any period
    heard = lambda R: [
        int(R[7]), *(int(R[8 + c]) for c in range(3)), *(R[c * 2] + 256 * R[c * 2 + 1]
                                                         for c in range(3) if R[8 + c])
    ]
    for wait in (3, 40, 60):
        g.put('where', 0)
        g.put('playing', 0)
        g.put('fanfare', 1)
        [w.f('') for _ in range(100)]
        while g.b('beat') != wait:
            g.to('isr')
            g.to('isr.quiet')
        g.put('where', room('THE FALL'))
        g.put('fanfare', 1)
        w.f('')
        n = 0
        while g.b('next', 1):
            last = g.b('beat')
            g.to('isr')
            g.to('isr.quiet')
            n += 1
            assert n <= 48, 'it never comes'
        assert last in (47, 95) and heard(g.p.ay) == heard(first), (wait, last, heard(g.p.ay),
                                                                    heard(first))
    g.put('where', 0)
    print('tunes change on the pulse')

def weight(w):
    """A jump does not silence a wound, a wound silences a jump."""
    g = w.g
    now = lambda: g.b('sfxnow') + 256 * g.b('sfxnow', 1)
    for _ in range(80):
        w.f('')
    w.f('Q')
    assert now() == sym['sfxjump'] and g.b('sfx', 1)
    g.put('safe', 0)
    g.put('foe0', 1 + 6)
    g.put('foe0', g.b('hero', 3), 3)
    g.put('foe0',
          g.b('hero', 5) + 8, 5)
    g.put('foe0', 9, 28)
    for _ in range(3):
        w.f('Q')
    assert now() == sym['sfxhurt'], 'the wound is not heard'
    g.put('foe0', 0)
    g.put('air', 0)
    g.put('stun', 0)
    w.f('')
    g.put('air', 0)
    w.f('Q')
    assert g.b('air') == 1 and now() == sym['sfxhurt'], 'the jump cuts the wound'
    for _ in range(90):
        w.f('')
    print('heavy sounds win')

def marks(w):
    """Things come and go with marks, and a gate opens for good."""
    g = w.g
    at = sym['THINGS']
    w.f('')

    def things(*b):
        for i, v in enumerate((*b, 255)):
            g.m[at + i] = v
        for f in ('foe0', 'foe1'):
            g.put(f, 0)

    lamp = (6, 80, 40)
    for m in (45, 63):
        for want in (0, 1):
            things(64 | m, *lamp)
            g.call('things')
            assert (g.b('foe0') == 6) == (want == 1)
            things(128 | m, *lamp)
            g.call('things')
            assert (g.b('foe0') == 6) == (want == 0)
            g.put('marks', g.b('marks', m >> 3) | 1 << (m & 7), m >> 3)
    cell = sym['CELL'] + 10 * 32 + 7
    g.m[cell] = 8
    g.m[cell + 1] = 9
    things(64 | 40, 63, 8, 0)
    g.call('things')
    assert g.m[cell] == 8
    g.call('gate', 8)
    assert g.m[cell] == 136 and g.b('marks', 5) & 1, 'not on its way out'
    for _ in range(12):
        w.f('')
    assert g.m[cell] == 0 and g.m[0x5800 + 10 * 32 +
                                  7] == 0x47 and g.m[cell + 1] == 9 and g.b('marks', 5) & 1
    g.m[cell] = 8
    g.call('things')
    assert g.m[cell] == 0
    x, y = g.b('hero', 3), g.b('hero', 5)
    row = (y - 20) // 8
    for c in range(32):
        g.m[sym['CELL'] + row * 32 + c] = 9
    things(64 | 41, 63, 9, 0)
    w.f('Q')
    [w.f('Q') for _ in range(8)]
    [w.f('') for _ in range(12)]
    assert g.b('marks', 5) & 2 and all(g.m[sym['CELL'] + row * 32 + c] == 0
                                       for c in range(32)), 'a head does not open the hatch'
    g.m[cell] = 5
    ink = sym['ABASE'] + 10 * 32 + 7
    things(128 | 44, 62, 0x43, 0)
    g.call('things')
    assert g.b('cold') and g.m[ink] == 0, 'hot air before its mark'
    g.call('fulfil', 44)
    assert not g.b('cold') and g.m[ink] == 0x43, 'no hot air after its mark'
    g.call('things')
    assert not g.b('cold')
    print('marks open and close')

def rides(w):
    """The counterweight takes her down and back, and leaves both rooms as they were."""
    g = w.g
    room = lambda: [
        bytes(g.m[sym[a] + i] for i in range(n))
        for a, n in (('BG', 5632), ('ABASE', 704), ('CELL', 704))
    ]

    def ride(key, to):
        [w.f(key) for _ in range(6)]
        w.f('')
        [w.f(key) for _ in range(6)]
        w.f(key + '_')
        [w.f(key) for _ in range(6)]
        assert not g.b('ride'), 'a glance or a shot starts it'
        [w.f('') for _ in range(14)]
        n = 0
        while not g.b('ride'):
            w.f(key)
            n += 1
            assert n < 20, 'it does not start'
        n = 0
        while g.b('ride'):
            w.f('')
            n += 1
            assert n < 120 and (not g.b('ride')
                                or g.b('hero', 5) + 28 == g.b('deck')), (n, g.pos, g.b('deck'))
        assert g.pos == (to, 112, 100), g.pos
        assert g.b('squat') and g.b('ghost0') == 11, 'it stops without weight'

    for n in range(len(world.rooms)):
        if world.ride(n) & 2:
            for h in world.holds.get(n, ()):
                i = sym['M_' + h.upper()]
                g.m[sym['marks'] + (i >> 3)] |= 1 << (i & 7)
            m = world.lift(n, 2)
            g.visit(m, 112, 100)
            w.f('')
            low = room()
            g.visit(n, 112, 100)
            w.f('')
            top = room()
            ride('D', m)
            assert room() == low
            ride('W', n)
            assert room() == top
            print('the counterweight goes down and up', n)

def lamps(w):
    """A lamp lights by a touch or a shot, opens what waited, and calls the fallen back."""
    g = w.g
    w.side('E', 'cliff')
    [w.f('P') for _ in range(20)]
    [w.f('') for _ in range(20)]
    at = sym['THINGS']
    cell = sym['CELL'] + 5 * 32 + 9
    x, y = g.b('hero', 3) & 0xF8, g.b('hero', 5) + 8 & 0xF8
    lit = lambda a, b: g.m[sym['ABASE'] + (b // 8) * 32 + a // 8] == 0x46

    def put(*b):
        for i, v in enumerate((*b, 255)):
            g.m[at + i] = v
        g.m[cell] = 8
        [g.put(f, 0) for f in ('foe0', 'foe1')]
        g.call('things')

    put(64 | 50, 63, 8, 0, 64 | 50, 12, x, y, 128 | 50, 10, x, y)
    assert g.b('places') == 10 and g.m[cell] == 8 and not lit(x, y)
    w.f('')
    assert g.b('marks',
               6) & 4 and g.b('fanfare') and g.b('places') == 0, 'a touch does not light it'
    seen = []
    for _ in range(60):
        w.f('')
        seen.append(
            sum(g.m[sym['ABASE'] + (y // 8 + j) * 32 + x // 8 + i] == 0x46 for i in (-1, 0, 1)
                for j in (-1, 0, 1)))
    assert [seen.count(n) for n in (1, 5)] == [17, 18] and seen[-1] == 9 and g.m[cell] == 0, (
        'it does not take the signal to light', seen)
    g.call('things')
    assert g.b('places') == 0 and lit(x, y), 'it does not stay lit'
    put(64 | 51, 63, 8, 0, 128 | 51, 11, x + 48, y)
    w.f('P')
    assert g.b('places') == 11 and not g.b('marks', 6) & 8
    w.f('P_')
    for _ in range(70):
        w.f('')
    assert g.b('marks', 6) & 8 and g.m[cell] == 0 and lit(x + 48, y), 'a shot does not light it'
    x = g.b('hero', 3) & 0xF8
    put(9, x, y)
    [w.f('') for _ in range(40)]
    assert g.b('camp') == g.b('where') + 1 and lit(x, y), 'the lamp does not save'
    old, w.god = w.god, False
    g.put('hp', 1)
    [w.f('') for _ in range(9)]
    assert g.b('hp') == 1, 'a lamp mends more than once a visit'
    g.call('things')
    [w.f('') for _ in range(9)]
    assert g.b('hp') == g.b('maxhp'), 'a lamp does not mend who comes back'
    w.god = old
    here = g.b('where')
    w.side('E', 'away from the lamp')
    g.put('over', 2)
    g.put('wait', 1)
    for _ in range(3):
        w.f('')
    assert g.b('where') == here and g.b('hero', 3) & 0xF8 == x, 'the lamp does not call back'
    n = next(n for n, c in world.gives if c == 'm')
    m = sym['SHOT']
    g.put('marks',
          g.b('marks', m >> 3) & ~(1 << (m & 7)), m >> 3)
    g.visit(n, 200, 100)
    art = world.rooms[n][2]
    Y, X = next((i, r.index('m')) for i, r in enumerate(art) if 'm' in r)
    old = [g.m[sym['ABASE'] + i] for i in range(704)]
    g.m[sym['hero'] + 3] = X * 8 - 8
    g.m[sym['hero'] + 5] = Y * 8 - 8
    [w.f('') for _ in range(60)]
    for i, c in enumerate(''.join(art)):
        assert g.m[sym['ABASE'] + i] == (0x46 if g.m[sym['CELL'] + i] == 0 and old[i] != 0x47
                                         else old[i]), ('the lantern', i % 32, i // 32)
    print('lamps light')

def beings(w):
    """What light does to the creatures, on a flat floor."""
    g = w.g
    w.f('')
    foe = lambda o: g.b('foe0', o)
    run = lambda n, k='': [w.f(k) for _ in range(n)]

    def put(kind, x, y, hx, face='P', more=()):
        g.put('foe0', 0)
        run(80)
        w.god = True
        run(1, face)
        run(8)
        for i in range(704):
            g.m[sym['CELL'] + i] = int(i >= 18 * 32)
        for i in range(sym['foe0'], sym['foe0'] + 4 * sym['OBJ']):
            g.m[i] = 0
        for i, v in enumerate((kind, x, y, *more, 255)):
            g.m[sym['THINGS'] + i] = v
        for v in ('safe', 'stun', 'pace', 'air', 'dark', 'cool', 'gun', 'orb0', 'orb1', 'orb2'):
            g.put(v, 0)
        g.put('hero', hx, 3)
        g.put('hero', 116, 5)
        g.put('hp', 5)
        w.god = False
        g.call('things')

    put(13, 60, 128, 60)
    assert foe(5) == 116, 'not on its feet'
    run(30)
    put(14, 60, 100, 60)
    run(60)
    assert g.b('hp') == 5, 'the harmless hurt'
    # its back to you and yours to it: it sleeps, even at arm's length
    put(15, 140, 128, 80, 'O')
    run(120)
    assert foe(3) == 140 and foe(11) == 5, 'it wakes in the dark'
    g.put('hero', 134, 3)
    run(20)
    assert g.b('hp') == 5, 'it bites asleep'
    g.put('hero', 80, 3)
    run(1, 'P')
    run(30)
    assert foe(3) == 140, 'no warning'
    run(40)
    assert foe(3) < 140 and foe(11) == 0x45, 'light does not wake it'
    run(1, 'O')
    run(1)
    g.put('hero', 30, 3)
    run(90)
    x = foe(3)
    assert foe(11) == 5
    run(60)
    assert foe(3) == x, 'it walks on in the dark'
    run(1, 'P')
    n = 0
    while g.b('hp') == 5 and n < 400:
        run(1)
        n += 1
    assert 60 < n < 400, ('it does not reach you', n)
    run(2)
    assert foe(11) == 5 or foe(8) == 0, 'it does not rest'
    w.god = True
    put(15, 140, 128, 60)
    n = 0
    while foe(0) and n < 200:
        w.f('_' if n % 16 == 0 else '')
        n += 1
    assert 40 < n < 200, ('shots', n)
    # the spider: only over a light, no lower than it, up from one held up; the room keeps no trace
    put(16, 120, 16, 20)
    bg = lambda: bytes(g.m[sym['BG'] + i] for i in range(5632))
    old = bg()
    run(60)
    assert foe(5) == 16 and bg() == old, 'it comes for nothing'
    g.put('hero', 150, 3)
    run(60)
    assert 48 <= foe(5) <= 64 and bg() != old, foe(5)
    run(150)
    assert foe(5) == 120, foe(5)
    g.put('hero', 120, 3)
    g.put('safe', 255)
    run(160, 'W')
    assert foe(5) == 16 and bg() == old, 'thread left behind'
    # the wheel: a tooth a tick, back from a shot, never broken
    put(17, 120, 128, 40)
    run(30)
    x = foe(3)
    run(96)
    assert foe(3) - x == 64, ('not in time', x, foe(3))
    run(1, 'P')
    g.put('foe0', 254, 7)
    run(1, '_')
    n = 0
    while s8(foe(7)) < 0 and n < 80:
        run(1)
        n += 1
    assert n < 80, 'a shot does not turn it'
    for _ in range(12):
        run(8, '_')
    run(400)
    assert foe(0) == 17 and foe(5) == 128, 'broken'
    # the moth finds the lamp that is not lit
    put(14, 40, 60, 60, more=(11, 200, 64))
    run(500)
    a = []
    for _ in range(100):
        run(2)
        a.append((foe(3), foe(5)))
    assert all(abs(x + 12 - 200) < 60 and abs(y - 64) < 40 for x, y in a), (min(a), max(a))
    put(14, 200, 60, 220)
    a = 0
    for _ in range(300):
        run(1)
        a = max(a, foe(3))
    assert 200 < a < 231, ('the moth at the edge', a)
    print('light wakes, turns, draws and drives away')
    deeper(w, put)

def deeper(w, put):
    """The creatures of the three deeper zones, on the same floor."""
    g = w.g
    foe = lambda o: g.b('foe0', o)
    run = lambda n, k='': [w.f(k) for _ in range(n)]
    orbs = lambda: sum(g.b(o) == 1 for o in ('orb0', 'orb1', 'orb2'))
    # the singer: warns, then sings, but not into the lantern
    put(19, 140, 128, 60, 'O')
    a = 0
    seen = 0
    for _ in range(200):
        run(1)
        a |= orbs()
        seen |= foe(11) == 0x45
    assert foe(5) == 116 and a and seen, 'she does not sing'
    put(19, 140, 128, 60)
    run(70)
    a = 0
    for _ in range(200):
        run(1)
        a |= orbs()
        assert foe(11) != 0x45, 'mouth open in the light'
    assert not a, 'she sings into the light'
    # the urchin: over your head in the light, home without it
    put(20, 120, 128, 60)
    run(100)
    assert foe(5) < 112, ('it does not float', foe(5))
    put(20, 120, 128, 60, 'O')
    run(100)
    assert foe(5) == 128
    g.put('foe0', 90, 5)
    run(120)
    assert foe(5) == 128, 'it does not sink'
    # the crab
    put(21, 120, 128, 60)
    run(120)
    assert foe(3) > 150, ('it stays in the light', foe(3))
    put(21, 120, 128, 60, 'O')
    n = 0
    while g.b('hp') == 5 and n < 200:
        run(1)
        n += 1
    assert 20 < n < 200, ('it does not follow', n)
    put(21, 200, 128, 30, 'O')
    run(60)
    assert foe(3) == 200 and foe(11) == 5, 'it follows from afar'

    # the drop: hits who stands under it, sooner than elsewhere, and spares the dark
    def falls(hx, n=384):
        c = 0
        old = 0
        w.god = True
        for _ in range(n):
            run(1)
            v = foe(5) > 24
            c += v and not old
            old = v
        w.god = False
        return c

    put(22, 120, 24, 20)
    assert falls(20) == 4, 'not once a bar'
    put(22, 120, 24, 140)
    assert falls(140) in (7, 8, 9), 'not twice'
    put(22, 120, 24, 112)
    n = 0
    while g.b('hp') == 5 and n < 200:
        run(1)
        n += 1
    assert n < 200, 'it misses'
    put(22, 120, 24, 140)
    g.put('dark', 50)
    run(40)
    assert falls(140, 200) == 0, 'it falls for the dark'
    # the bellows: away, and dark; a walk against them is slow, but arrives
    put(23, 120, 128, 150)
    run(110)
    x = g.b('hero', 3)
    assert x > 156 and g.b('dark') and g.b('hp') == 5, ('no wind', x)
    g.put('dark', 0)
    # the stove: at a lamp that burns
    put(24, 60, 128, 180)
    a = 0
    seen = 0
    for _ in range(200):
        run(1)
        a |= orbs()
        seen |= foe(11) == 0x46
    assert a and seen, 'it does not throw'
    put(24, 60, 128, 180)
    g.put('dark', 50)
    run(4)
    x = foe(3)
    a = 0
    for _ in range(200):
        run(1)
        a |= orbs()
    assert not a and foe(3) == x and foe(11) == 2, 'it throws in the dark'
    g.put('dark', 0)
    # the eyes: straight to the lamp, shut by a shot, nothing in the dark
    put(25, 200, 60, 60)
    run(100)
    assert foe(3) < 160 and foe(5) > 90, (foe(3), foe(5))
    g.put('foe0', 254, 28)
    run(4)
    x = foe(3)
    assert foe(1) == 255
    run(60)
    assert foe(3) == x and foe(1) == 255
    run(60)
    assert foe(3) < x and foe(1) != 255, 'they stay shut'
    g.put('dark', 50)
    run(4)
    x = foe(3)
    run(60)
    assert foe(3) == x and foe(1) == 255, 'eyes in the dark'
    g.put('dark', 0)
    # the blind moth: not for steps
    put(26, 200, 60, 60)
    run(40, 'P')
    assert foe(3) == 200 and foe(11) == 4, 'it hears steps'
    run(2, '_')
    run(90)
    assert foe(3) < 140, 'it is deaf'
    print('the deeper ones sing, float, follow, fall, blow, throw, stare and listen')

def arms(w):
    """The ember is thrown, waits and bites; the gleam dazes; the dark hides; fire runs along a wick."""
    g = w.g
    w.f('')
    g.put('powers', 15)
    X, Y = 60, 116
    for c in range(3, 30):  # an empty floor
        for r in range(18):
            g.m[sym['CELL'] + r * 32 + c] = 0

    def set(foe=None, life=9):
        for o in ('shot0', 'shot1', 'shot2', 'foe0', 'foe1', 'foe2', 'foe3', 'orb0', 'orb1',
                  'orb2'):
            g.put(o, 0)
        for o in ('dash', 'cool', 'stun', 'safe', 'freeze', 'charge'):
            g.put(o, 0)
        for i in range(4):
            g.put('daze', 0, i)
        g.put('hero', X, 3)
        g.put('hero', Y, 5)
        w.f('P')
        g.put('hero', X, 3)
        w.f('')
        if foe:
            for o in (6, 7, 8, 9, 10):
                g.put('foe0', 0, o)
            g.put('foe0', foe[0])
            g.put('foe0', foe[1], 3)
            g.put('foe0', foe[2], 5)
            g.put('foe0', foe[2] * (foe[0] == 6), 8)
            g.put('foe0', 1, 7)
            g.put('foe0', life, 28)

    set()
    [w.f('A') for _ in range(10)]
    w.f('')
    w.f('')
    assert g.b('shot2') == 0, 'thrown too soon'
    throw(w)
    assert g.b('shot2') == 2
    n = 0
    while g.b('shot2') == 2:
        w.f('')
        n += 1
        assert n < 60, 'it never lands'
    x, y = g.b('shot2', 3), g.b('shot2', 5)
    assert g.b('shot2') == 3 and y == 136 and 40 < x - X < 110, ('landed', x, y, n)
    [w.f('') for _ in range(20)]
    assert g.b('shot2') == 3
    g.put('foe0', 7)
    g.put('foe0', x - 30, 3)
    g.put('foe0', 128, 5)
    g.put('foe0', 1, 7)
    g.put('foe0', 9, 28)
    for _ in range(60):
        w.f('')
    assert g.b('foe0', 28) == 6 and g.b('shot2') != 3, ('it does not bite', g.b('foe0', 28))
    set()
    throw(w)
    for _ in range(170):
        w.f('')
    assert g.b('shot2') == 0, 'it burns for ever'
    set((7, X + 30, 128))
    w.f('P')
    w.f('PS')
    for _ in range(14):
        w.f('')
    assert g.b('daze', 3) and g.b('hp') == hp0(g), 'not dazed'
    x = g.b('foe0', 3)
    [w.f('') for _ in range(20)]
    assert g.b('foe0', 3) == x, 'it walks in a daze'
    g.put('hero', x - 50, 3)
    g.put('face', 1)
    w.f('_')
    [w.f('') for _ in range(14)]
    assert g.b('foe0', 28) == 7, ('not twice', g.b('foe0', 28))
    n = 0
    while g.b('foe0', 3) == x:
        w.f('')
        n += 1
        assert n < 70, 'it never wakes'
    assert g.b('daze', 3) == 0
    set((6, X + 30, 100))
    g.put('spits', 1)
    w.f('F')
    w.f('')
    assert g.b('dark') and g.b('hero', 11) == 0x41
    w.f('')
    assert g.b('dark') and all(g.m[0x5800 + 23 * 32 + i] == 1
                               for i in range(26, 31)), 'sparks in the dark'
    for _ in range(140):
        w.f('')
        assert not any(g.b(o) == 1 for o in ('orb0', 'orb1', 'orb2')), 'it sees in the dark'
    set((7, X + 30, 128))
    w.f('_')
    assert not g.b('dark') and g.b('daze', 3) and g.b('shot0') == 1 and g.b(
        'hero', 11) == 0x47, 'no flare'
    set()
    w.f('F')
    w.f('')
    w.f('A')
    w.f('A')
    assert g.b('shot2') == 0, 'an ember in the dark'
    w.f('F')
    assert not g.b('dark')
    at = sym['THINGS']
    cell = lambda c, r: sym['CELL'] + r * 32 + c
    line = [(13, 17), (13, 16),
            (13, 15)] + [(c, 15)
                         for c in range(14, 20)] + [(19, r)
                                                    for r in range(14, 9, -1)] + [(20, 10),
                                                                                  (21, 10)]
    for i, v in enumerate((64 | 52, 63, 8, 0, 128 | 52, 11, 22 * 8, 80, 255)):
        g.m[at + i] = v
    g.m[cell(9, 5)] = 8
    [g.m.__setitem__(cell(*c), 6) for c in line]
    g.call('things')
    set()
    g.put('hero', 70, 3)
    w.f('P')
    w.f('_')
    [w.f('') for _ in range(50)]
    assert g.m[cell(14, 15)] == 6, 'a flame lights a wick'
    throw(w)
    n = 0
    while not g.b('marks', 6) & 16:
        w.f('')
        n += 1
        assert n < 120, ('the wick does not burn', g.b('shot2'))
    # what opens takes its time
    [w.f('') for _ in range(90)]
    assert g.m[cell(9, 5)] == 0, 'nothing opens'
    assert all(g.m[cell(*c)] == 0 for c in line), 'not burnt out'
    set((sym['BOSS'], X + 30, 116), 200)
    w.f('P')
    w.f('PS')
    assert not g.b('daze', 3), 'a boss is dazed'
    print('flame, ember, gleam and snuff')

def hp0(g):
    return g.b('maxhp')

def gestures(w):
    """The hero sinks on landing and rises, raises dust, goes dim when hurt and never blinks."""
    g = w.g
    [w.f('') for _ in range(20)]
    h = sym['hero']
    put = lambda: g.m[h + 12 + 7] | 64
    w.f('Q')
    [w.f('Q') for _ in range(4)]
    while g.b('air'):
        w.f('Q')
    assert g.b('squat') == 5 and put() == 126 and g.b(
        'ghost0') == 11, 'no weight in the landing'
    [w.f('') for _ in range(12)]
    assert not g.b('squat') and put() != 254 and not g.b('ghost0'), 'it does not rise'
    g.put('gun', 13)
    g.put('squat', 6)
    w.f('')
    assert g.b('squat') == 5
    [w.f('') for _ in range(20)]
    inks = []
    g.put('safe', 60)
    for _ in range(70):
        w.f('')
        inks.append(g.b('hero', 11))
        assert g.b('hero', 1) != 255
    assert inks == [0x42] * 12 + [7] * 47 + [0x47] * 11, inks
    g.put('fanfare', 180)
    w.f('')
    assert g.b('hero', 1) == sym['S_AIMU']
    print('gestures')

def air(w):
    """Hot air climbs in the colours and never touches who stands in it; the sail has its own picture."""
    g = w.g
    [w.f('') for _ in range(20)]
    cells = [(r, c) for r in range(3, 18) for c in range(20, 24)]
    for r, c in cells:
        g.m[sym['CELL'] + r * 32 + c] = 5
        g.m[sym['ABASE'] + r * 32 + c] = g.m[0x5800 + r * 32 + c] = 0x45
    g.put('warm', 0)
    g.put('hero', 40, 3)
    w.f('')
    w.f('')
    w.f('')
    w.f('')
    assert g.b('warm') == 2
    rows = []
    for i in range(96):
        w.f('')
        dim = [g.m[0x5800 + r * 32 + 21] == 5 for r in range(3, 18)]
        assert all(g.m[0x5800 + r * 32 + c] & ~64 == 5 for r, c in cells)
        rows.append([r + 3 for r, d in enumerate(dim) if d])
    assert all(1 <= len(r) <= 3 for r in rows), rows
    top = [min(r) for r in rows]
    assert sum(b < a for a, b in zip(top, top[1:])) >= 18, top
    assert max(
        sum(not a and b for a, b in zip(q, q[1:]))
        for q in ([r in s for s in rows] for r in range(3, 18))) <= 3
    g.put('powers', 16)
    g.put('hero', 160, 3)
    w.f('')
    [w.f('Q') for _ in range(50)]
    assert g.b('air') and g.b('hero', 1) == sym['S_SAIL']
    w.f('')
    assert g.b('hero', 1) != sym['S_SAIL']
    print('hot air rises')

def chart(w):
    """The map shows the rooms seen and the doors not tried, and folds away."""
    import world
    g = w.g
    [w.f('') for _ in range(210)]
    ink = lambda o: g.m[0x5800 + o]
    W, H = sym['BOXW'], sym['BOXH']
    mid = H // 2 * 32
    for n in range(len(world.rooms)):
        if n % 2 == 0: g.put('marks', g.b('marks', n >> 3) | 1 << (n & 7), n >> 3)
    g.put('powers', 2)
    old = g.scr()[:5632]
    g.keys('E')
    g.to('map')
    g.keys('')
    g.to('map.draw')
    g.to('map.draw')
    for n in range(len(world.rooms)):
        at = sym['plan'] + 3 * n
        o = g.m[at] + 256 * g.m[at + 1] - 0x5800
        seen = g.b('marks', n >> 3) >> (n & 7) & 1
        assert (ink(o) != 0) == bool(seen), ('window', n)
        for side, k in enumerate((W // 2 - 32, H * 32 + W // 2, mid - 1, mid + W)):
            if g.m[at + 2] >> side & 1 and seen:
                q = world.near[n][side]
                assert ink(o + k) == (7 if g.b('marks', q >> 3) >>
                                      (q & 7) & 1 else 0x46), ('door', n, side)
    row = [ink(21 * 32 + x) for x in range(32)]
    assert row[12] == 0x46 and not row[1] and not row[22], 'the powers'
    o = g.m[sym['plan']] + 256 * g.m[sym['plan'] + 1] - 0x5800
    assert len({(g.to('map.draw'), ink(o))[1]
                for _ in range(96)}) == 2, 'the hero is not shown'
    g.keys('P')
    g.to('map.close')
    g.keys('')
    g.to('main')
    w.f('')
    w.f('')
    assert sum(a != b for a, b in zip(old, g.scr())) < 200
    print('the map folds away')

def shapes(w):
    """Every sprite, at each shift and both ways, is drawn as actors.py has it."""
    import numpy as np
    from actors import A, WATCH, TURN
    g = w.g
    w.f('')
    h = sym['hero']
    buf = sym['BUF']
    n = 0
    for k, (v, m) in (A | WATCH).items():
        for left in (0, 1):
            s = sym_of('S_' + k.upper() + '_L' * left)
            if s is None: continue
            H = v.shape[0]
            V, M = (v[:, ::-1], m[:, ::-1]) if left else (v, m)
            for x in (0, 98, 100, 102, 104):
                if x & 7 and k in ('wing', 'ember', 'haste', 'tank', 'cape', 'snuff', 'salt',
                                   'spin0', 'spin1', 'dust0', 'dust1', 'dust2', 'sing', 'urch0',
                                   'urch1', 'bell0', 'bell1'):
                    continue
                if k in TURN:  # the left is the right in a mirror, steps and all
                    V, M = TURN[k]((-x if left else x) >> 1 & 3)
                    if left: V, M = V[:, ::-1], M[:, ::-1]
                got = []
                for back in (0, 255):
                    for i in range(32 * (H + 2)):
                        g.m[buf + 32 * 39 + i] = back
                    g.m[h + 1] = s
                    g.m[h + 3] = x
                    g.m[h + 5] = 40
                    g.r[8] = h >> 8
                    g.r[9] = h & 255
                    g.call('draw')
                    got.append(
                        np.unpackbits(
                            np.array([g.m[buf + 32 * 39 + i]
                                      for i in range(32 * (H + 2))], 'u1')).reshape(H +
                                                                                    2, 256) > 0)
                a, b = got
                small = H == 9
                o, W = (8, 8) if small else (0, 24)
                q = slice(x, x + W)
                want = np.zeros((H + 2, 256), bool)
                want[1:-1, q] = V[:, o:o + W]
                assert (a == want).all(), (k, left, x, 'pixels')
                assert not (b & ~want)[1:-1, q][M[:, o:o + W]].any() and b[0].all(
                ) and b[-1].all() and b[:, :max(0, x - 8)].all() and b[:, x + W + 8:].all(), (
                    k, left, x, 'mask')
                n += 1
    for k, (v, m) in A.items():  # on bent knees it loses the rows under the fold
        if v.shape[0] != 28: continue
        for left in (0, 1):
            for x in (98, 100, 102, 104):
                for low in (1, 3, 5):
                    for i in range(32 * 30):
                        g.m[buf + 32 * 39 + i] = 0
                    g.put('squat', low)
                    g.m[h + 1] = sym_of('S_' + k.upper() + '_L' * left)
                    g.m[h + 3] = x
                    g.m[h + 5] = 40
                    g.r[8] = h >> 8
                    g.r[9] = h & 255
                    g.call('draw')
                    a = np.unpackbits(
                        np.array([g.m[buf + 32 * 40 + i] for i in range(32 * 28)],
                                 'u1')).reshape(28, 256) > 0
                    V = v[:, ::-1] if left else v
                    want = np.zeros((28, 256), bool)
                    want[low:21 + low, x:x + 24] = V[:21]
                    want[21 + low:, x:x + 24] = V[21 + low:]
                    assert (a == want).all(), (k, left, x, low, 'knees')
    g.put('squat', 0)
    print(n, 'shapes drawn as they are')
    for wide in (2, 4):  # a box goes to its own place on the screen, and nowhere else
        for col in (0, 7, 32 - wide):
            for top in (0, 37, 100, 192 - 28):
                for i in range(6912):
                    g.m[16384 + i] = 0
                for i in range(6144):
                    g.m[buf + i] = 255
                g.r[6] = top
                g.r[7] = col
                g.r[3] = wide
                g.call('blit', 28)
                want = [0] * 6912
                for y in range(top, top + 28):
                    for c in range(wide):
                        want[(y & 192) << 5 | (y & 7) << 8 | (y & 56) << 2 | col + c] = 255
                assert [g.m[16384 + i] for i in range(6912)] == want, ('blit', wide, col, top)

def stick(w):
    """One button: a tap shoots and up jumps; fire held first, up and down aim."""
    g = w.g
    g.put('kempston', 1)
    g.p.stick = True
    Y = lambda: g.b('hero', 5)

    def f(k, shot=None):
        """Hold k for a frame; shot is the way of what is fired on it, or None."""
        w.f(k)
        new = [
            f'shot{i}' for i in range(3)
            if g.b(f'shot{i}') in (1, 2) and g.b(f'shot{i}', 10) == 59
        ]
        sg = lambda v: (v > 0) - (v < 0)
        got = (sg(s8(g.b(new[0], 7))), sg(s8(g.b(new[0], 9)))) if new else None
        assert got == shot, (k, got, shot)

    def rest():
        for _ in range(75):
            w.f('')
        g.put('hero', 60, 3)
        w.f('')
        assert g.b('air') == 0

    rest()
    f('*', (1, 0))
    [f('*') for _ in range(3)]
    f('u*')
    f('u*')
    assert g.b('air'), 'a jump is lost'
    rest()
    f('*', (1, 0))
    [f('*') for _ in range(9)]
    f('u*', (0, -1))
    f('u*')
    assert g.b('air') == 0
    f('*')
    f('ru*', (1, -1))
    f('r*')
    f('rd*', (1, 1))
    f('*')
    f('u*')
    [f('u') for _ in range(4)]
    assert g.b('air') == 0, 'a jump nobody asked for'
    f('')
    f('u')
    assert g.b('air'), 'and then none at all'
    rest()
    g.put('powers', 2)
    f('*', (1, 0))
    [f('*') for _ in range(9)]
    f('d*', (1, 1))
    f('d')
    f('d')
    assert g.b('dash') == 0, 'a dash nobody asked for'
    f('')
    f('d')
    assert g.b('dash'), 'no dash'
    rest()
    top = []
    for i in range(40):
        w.f('u*' if 5 < i < 20 else 'u')
        top.append(Y())
    assert 46 <= 116 - min(top) <= 50, ('a shot cuts the jump', 116 - min(top))
    rest()
    g.put('powers', 4)
    w.f('d')
    w.f('d*')
    assert g.b('shot2') == 4 and g.b('pad') & 16
    for _ in range(20):
        w.f('*')
    assert g.b('charge') == 40 and g.b('pad') & 16
    w.f('')
    assert not g.b('pad') and g.b('shot2') == 2
    print('one button is enough')

def code(w):
    """What the pause shows, typed on another day, is the same game."""
    import random, world
    r = random.Random(4)
    w.g.call('setbank', sym['B_FAR'])
    abc = ''.join(chr(w.g.m[sym['abc'] + i]) for i in range(32))
    W = lambda n, v: [w.g.put(n, x, i) for i, x in enumerate(v)]
    state = lambda g: [g.b('marks', i)
                       for i in range(8)] + [g.b(n) for n in ('powers', 'maxhp', 'camp')]
    text = lambda g: ''.join(chr(g.m[sym['TEXT'] + i]) for i in range(24))

    def press(g, c):
        g.p.typed = c
        g.to('key')
        g.to('recall.down')
        g.to('key')
        g.p.typed = None

    def type_(g, s, good=True):
        for i, c in enumerate(s):
            g.p.typed = c
            last = good and i == len(s) - 1
            g.to('main' if last else 'recall.show')
            g.p.typed = None
            if not last: g.to('recall.down')

    for t in range(5):
        g = w.g
        was = [r.randrange(256) for _ in range(8)] + [
            r.randrange(8), 5 + 2 * r.randrange(6),
            r.choice((0, 1, 7, len(world.rooms)))
        ]
        W('marks', was[:8])
        [g.put(n, v) for n, v in zip(('powers', 'maxhp', 'camp'), was[8:])]
        g.call('setbank', sym['B_FAR'])
        g.call('encode')
        s = text(g).replace(' ', '')
        assert len(s) == 20 and set(s) <= set(abc), s
        w.g = g = Game(False)
        g.to('title')
        g.to('title')
        g.p.typed = 'C'
        g.to('recall')
        g.p.typed = None
        g.to('recall.down')
        k = r.randrange(20)
        bad = s[:k] + r.choice([c for c in abc if c != s[k]]) + s[k + 1:]
        type_(g, bad, False)
        assert g.m[0x5800 + 22 * 32 + 4] == 0x42, 'a wrong letter passes'
        type_(g, '0' * (20 - k), False)
        assert text(g).replace(' ', '') == s[:k] + '.' * (20 - k), text(g)
        type_(g, s[k:])
        g.keys('')
        now = state(g)
        n = g.b('where')
        was[n >> 3] |= 1 << (n & 7)
        assert now == was and g.b('hp') == was[9] and n == max(was[10] - 1, 0), (s, was, now)
    at = sym['THINGS']
    g.put('where', 0)
    g.put('camp', 1)
    g.put('campx', 0)
    for i, v in enumerate((9, 40, 128, 255)):
        g.m[at + i] = v
    g.call('things')
    g.call('setbank', sym['B_FAR'])
    g.call('stand')
    [w.f('') for _ in range(12)]
    assert g.pos == (0, 32, 116) and g.b('air') == 0, g.pos
    print('a code brings it back:', s)

def dusk(w):
    """When the hero falls the dark closes in, and only the hero is left."""
    g = w.g
    w.god = False
    w.f('')
    g.put('hp', 0)
    g.put('over', 2)
    g.put('wait', 100)
    was = 705
    while g.b('wait') > 1:
        w.f('')
        n = sum(g.m[0x5800 + i] != 0 for i in range(704))
        assert n <= was + 15, (n, was)
        was = min(n, was)
    x, y = g.b('hero', 3) // 8 + 1, (g.b('hero', 5) + 14) // 8
    far = [i for i in range(704) if g.m[0x5800 + i] and abs(i % 32 - x) + abs(i // 32 - y) > 5]
    assert was < 60 and not far, (was, far)
    print('the dark closes, and leaves', was, 'cells')

def morning(w):
    """The rooms seen light up, go out one by one, and the day comes."""
    g = w.g
    g.keys('')
    g.to('morning')
    seen = sum(g.b('marks', n >> 3) >> (n & 7) & 1 for n in range(len(world.rooms)))
    left = []
    lit = lambda: sum(0 < g.m[0x5800 + int(i)] < 0x46 for i in SEATS)
    for i in range(2 * len(world.rooms)):
        g.to('morning.next')
        left.append(lit())
    assert max(left) == seen and left[-1] == 0 and left[len(left) // 2 - 1] == seen, (seen,
                                                                                      left)
    g.to('morning.key')
    at = [g.m[0x5800 + i] for i in range(768)]
    assert min(at) > 7, 'some night is left'
    print('morning came to', seen, 'rooms')

SEATS = [int(v) - 0x5800 for v in re.findall(r'^ dw (\d+)', open('map.inc').read(), re.M)]

def pictures(w):
    """Every room on the machine is the room that was painted."""
    import numpy as np
    g = w.g
    z = np.load('rooms.npz')
    g.put('named', 0)
    for n in range(len(z.files) // 2):
        g.put('where', n)
        for i in range(8):
            g.put('marks', 0, i)
        g.call('enter')
        m = g.m
        at = np.array([m[sym['ABASE'] + i] for i in range(704)]).reshape(22, 32)
        px = np.unpackbits(np.array([m[sym['BG'] + i] for i in range(5632)],
                                    'u1')).reshape(176, 256)
        want = np.where(
            (np.array([list(r) for r in world.rooms[n][2]]) == '^') & (n in world.blows), 0,
            z[f'a{n}'])
        see = np.ones((22, 32), bool)  # a statue that stands is painted in
        for y, l in enumerate(world.rooms[n][2]):
            for x, c in enumerate(l):
                if c in 'eg':
                    see[y - 2:y + 3, x - 1:x + 3] = 0
                    if world.when.get((n, c), '!')[0] == '!':
                        assert px[y * 8 - 12:y * 8 + 16, x * 8 - 8:x * 8 + 16].sum() > 100 and (
                            at[y - 2:y + 3, x - 1:x + 3]
                            == 5).sum() >= 9 and not g.b('foe0') in (13, ), ('no statue', n)
        assert (px == z[f'b{n}'])[np.kron(see, np.ones((8, 8))) > 0].all() and (
            at == want)[see].all(), ('not as painted', n, int((px != z[f'b{n}']).sum()))
    print('every room is as painted')

def faults(w):
    """What fuzz.py once found, so that it does not come back."""
    from fuzz import look, screen, body
    g = w.g
    g.visit(room('THE LANTERN'), 222, 60)  # dust in the last column scarred the wall
    for i in range(120):
        w.f('Q' if 30 < i < 50 else '')
        look(g)
    # a shot on the run left her a frame behind
    g.visit(room('THE LANTERN'), 60, 116)
    [w.f('P') for _ in range(20)]
    for i in range(60):
        g.keys('P_' if i % 8 == 0 else 'P')
        g.to('main.go')
        g.to('think')
        screen(g)
        g.to('main')
    # through the hatch, and it stayed shut
    g.put('marks', 0, sym['M_HATCH'] >> 3)
    g.visit(room('THE ROPE'), 190, 40)
    g.put('hero', 2, 5)
    g.put('hero', 0xFB, 9)
    w.f('')
    assert g.b('where') == room('WEIGHT LANDING') and g.mark(
        'hatch'), 'the hatch does not open from below'
    g.visit(room('THE GATE'), 60, 116)
    [w.f('') for _ in range(5)]
    g.put('stun', 9)
    g.put('pace', 64)
    g.put('over', 2)
    g.put('wait', 0)
    for v, n in zip((room('THE GATE') + 1, 60, 116), ('camp', 'campx', 'campy')):
        g.put(n, v)
    [w.f('') for _ in range(20)]
    assert g.pos == (room('THE GATE'), 60, 116), ('she wakes and slides', g.pos)
    # one corner was safe
    g.visit(room('THE LENS'), 224, 116)
    w.god = False
    g.put('maxhp', 15)
    g.put('hp', 15)
    n = 0
    while not g.mark('falena'):
        w.f('' if g.b('hero', 3) > 221 or g.b('air') else 'P')
        n += 1
        assert n < 4000
    assert g.b('hp') < 12, ('she can sleep in the corner', g.b('hp'))
    w.god = True
    # a green stain for a frame at every door
    g.visit(room('THE CLIFF'), 48, 116)
    g.to('main.go')
    g.to('think')
    screen(g)
    g.to('main')
    g.visit(room('SALT TREE'), 184, 37)  # a lip of rock thinner than her steps let her in
    for i in range(20):
        w.f('P')
        body(g)
    # an ember over the top of the room fell on the stack
    g.visit(room('WICKWORKS'), 60, 116)
    o = sym['shot2']
    for a, v in ((0, 2), (3, 146), (4, 0), (5, 1), (6, 0), (7, 3), (8, 0), (9, 1), (10, 60)):
        g.m[o + a] = v
    for i in range(20):
        w.f('')
        assert not g.m[o] or g.m[o + 5] < 176, ('an ember outside', g.m[o + 3], g.m[o + 5])
    print('old faults stay away')

IDS = {n: int(v) for n, v in re.findall(r'^(S_\S+) EQU (\d+)', open('data.inc').read(), re.M)}

def sym_of(n):
    return IDS.get(n)

def new(armed=True):
    g = Game(False)
    g.start()
    # the lamp is lit already
    if armed:
        n = sym['SHOT']
        g.put('marks', g.b('marks', n >> 3) | 1 << (n & 7), n >> 3)
    return Walker(g)

def part(k):
    w = new(k != 'play')
    g = w.g
    if k == 'death':
        w.side('E', 'cliff')
        death(w)
    elif k == 'aims':
        aims(w)
    elif k == 'tunes':
        weight(w)
        pulse(w)
        tunes(w)
    elif k == 'light':
        light(w)
    elif k == 'feel':
        from feel import feel
        feel(w)
    elif k == 'edges':
        edges(w)
    elif k == 'marks':
        marks(w)
    elif k == 'pictures':
        pictures(w)
    elif k == 'lamps':
        lamps(w)
    elif k == 'beings':
        beings(w)
    elif k == 'chart':
        chart(w)
    elif k == 'rides':
        rides(w)
    elif k == 'gestures':
        gestures(w)
    elif k == 'air':
        air(w)
    elif k == 'heart':
        heart(w)
    elif k == 'shade':
        shade(w)
    elif k == 'gifts':
        gifts(w)
    elif k == 'keepers':
        keepers(w)
    elif k == 'walls':
        walls(w)
    elif k == 'hollow':
        hollow(w)
    elif k == 'night':
        night(w)
    elif k == 'shapes':
        shapes(w)
    elif k == 'stick':
        stick(w)
    elif k == 'code':
        code(w)
    elif k == 'dusk':
        w.side('E', 'leave the crash')
        dusk(w)
    elif k == 'arms':
        arms(w)
    elif k == 'faults':
        faults(w)
    else:
        journey(w)
        assert g.b('over') == 1
        morning(w)
        w.f('_')
        [w.f('') for _ in range(5)]
        assert g.pos[0] == 0 and g.b('powers') == 0
        print('finished, and started again;', w.late, 'late frames of', w.n)

if __name__ == '__main__':
    from multiprocessing import Pool
    Game()
    with Pool(4) as p:
        p.map(part, ('play', 'death', 'aims', 'tunes', 'light', 'feel', 'edges', 'marks',
                     'lamps', 'pictures', 'beings', 'chart', 'shapes', 'dusk', 'stick', 'code',
                     'rides', 'arms', 'gestures', 'air', 'gifts', 'shade', 'heart', 'keepers',
                     'walls', 'hollow', 'night', 'faults'), 1)
    print('ok')
