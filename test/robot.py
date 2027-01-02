# A robot that plays on the real tape: it plans each leg with a copy of the physics.
from collections import deque
from game import *

GRAV, FALL, LEAP = 0x40, 0x60, -0x500
KICK, FAST, RUN, STEER, STOP, DRIFT = 32, 64, 8, 12, 16, 8
HOVER = 0x40
TALL = world.TALL
FLOOR, LIFT = 144 - TALL, 128 - TALL  # her Y on most floors, and on the counterweight
MID = TALL // 2
RIBS = range(sym['SIDE'], TALL, sym['RIB'])  # where a wall meets her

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
            if s.at(bx, fy) == 2 and (not air or ((was + TALL - 1) ^ fy) & 0xF8): return True
        return False

    def step(s, x, y, d):
        if any(s.hard(x + 2 * d + (16 if d > 0 else 7), y + k) for k in RIBS):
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
            t = ((y + TALL - 1) & 0xF8) - TALL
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
                                           or not s.floor(x, y + TALL + (vy >> 8) * 3, air, was)):
                air = 2
                vy = LEAP
                want = edge = 0
        if air == 0 and not s.floor(x, y + TALL, air, was):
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
                        s.floor(x, y + TALL + d, air, was)
                        for d in range(8,
                                       max((vy >> 8) * want, 1) + 8, 8)):
                    pass
                elif s.at(x + 12, y + TALL - 1) == 5:
                    vy = max(vy - 0xC0, -0x200)
                    if -0x100 <= vy < -HOVER and s.at(x + 12, y + TALL - 9) != 5: vy = -HOVER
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
                if s.floor(x, (yy >> 8) + TALL, air, was):
                    yy = ((((yy >> 8) + TALL) & 0xF8) - TALL) << 8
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
                        if st[1] >> 8 >= 176 - TALL or st[0] == 0 or st[0] >= 230 or (st[1] >> 8 < 30 - TALL
                                                                               and st[2] < 0):
                            break
                    out = st[1] >> 8 >= 176 - TALL or st[0] == 0 or st[0] >= 230 or (st[1] >> 8 < 30 - TALL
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
           S=lambda t: t[1] >> 8 >= 176 - TALL,
           N=lambda t: t[1] >> 8 < 30 - TALL and t[2] < 0)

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
            while g.b('stun') or (g.b('freeze') or g.b('fest')):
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
                if g.b('stun') or (g.b('freeze') or g.b('fest')): break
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
            if g.b('stun') or (g.b('freeze') or g.b('fest')):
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
        ix, iy = s.g.m[i + 3] + 4, s.g.m[i + 5] + 4
        assert s.g.m[i], 'no item'
        s.go(
            lambda t: abs(t[0] + 12 - ix) < 10 and abs(
                (t[1] >> 8) + MID - iy) < MID + 4 and t[3] == 0, name)
        for _ in range(3):
            s.f('')
        assert s.g.m[i] == 0, ('not taken', s.g.pos)

    def near(s, x, name):
        s.go(lambda t: t[3] == 0 and abs(t[0] - x) < 3 and t[1] >> 8 == FLOOR, name)

def room(name):
    return world.names.index(name)

IDS = {n: int(v) for n, v in re.findall(r'^(S_\S+) EQU (\d+)', open('data.inc').read(), re.M)}

def new(armed=True):
    g = Game(False)
    g.start()
    # the lamp is lit already
    if armed:
        n = sym['SHOT']
        g.put('marks', g.b('marks', n >> 3) | 1 << (n & 7), n >> 3)
    return Walker(g)

def yard(w):
    """The first room as a yard, flat but for one ledge: what she can do is tried there."""
    g = w.g
    for y in range(2, 18):
        for x in range(2, 30):
            g.m[sym['CELL'] + y * 32 + x] = 2 if y == 14 and 20 <= x < 25 else 0
    while g.b('air') or g.b('hero', 5) != FLOOR:
        w.f('')
