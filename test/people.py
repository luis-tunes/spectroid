# Plays the game as people do, late and with slips, and counts what it costs them.
#   make people               three kinds of player, four games each, a stretch at a time
#   make people A="40 new salt"   forty games of one kind, one stretch
# A player sees the foes as they were some frames ago, follows a way through the room
# with the hero's own physics, and leaves it when what was seen would touch the hero.
import sys, random
from collections import Counter, deque
from multiprocessing import Pool
import world
import journey
from robot import Plan, s16, sym, TALL, FLOOR, LIFT, MID
from game import Game
# frames late, slips a hundred choices, how far ahead, detours a room, pulses between shots
# best is a machine: what hurts it nobody can avoid
KIND = dict(new=(20, 22, 24, 2, 16),
            fair=(14, 10, 36, 1, 12),
            good=(9, 3, 48, 0, 8),
            best=(1, 0, 48, 0, 8))
HARM = {7, 15, 16, 17, 20, 21, 22, 24, 25, 26}
SHOOT = {7, 15, 17, 19, 21, 24, 25}
room = world.names.index
GOALS = [('lamp', 'THE LANTERN'), ('house', "KEEPER'S HOUSE"), ('ember', 'HOURGLASS'),
         ('crust', 'GREAT COG'), ('wick', 'WICKWORKS'), ('falena', 'THE LENS'),
         ('fled', 'THE FALL'), ('salt', 'THE GALLERY'), ('sail', 'TWO HANDS'),
         ('choir', 'THE BELL'), ('furnace', 'THE FURNACE'), ('gleam', 'GLASSWORKS'),
         ('hatch', 'THE ROPE'), ('snuff', 'THE NEST'), ('falena2', 'THE LENS'),
         ('first', 'NADIR'), ('t19', 'THE SKULL'), ('t25', 'THE RIBS'), ('t26', 'OIL CISTERN')]
# a stretch: its goals, the lamp to come back to, where it begins, the powers held
ZONES = dict(watch=(0, 6, None, None, 0),
             flee=(6, 7, ('WICKWORKS', 206), ('THE LENS', 200, FLOOR), 4),
             salt=(7, 10, ('WICKWORKS', 206), ('THE FALL', 170, 8), 4),
             press=(10, 12, ('SALT CHIMNEY', 188), ('SALT CHIMNEY', 188, 100), 20),
             pitch=(12, 14, ('SALT CHIMNEY', 188), ('THE FALL', 200, 100), 22),
             moth=(14, 15, ('NO FLOOR', 156), ('THE NEST', 176, 90), 30),
             nadir=(15, 16, ('NO FLOOR', 156), ('THE LENS', 40, FLOOR), 30),
             vials=(16, 19, ('SALT CHIMNEY', 188), ('SALT CHIMNEY', 188, 100), 30))
GIFT = dict(ember=4, sail=16, gleam=2, snuff=8)
LIMIT = 30000
GLASS = {('THE RIBS', 'E'), ('THE BELL', 'W'), ('THE FALL', 'E'), ('GLASSWORKS', 'W'), ('HOURGLASS', 'E'), ('PITCH DARK', 'W')}

class Stop(Exception):
    pass

class Player:
    def __init__(s, seed, kind, zone='watch'):
        s.late, s.slip, s.far, s.detours, s.pulse = KIND[kind]
        s.rnd = random.Random(seed)
        g = s.g = Game(False)
        g.start()
        s.n = 0
        s.seen = deque(maxlen=s.late + 9)
        s.hurt = Counter()
        s.cause = Counter()
        s.died = Counter()
        s.time = Counter()
        s.first = {}
        s.low = {}
        s.been = set()
        s.up = 0
        s.high = s.under = s.after = False
        a, b, lamp, start, p = ZONES[zone]
        s.goals = GOALS[a:b]
        if start:
            for m, _ in GOALS[:a]:
                if m not in GIFT or m == 'snuff':
                    n = sym['M_' + m.upper()]
                    g.put('marks',
                          g.b('marks', n >> 3) | 1 << (n & 7), n >> 3)
            g.put('powers', p)
            g.put('camp', room(lamp[0]) + 1)
            g.put('campx', lamp[1])
            g.put('campy', FLOOR)
            g.visit(room(start[0]), *start[1:])
            if zone == 'flee': g.put('hp', 3)  # what Falena leaves
            s.first[g.b('where')] = (0, g.b('hp'))

    def f(s, k=''):
        """A frame. What is seen, who is hurt, and where."""
        g = s.g
        r = g.b('where')
        h = g.b('hp')
        g.frame(k)
        s.n += 1
        s.time[r] += 1
        if g.b('hp') < h and g.b('where') == r:
            s.hurt[r] += h - g.b('hp')
            s.cause[r, 'dive' if r == room('THE LENS') and g.b('foe0', 10) else 'dust' if r ==
                    room('THE LENS') else 'stone' if g.b('flee') == 1 else s.near()] += 1
        s.low[r] = min(s.low.get(r, 99), g.b('hp'))
        if g.b('where') != r: s.seen.clear()
        s.first.setdefault(g.b('where'), (s.n, g.b('hp')))
        s.seen.append(s.look())
        if g.b('over') == 2:
            # and learns a little
            s.died[r] += 1
            s.cause[r, 'clock' if g.b('hp') else 'life'] += 1
            s.late = max(8, s.late - 2)
            while g.b('over'):
                g.frame('')
                s.n += 1
            s.seen.clear()
        if s.n > LIMIT: raise Stop

    def near(s):
        """The kind of what stands closest."""
        g = s.g
        return min(
            (abs(g.b(o, 3) - g.b('hero', 3)) + abs(g.b(o, 5) - g.b('hero', 5) - 7), g.b(o))
            for o in ('foe0', 'foe1', 'foe2', 'foe3') if g.b(o))[1] if g.b('foe0') else 'orb'

    def look(s):
        m = s.g.m
        L = []
        for i in range(4):
            a = sym['foe0'] + i * sym['OBJ']
            k = m[a]
            if m[a + 1] == 255: continue  # it is not to be seen
            if k == 22: L.append((i, k, m[a + 3] + 4, m[a + 5] + 4, 8, 15))
            elif k in HARM and (k != 15 or m[a + 11] & 64):
                L.append((i, k, m[a + 3] + 12, m[a + 5] + (TALL - 8 if k == 15 else 8), 12, 18))
            elif k in SHOOT and k != 15:
                L.append((i, k, m[a + 3] + 12, m[a + 5] + 14, -9, 0))
        if s.g.b('flee') == 1:  # stones: red first, then they fall
            B = s.g.z.memory.banks[sym['B_EVENTS']]
            a = sym['stones'] - 0xC000
            for i in range(4):
                t, cx, cy, w, c, down = B[a:a + 6]
                a += 8
                if t and c != 2:
                    L.append((20 + i, 40 + (0 if down else t), (cx * 8 + w * 4), cy * 8 + 4,
                              w * 4 + 6, 18))
        for i in range(3):
            a = sym['orb0'] + i * sym['OBJ']
            if m[a] == 1: L.append((9 + i, 0, m[a + 3] + 4, m[a + 5] + 4, 8, 14))
        return L

    def state(s):
        g = s.g
        h = sym['hero']
        w = lambda a: g.m[a] + 256 * g.m[a + 1]
        b = lambda v: v - 256 if v & 128 else v
        return g.m[h + 3], w(h + 4), s16(w(h + 8)), g.b('air'), g.b('wasy'), b(g.b('pace')), b(
            g.b('part')), g.b('want'), g.b('edge')

    def foes(s):
        """Where they seem to be, and where they seem to go."""
        if len(s.seen) <= s.late: return []
        old = s.seen[-s.late - 1]
        was = {o[0]: o
               for o in s.seen[max(0,
                                   len(s.seen) - s.late - 9)]}
        L = []
        for i, k, x, y, w, h in old:
            if k >= 40:
                L.append((x, y, 0, 3, w, h, k - 40))
                continue
            if k == 25:
                L.append((x, y, 0, 0, w + 2, h + 2, -1))
                continue  # it comes to her
            p = was.get(i)
            n = 8 if p else 1
            L.append(
                (x, y, (x - p[2]) / n if p else 0, (y - p[3]) / n if p else 0, w + 2, h + 2, 0))
        return L

    def safe(s, p, st, keys, foes):
        """Frames until these keys lead into a foe."""
        old = 0
        x, y = st[0] + 12, (st[1] >> 8) + MID
        to = lambda v, w, n: v + max(-n, min(n, w - v))
        hunt = [(to(f[0], x, s.late), to(f[1], y, s.late), *f[4:6]) for f in foes if f[6] < 0]
        foes = [f for f in foes if f[6] >= 0]
        for t, (d, j) in enumerate(keys):
            st = p.tick(st, d, j, j and not old)
            old = j
            x, y = st[0] + 12, (st[1] >> 8) + MID
            a = t + s.late
            hunt = [(to(fx, x, 1), to(fy, y, 1), w, h) for fx, fy, w, h in hunt]
            if any(abs(x - fx) < w and abs(y - fy) < h for fx, fy, w, h in hunt): return t
            for fx, fy, vx, vy, w, h, rest in foes:
                if abs(x - fx - vx * a) < w and abs(y - fy - vy * max(a - rest, 0)) < h:
                    return t
            if st[0] == 0 or st[0] >= 230 or st[1] >> 8 >= 176 - TALL: break
        return 99

    def keys(s, d, j):
        return {1: 'P', -1: 'O', 0: ''}[d] + ('Q' if j else '')

    def go(s, goal, tries=20):
        """To where goal says, or out of the room."""
        g = s.g
        r = g.b('where')
        D = sum(s.died.values())
        path = []
        while g.b('where') == r and sum(s.died.values()) == D:
            if g.b('stun') or g.b('freeze') or g.b('fest'):
                s.f('')
                path = []
                continue
            if g.b('dark'):
                s.f('')
                s.f('_')
                path = []
                continue  # blown out
            st = s.state()
            if goal(st): return True
            if not path:
                p = Plan(g)
                q = p.find(st, goal, 60000)
                if q is None:
                    s.stay(12)
                    tries -= 1
                    if tries < 1: return False
                    continue
                path = [(d, j) for d, j, n in q for _ in range(n)]
            flame = [(o, g.b(o, 3) + 4) for o in ('foe0', 'foe1', 'foe2', 'foe3') if g.b(o) == 27]
            if flame and g.b('hp') < g.b('maxhp') and not s.after:                    # a flame she can use
                (o, x), s.after = flame[0], True
                s.go(lambda t: g.b(o) != 27 or t[3] == 0 and abs(t[0] + 12 - x) < 12, tries=1)
                s.after = False
                path = []
                continue
            foes = s.foes()
            slip = s.rnd.randrange(100) < s.slip
            if slip and s.rnd.random() < .5:
                [s.f('') for _ in range(s.rnd.randrange(4, 24))]
                path = []
                continue
            if foes and not slip:
                if s.shoot():
                    path = []
                    continue
                ahead = path[:s.far]
                ahead += [(0, 0)] * (s.far - len(ahead))
                t = s.safe(p, st, ahead, foes)
                if t < 99:
                    best = max(
                        ((s.safe(p, st, ([(d, 1)] * 24 +
                                         [(d, 0)] * s.far)[:s.far] if j else [(d, 0)] * s.far,
                                 foes), d == path[0][0], j, s.rnd.random(), d)
                         for d in (path[0][0] or 1, -(path[0][0] or 1), 0) for j in (0, 1)))
                    if best[0] > t:
                        d, j = best[4], best[2]
                        for i in range(26 if j else 8):
                            s.f(s.keys(d, j and i < 24))
                            if g.b('where') != r or g.b('stun'): break
                        path = []
                        continue
            old = 0
            for d, j in path[:8]:
                s.f(s.keys(d, j))
                st = p.tick(st, d, j, j and not old)
                old = j
                if g.b('where') != r or g.b('stun') or g.b('freeze') or g.b('fest'):
                    path = []
                    break
            else:
                path = path[8:] if st[:2] == s.state()[:2] and not (
                    g.b('flee') == 1 and not st[3]) else []  # the room changes
            if path == [] and g.b('where') == r and not g.b('stun') and goal(s.state()):
                return True
        return g.b('where') != r

    def shoot(s):
        """At what is level, near enough, and can be broken or turned."""
        g = s.g
        x, y = g.b('hero', 3) + 12, g.b('hero', 5) + MID
        if not g.mark('lamp') or len(s.seen) <= s.late or g.b('air'): return False
        L = [(abs(o[2] - x), o[2], o[1], up) for o in s.seen[-s.late - 1] for up in (0, 1)
             if o[1] in SHOOT and abs(o[3] - y + up * abs(o[2] - x)) < 14
             and abs(o[2] - x) < 110 and (not up or o[1] == 25)]
        if not L:
            # it comes: wait for it
            if any(o[1] == 25 and 34 < abs(o[2] - x) + abs(o[3] - y) < 130
                   for o in s.seen[-s.late - 1]):
                [s.f('') for _ in range(4)]
                return True
            return False
        dist, fx, k, up = min(L)
        if dist < 34 or k == 17 and s.rnd.random() < .6: return False
        d = 'P' if fx > x else 'O'
        if (g.b('face') == 1) != (d == 'P'): s.f(d)
        s.f('_' + up * (d + 'W'))
        [s.f('') for _ in range(s.pulse)]
        return True

    def stay(s, n, until=lambda: False):
        """Wait with open eyes, and get out of the way."""
        g = s.g
        r = g.b('where')
        D = sum(s.died.values())
        while n > 0 and g.b('where') == r and not until() and D == sum(s.died.values()):
            foes = s.foes()
            d = j = 0
            if foes and not g.b('stun') and s.rnd.randrange(100) >= s.slip:
                p = Plan(g)
                st = s.state()
                t, _, j, _, d = max(
                    (s.safe(p, st, ([(d, 1)] * 24 +
                                    [(d, 0)] * s.far)[:s.far] if j else [(d, 0)] * s.far, foes),
                     not d and not j, j, s.rnd.random(), d) for d in (0, 1, -1) for j in (0, 1))
            for i in range(26 if j else 8):
                if g.b('where') == r:
                    s.f(s.keys(d, j and i < 24))
                    n -= 1

    def side(s, w):
        return s.go({
            'E': lambda t: t[0] >= 230, 'W': lambda t: t[0] == 0, 'S':
            lambda t: t[1] >> 8 >= 176 - TALL, 'N': lambda t: t[1] >> 8 < 30 - TALL and t[2] < 0
        }[w])

    def spot(s):
        """Somewhere on a floor, to see what is there."""
        a = world.rooms[s.g.b('where')][2]
        L = [(x * 8, y * 8 - TALL) for y in range(5, 19) for x in range(3, 26)
             if all(a[y][x + i] in '=#'
                    for i in range(3)) and all(a[y - k][x + i] not in '=#RLHXp'
                                               for k in (1, 2, 3) for i in range(3))]
        x, y = s.rnd.choice(L)
        s.go(lambda t: t[3] == 0 and abs(t[0] - x) < 5 and abs((t[1] >> 8) - y) < 10, tries=1)

    def done(s, m):
        return s.g.b('powers') & GIFT[m] if m in GIFT else s.g.mark(m)

    def way(s, to):
        """The next door to a room, by the shortest way on the map that is open."""
        a = s.g.b('where')
        shut = {('THE FURNACE', 'N'), ('WEIGHT LANDING', 'S'), ('THE BELL', 'N')}
        shut |= {
            d
            for d, m in ((('GREAT COG', 'S'), 'crust'), (('WICKWORKS', 'W'), 'falena'),
                         (("KEEPER'S HOUSE", 'S'), 'house'), (('THE GALLERY', 'W'), 'salt'),
                         (('THE GALLERY', 'S'), 'sail'), (('THE FALL', 'S'),
                                                          'sail'), (('THE BELL', 'E'), 'choir'),
                         (('SALT CHIMNEY', 'W'), 'choir'), (('SCREW PRESS', 'N'), 'furnace'),
                         (('THE TURBINE', 'N'), 'furnace'), (('THE FALL', 'E'), 'gleam'),
                         (('HOURGLASS', 'E'), 'gleam'), (('GLASSWORKS', 'W'), 'gleam'),
                         (('PITCH DARK', 'W'), 'gleam'), (('WICKWORKS', 'N'), 'sail'),
                         (('THE ROPE', 'N'), 'hatch'), (('COUNTERWEIGHT', 'N'), 'sail'),
                         (('THE FALL', 'N'), 'sail'), (('WEIGHT LANDING', 'D'), 'falena2'),
                         (('NO FLOOR', 'W'), 'snuff'), (('THE NEST', 'W'), 'snuff'), (('THE LENS', 'E'), 'falena2'),
                         (('THE LENS', 'S'), 'falena2'), (('MANY EYES', 'S'), 'snuff'))
            if not s.done(m)
        }
        q = deque([(a, '')])
        seen = {a}
        while q:
            n, w = q.popleft()
            if n == to: return w[0]
            for d, m in [*zip('NSWE', world.near[n]), ('D', world.shaft.get(n))]:
                if m is not None and m not in seen and (world.names[n], d) not in shut:
                    seen.add(m)
                    q.append((m, w + d))
        raise Stop

    def play(s):
        g = s.g
        while True:
            m, n = next(((m, n) for m, n in s.goals if not s.done(m)), (0, 0))
            r = g.b('where')
            if not m: return s
            if r not in s.been:
                s.been.add(r)
                if r not in (room('THE LENS'), room('THE BELL')):
                    [s.spot() for _ in range(s.detours) if g.b('where') == r]
            if g.b('where') != r: continue
            if r != room(n):
                w = s.way(room(n))
                if world.ride(r) & 2 and w in 'SD':
                    if s.go(lambda t: t[3] == 0 and t[1] >> 8 == LIFT and 100 <= t[0] <= 130):
                        for _ in range(40):
                            s.f('D')
                            if g.b('where') != r: break
                        while g.b('ride'):
                            s.f('')
                elif (world.names[r], w) in GLASS:
                    s.dash('OP'[w == 'E'])
                elif (world.names[r], w) == ('NO FLOOR', 'W'):
                    s.shade()
                elif (world.names[r], w) == ('MANY EYES', 'S'):
                    s.shade(60, '')
                else:
                    s.side(w)
            else:
                getattr(s, 'do_' + m)()

    def do_lamp(s):
        s.go(lambda t: s.g.mark('lamp') or t[3] == 0 and 66 <= t[0] <= 82 and t[1] >> 8 == LIFT)
        s.f('')

    def do_house(s):
        r = s.g.b('where')
        s.go(lambda t: t[3] == 0 and abs(t[0] - 86) < 3 and t[1] >> 8 == FLOOR)
        for i in range(40):
            if s.g.b('where') == r: s.f('_' if i == 20 else 'P' if i < 2 else '')
        if s.g.mark('house'): s.stay(90)

    def item(s):
        i = sym['item']
        x, y = s.g.m[i + 3] + 4, s.g.m[i + 5] + 4
        s.go(lambda t: abs(t[0] + 12 - x) < 10 and abs((t[1] >> 8) + MID - y) < MID + 4 and t[3] == 0)
        s.f('')

    def throw(s, x, y=FLOOR, k='P'):
        r = s.g.b('where')
        s.go(lambda t: t[3] == 0 and abs(t[0] - x) < 3 and t[1] >> 8 == y)
        for i in range(4 + 22):
            if s.g.b('stun'): return  # thrown off: again
            if s.g.b('where') == r: s.f(k if i < 2 else 'A' if i > 3 else '')
        s.f('')
        s.stay(60)

    do_ember = do_sail = do_gleam = do_snuff = do_t19 = do_t25 = do_t26 = item

    def level(s, x):
        return s.go(lambda t: t[3] == 0 and abs(t[0] - x) < 4 and t[1] >> 8 == FLOOR)

    def dash(s, k):
        r = s.g.b('where')
        if s.level((214 if r == room('THE RIBS') else 190) if k == 'P' else 26) and s.g.b('where') == r:
            for i in range(60):
                if s.g.b('where') == r and not s.g.b('stun'): s.f(k + 'S' * (i == 2))

    def shade(s, x=40, k='O'):
        r = s.g.b('where')
        n = 0
        if not s.level(x): return
        if not s.g.b('dark'):
            s.f('F')
            s.f('')
        while s.g.b('where') == r and s.g.b('dark') and n < 120:
            s.f(k)
            n += 1
        s.f('F' if s.g.b('dark') else '')

    def do_hatch(s):
        s.go(lambda t: t[3] == 0 and t[1] >> 8 == FLOOR and 182 <= t[0] <= 194)
        for _ in range(60):
            if not s.g.mark('hatch'): s.f('Q')
        s.stay(90)

    def do_salt(s):
        s.throw(72, 56 - TALL, 'O')

    def do_furnace(s):
        s.throw(32)
        s.stay(400, lambda: s.g.mark('furnace'))

    def do_crust(s):
        s.throw(56)

    def do_wick(s):
        s.throw(104)
        s.stay(120, lambda: s.g.mark('wick'))

    def do_falena(s):
        g = s.g
        r = g.b('where')
        past = deque(maxlen=s.late + 1)
        D = sum(s.died.values())
        n = 0
        hold = ''
        while g.b('where') == r and not g.mark('falena') and sum(s.died.values()) == D:
            past.append({
                k: g.b(*k) if isinstance(k, tuple) else g.b(k)
                for k in (('foe0', 10), ('foe0', 3), ('foe0', 7), 'act', 'perch', 'stage',
                          *((o, i) for o in ('orb0', 'orb1', 'orb2') for i in (0, 3)))
            })
            v = past[0]
            x = g.b('hero', 3)
            d = ''
            n += 1
            if n % 8 == 0 and s.rnd.randrange(100) < s.slip:
                hold = s.rnd.choice(('', 'O', 'P'))
                [s.f(hold) for _ in range(s.rnd.randrange(4, 16))]
                continue
            if v['foe0', 10]:
                fx, right = v['foe0', 3], v['foe0', 7] < 128
                fx += (2.5 if right else -2.5) * s.late
                d = 'Q' if g.b('air') or 74 < x < 158 and 0 < (x - fx if right else fx -
                                                               x) < 46 else ''
            else:
                for o in ('orb0', 'orb1', 'orb2'):
                    if v[o, 0] and abs(v[o, 3] + 4 - x - 12) < 18:
                        d = 'P' if (v[o, 3] + 4 < x + 12 and x < 206) or x < 20 else 'O'
                if not d and v['act'] & 2:
                    d = 'O' if x > 10 and v[
                        'perch'] == 2 else 'P' if x < 206 and v['perch'] != 2 else ''
                elif not d and v['stage'] == 0:
                    dx = (36 if v['perch'] == 2 else 196) - x
                    d = (
                        'W_' if n %
                        (s.pulse * 3) == 0 else 'W') if abs(dx) < 12 else 'P' if dx > 0 else 'O'
                # not back under it
                if d in ('P', 'O') and any(
                        v[o, 0] and 0 < (v[o, 3] + 4 - x - 12) *
                    (1 if d == 'P' else -1) < 40 and abs(v[o, 3] + 4 - x - 12) >= 18
                        for o in ('orb0', 'orb1', 'orb2')):
                    d = ''
            s.f(d)

    def careful(s, keys, m, now):
        """A careful player of journey.py, who sees late, but knows what is in now as it is."""
        g = s.g
        r = g.b('where')
        D = sum(s.died.values())
        past = deque(maxlen=s.late + 1)
        lo, hi = sym['foe0'], sym['varsend']
        n = 0

        class Late:
            m = g.m

            def b(o, name, at=0):
                if name in now or not lo <= sym[name] < hi: return g.b(name, at)
                v = past[0][sym[name] + at - lo]
                # it flies straight, and one counts on that
                if name in ('orb0', 'orb1') and at == 3:
                    v = max(
                        0,
                        min(255, v + s16(o.b(name, 6) + 256 * o.b(name, 7)) * len(past) // 256))
                # so does she
                if name == 'foe0' and at == 3 and m == 'falena2' and o.b('foe0', 10):
                    v += (5 if o.b('foe0', 7) < 128 else -5) * len(past) // 2
                return v

        class Eyes:
            pass

        w = Eyes()
        w.g = Late()
        w.up = 0
        w.leap, w.shot, w.west = "", 0, True
        while g.b('where') == r and not g.mark(m) and D == sum(s.died.values()):
            past.append([g.m[i] for i in range(lo, hi)])
            n += 1
            w.n = s.n
            k = keys(w)
            # who stands still does not slip
            if k and n % 8 == 0 and s.rnd.randrange(100) < s.slip:
                k = s.rnd.choice(('', 'O', 'P'))
                [s.f(k) for _ in range(s.rnd.randrange(4, 16))]
                continue
            s.f(k)
        for _ in range(200):
            if g.b('where') == r and g.mark(m): s.f('')

    HERS = ('hero', 'air', 'face', 'beat', 'dark', 'charge')  # her own, and the tune one hears

    def do_choir(s):
        s.careful(lambda w: journey.choir(w, '_'), 'choir', s.HERS)

    def do_falena2(s):
        s.careful(lambda w: journey.lure(w, True), 'falena2', s.HERS)

    def do_first(s):
        s.careful(lambda w: journey.climb(w, True), 'first', s.HERS)

def one(a):
    s = Player(*a)
    end = True
    try:
        s.play()
    except Stop:
        end = False
    return a[1:], end, s.n, dict(s.hurt), dict(s.died), dict(s.time), dict(
        s.first), s.g.b('where'), dict(s.low), dict(s.cause)

def main(n, kinds, zones):
    Game()  # loads the tape once
    with Pool() as p:
        R = p.map(one, [(i, k, z) for k in kinds for z in zones for i in range(n)], 1)
    for k in [(k, z) for z in zones for k in kinds]:
        L = [r for r in R if r[0] == k]
        ok = [r for r in L if r[1]]
        mean = lambda i, m: sum(r[i].get(m, 0) for r in L) / n
        print(
            f'{" ".join(k)}: {len(ok)} of {n} through, {sum(r[2] for r in ok)/max(len(ok),1)/3000:.1f} minutes, fell {sum(sum(r[4].values()) for r in L)/n:.1f} times',
            [world.names[r[7]] for r in L if not r[1]] or '')
        print(f'  {"":16}{"hurt":>6}{"fell":>6}{"secs":>6}{"life on entry":>15}{"lowest":>8}')
        c = sum((Counter(r[9]) for r in L), Counter())
        print('  by', {f'{world.names[m]} {w}': round(v / n, 1)
                       for (m, w), v in c.items()})
        for m, name in enumerate(world.names):
            F = [r[6][m][1] for r in L if m in r[6]]
            O = [r[8][m] for r in L if m in r[8]]
            if F and O:
                print(
                    f'  {name:16}{mean(3,m):6.1f}{mean(4,m):6.1f}{mean(5,m)/50:6.0f}{sum(F)/len(F):15.1f}{sum(O)/len(O):8.1f}'
                )

if __name__ == '__main__':
    a = sys.argv[1:]
    n = int(a.pop(0)) if a and a[0].isdigit() else 4
    main(n, [k for k in KIND if k in a] or list(KIND)[:3], [z for z in ZONES if z in a]
         or list(ZONES))
