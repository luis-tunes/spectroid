# The whole game, played by the robot from the first room to the last light.
from robot import *

def journey(w, show=lambda: None):
    g = w.g
    at = lambda n: g.b('where') == room(n)
    w.f('')
    w.f('_')
    assert g.b('shot0') == 9, 'no spark before the lamp'
    w.side('E', 'cliff')
    w.side('E', 'gate')
    w.near(40, 'the lamp to come back to')
    assert g.b('camp') == room("KEEPER'S HOUSE") + 1
    w.side('E', 'house')
    w.side('N', 'stair')
    assert at('THE LANTERN')
    w.go(
        lambda t: g.b('marks', lamp >> 3) >>
        (lamp & 7) & 1 or t[3] == 0 and 66 <= t[0] <= 82 and t[1] >> 8 == 112 - TALL,
        'THE LAMP') if (lamp := sym['SHOT']) else 0
    w.f('')
    assert g.mark('lamp'), 'the lamp does not light'
    w.side('S', 'lantern')
    w.side('W', 'stair down')
    w.near(88, 'before the cord')
    while g.b('freeze') or g.b('fest'):
        w.f('')
    for i in range(60):
        w.f('P' if i == 0 else '_' if i == 9 else '')
        if g.mark('house'): break
    assert g.mark('house'), 'the floor is shut'
    while at("KEEPER'S HOUSE"):  # the fire runs down the cord, then the floor goes
        w.f('P' if g.b('hero', 3) < 112 else '')
    ride(w, 'D')
    w.side('E', 'landing')
    w.side('E', 'great cog')
    w.item('EMBER')
    w.side('W', 'back')
    w.near(60, 'before the crust')
    [w.f('P') for _ in range(3)]
    throw(w)
    [w.f('') for _ in range(60)]
    if g.b('where') == room('GREAT COG'): w.side('S', 'through the crust')
    assert g.mark('crust') and at('WICKWORKS'), 'the crust holds'
    if 'wick' in world.gives.values(): burn(w, 56)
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
    w.go(lambda t: t[3] == 0 and abs(t[0] - 72) < 3 and t[1] >> 8 == 56 - TALL, 'before the crust')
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
    burn(w, 14, 'furnace')
    w.side('W', 'the furnace')
    w.side('N', 'up the screw')
    w.side('W', 'the turbine')
    w.item('GLEAM')
    w.near(112, 'the first glass')
    dash(w, 'O')
    w.near(8, 'the second')
    dash(w, 'O')
    assert at('THE FALL'), g.pos
    w.side('N', 'the fall')
    w.side('N', 'counterweight')
    w.go(lambda t: t[3] == 0 and t[1] >> 8 == 40 - TALL and 168 <= t[0] <= 174, 'under the hatch')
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
    assert at('THE NEST')
    w.near(66, 'the flames')  # the way out goes with her own
    w.f('F')
    while at('THE NEST'):
        w.f('O')
        assert w.n < 30000, 'the flames hold'
    w.f('F')
    w.side('N', 'up the shaft')
    assert at('NO FLOOR')
    w.near(24, 'the wall of light')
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
    flooded(w, 15)  # it came once
    w.side('W', 'nadir')
    flooded(w, 15)
    assert g.b('playing') + 256 * g.b('playing', 1) == sym['T_SEA']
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

def answer(w):
    """The last light asks three times, each longer. Every wrong way is heard as wrong, and the third
    answer lets the sea in."""
    g = w.g
    tune = lambda: next((n for n in ('HUSH', 'ASK1', 'ASK2', 'ASK3', 'SAY1', 'SAY2', 'SAY3', 'WRONG',
                                     'RIGHT') if g.b('playing') + 256 * g.b('playing', 1) == sym['T_' + n]), '')
    heard = []
    row, col = sym['ASKY'], sym['ASKX']
    at = lambda y, x: g.m[sym['ABASE'] + y * 32 + x]
    arches = lambda: [at(row - 3, col), at(row - 5, col), at(row - 7, col)]
    bars = lambda: [at(row - 8, c) == 0x76 for c in (14, 16, 18, 19, 20, 21)]

    def f(n, k=''):
        for _ in range(n):
            w.f(k)
            if heard[-1:] != [tune()]: heard.append(tune())

    def listens():
        n = 0
        while g.b('telling') != 7:
            f(1)
            n += 1
            assert n < 400, 'it does not stop talking'

    def say(*l, rest=14):
        listens()
        heard.clear()
        for n in l:
            f(n, 'F')
            f(rest)

    def wrong(*l, **k):
        say(*l, **k)
        assert 'WRONG' in heard and 0x42 in arches(), ('not heard as wrong', l, heard)
        assert not g.mark('rise')

    f(2)
    assert g.b('flee') == 8 and g.b('dark'), 'her lamp is not out'
    listens()
    assert [h for h in heard if h] == ['HUSH', 'ASK3', 'HUSH'], heard
    f(90, 'F')  # as long as it may be
    f(1)
    assert arches() == [0x46, 1, 1], arches()
    heard.clear()
    f(100)
    assert not any(bars()), 'it is written before she needs it'
    f(5, 'F')  # it has not done
    assert 'WRONG' in heard and g.b('fails') == 0 and arches()[0] == 0x46, heard
    wrong(14, 25)
    wrong(50)
    wrong(14, 14)
    assert g.b('fails') == 3
    wrong(14, 95)
    wrong(14, rest=60)
    listens()
    assert bars() == [0, 1, 1, 1, 1, 1] and 'ASK2' in heard, (bars(), heard)
    say(4, 40)
    assert arches() == [0x46, 0x46, 1] and heard[:4] == ['SAY2', 'HUSH', 'SAY3', 'HUSH'], heard
    wrong(14, 60)
    f(250)
    assert g.b('fails') == 6, 'silence is no mistake'
    say(14, 14, 60)
    assert g.mark('rise') and g.b('flee') == 4 and not g.b('dark'), 'she is not heard'
    assert heard[-3:] == ['HUSH', 'SAY3', 'RIGHT'], heard
    f(90)
    flooded(w, 15)

def flooded(w, row):
    """All is blue from this row down, and dry above it."""
    a = [w.g.m[sym['ABASE'] + i] for i in range(704)]
    assert all(i & 0x38 == 8 for i in a[row * 32:]), 'some of it is dry'
    assert not any(i & 0x38 == 8 for i in a[:row * 32] if i != 9), 'too high'

def lifted(w):
    """Up from THE BOTTOM, through every zone, to the top of the shaft."""
    g = w.g
    seen = []
    w.go(lambda t: t[3] == 0 and t[1] >> 8 == LIFT and 100 <= t[0] <= 130, 'the counterweight')
    n = w.n
    while not seen or g.b('ride') or seen[-1] != 5:
        w.f('' if g.b('ride') else 'W')
        r = g.b('where')
        assert w.n < n + 1800, ('stuck', g.pos)
        if seen[-1:] != [r]: seen.append(r)
    w.f('')
    w.f('')
    up = [g.m[sym['BG'] + 5 * 256 + y * 32 + 19] for y in range(8)]
    assert any(up) and g.m[sym['ABASE'] + 5 * 32 + 19] in (0x46, 0x70), 'no signs at the top'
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
    w.go(lambda t: t[3] == 0 and t[1] >> 8 == LIFT and 100 <= t[0] <= 130, 'the counterweight')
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

def top(g):
    """How high she is, as the players of the bosses count it: 28 over her feet."""
    return g.b('hero', 5) + TALL - 28

def choir(s, arm):
    """What a careful player does: stand on the ledge she must cross under the bell to reach, and undo the knot."""
    g = s.g
    x, y, air, her = g.b('hero', 3), g.b('hero', 5), g.b('air'), g.b('foe0', 3)
    st, hung, face = g.b('stage'), g.b('furl'), g.b('face') > 127
    if st in (7, 9): her = 112
    if not air: s.leap = ''
    elif s.leap: return s.leap

    def jump(d=''):
        s.leap = 'Q' + d
        return s.leap

    if st not in (6, 7, 8, 9) and not hung and abs(her - 112) > 22: s.west = her > 112
    west = s.west
    to, d = (62, 'O') if west else (178, 'P')
    notes = [g.b(o, 3) + 4 - x - 12 for o in ('orb0', 'orb1')
             if g.b(o) == 1 and abs(g.b(o, 5) + 8 - y - 10) < 30]
    near = any(abs(v) < 40 for v in notes)
    if y == 84 and not air and near and not s.shot: return jump()
    if y == 84 and (x < 84) == west:
        if abs(x - to) > 4: return 'P' if x < to else 'O'
        if face == west: return 'P' if west else 'O'
        past = her - 112 if west else 112 - her
        if s.shot or 0 < past < 20 and not hung and st == 1:
            s.shot += 1
            if s.shot > 22: s.shot = 0
            return 'Q' + arm * (s.shot in (10, 15, 20))
        return ''
    if s.shot:
        s.shot += 1
        if s.shot > 30: s.shot = 0
        return 'Q' + arm * (s.shot in (10, 15, 20))
    if air: return ''
    if near: return jump()
    if y == 84:  # off the wrong ledge, and over her
        return jump('O' if west else 'P') if abs(x - (172 if west else 68)) < 5 else 'O' if (x > 170) == west else 'P'
    ahead = her - x if d == 'P' else x - her
    foot = 92 if west else 148
    if st not in (7, 9) and 0 < ahead < 60 and (her < 116 if west else her > 108):
        return 'P' if west else 'O'  # she is by the ledge: draw her out
    if st not in (7, 9) and 0 < ahead < 38: return jump(d)
    if abs(x - foot) <= 4: return jump(d) if st in (7, 9) or abs(her - x) > 40 or (her > foot) == west else ''
    if (x < foot) == west: return 'P' if x < foot else 'O'
    return d

def sing(w):
    g = w.g
    n = w.n
    w.leap, w.shot, w.west = '', 0, True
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
    x, y, air, out, beat = g.b('hero', 3), top(g), g.b('air'), g.b('dark'), g.b('beat')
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

s8 = lambda v: v - 256 * (v > 127)
DEAD = [(9, 16), (22, 16), (2, 12), (29, 12), (10, 8), (21, 8)]

def flight(x, y, tx, ty, dead):
    """The way of a ray from the First at x, y: its points, and the lantern it meets."""
    x, y = x + 12, y + 10
    dx, dy = tx - x, ty - y
    n = max(abs(dx), abs(dy), 1)
    way = []
    while 1:
        x, y = x + 5 * dx / n, y + 5 * dy / n
        if not 16 < x < 240 or not 16 < y < 144: return way, None
        way.append((x, y))
        for i in dead:
            if abs(x - DEAD[i][0] * 8 - 4) < 8 and abs(y - DEAD[i][1] * 8 - 9) < 10: return way, i

def climb(s, dark):
    """What a careful player does: stand where the ray must meet a dead lantern, and step aside; jump over the
    last one, put out her lamp, and strike while it seeks her."""
    g = s.g
    x, y, air, out = g.b('hero', 3), g.b('hero', 5), g.b('air'), g.b('dark')
    st, hx, hy, t = g.b('stage'), g.b('foe0', 3), g.b('foe0', 5), g.b('strip', 5)
    if st == 0: return go(s, hx - 36)
    if st in (1, 8, 9, 13, 14) or x < 4: return go(s, 40) if st in (1, 8, 9) else ''
    dead = [i for i in range(6) if not g.b('gulp') >> i & 1]
    if st in (2, 3, 6, 7):
        if st == 3 and t > 12: return ''
        # where it will stop
        fx, d = hx, s8(g.b('strip')) if g.b('strip') < 2 else -1
        if st != 3:
            need = 56 if g.b('bosshp') > 4 else 36
            t = t if st == 2 else 0
            while t <= need or fx & 7:
                fx += d
                t += 1
                if fx < 41: d = 1
                if fx >= 184: d = -1
        low = 64 if g.b('bosshp') > 4 else 76
        fy = hy if st == 3 else low - (fx - 112)**2 // 128
        best = []
        for px in range(20, 212, 2):
            for py in (124, 84):
                if py == 84 and not (20 <= px <= 50 or 190 <= px <= 210): continue
                i = flight(fx, fy, px + 12, py + 10, dead)[1]
                if i is not None: best.append((abs(px - x) + 60 * (py != y), px, py))
        if not best: return ''
        _, px, py = min(best)
        if py == 84 and y > 84:
            if air: return ('O' if px < 120 else 'P') + 'Q'
            edge = 74 if px < 120 else 158
            return go(s, edge) or 'Q'
        if y == 84 and py == 124: return 'P' if x < 120 else 'O'
        return go(s, px, 2)
    if st in (4, 5):
        if st == 4 and t < 3: return ''
        way, i = flight(hx, hy, g.b('aimx') + 12, g.b('aimy') + 10, dead)
        safe = lambda q: all(abs(a - q - 12) > 15 or abs(b - y - 10) > 17 for a, b in way)
        for d in range(0, 60, 2):
            for q in (x - d, x + d):
                if 18 < q < 212 and safe(q): return go(s, q, 2)
        return 'Q'
    if out: return ('P' if x < hx else 'O') * (s.n % 6 == 0) or '_' * (s.n % 3 == 0 and st == 12)
    if st == 12: return 'F' * (s.n % 2) if dark and not g.b('strip', 2) else '_' * (s.n % 6 == 0)
    if st == 11 and abs(hx - x) < 48 and (hx < x) == (g.b('strip') < 4): return 'Q'
    if air: return 'Q'
    if dark and st == 10 and abs(hx - x) > 40: return 'F' * (s.n % 2)
    return go(s, 40 if x < 120 else 196)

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
