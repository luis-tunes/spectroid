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
        (lamp & 7) & 1 or t[3] == 0 and 66 <= t[0] <= 82 and t[1] >> 8 == LIFT,
        'THE LAMP') if (lamp := sym['SHOT']) else 0
    w.f('')
    assert g.mark('lamp'), 'the lamp does not light'
    w.side('S', 'lantern')
    w.side('W', 'stair down')
    w.near(98, 'under the small lamp')
    while g.b('freeze') or g.b('fest'):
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
    w.go(lambda t: t[3] == 0 and t[1] >> 8 == FLOOR and 182 <= t[0] <= 194, 'under the hatch')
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
    """The last light says short, short, long. Said back wrong it does nothing; said back right the sea comes in."""
    g = w.g
    tune = lambda: next((n for n in ('HUSH', 'ASK1', 'ASK2', 'ASK3', 'SAY1', 'SAY2', 'SAY3', 'WRONG',
                                     'RIGHT') if g.b('playing') + 256 * g.b('playing', 1) == sym['T_' + n]), '')
    heard = []

    def f(n, k=''):
        for _ in range(n):
            w.f(k)
            if heard[-1:] != [tune()]: heard.append(tune())

    ink = lambda row: [g.m[sym['ABASE'] + row * 32 + c] for c in (15, 17, 19, 20, 21, 22)]
    asks = sym['ASKY'] - 4
    hers = sym['ASKY'] - 2
    f(60)
    assert g.b('flee') == 8
    f(260)
    assert 0x76 not in ink(asks), 'it is written before she needs it'

    def say(l):
        if not g.b('dark'): f(1, 'F')
        f(80)
        for n in l:
            f(1, 'F')
            f(n)
            f(1, 'F')
            f(14)

    say((14, 70))
    assert ink(hers) == [0x52] * 6, 'too long, and nothing shows it'
    f(60)
    say((14, 14, 14))
    assert ink(hers) == [0x52] * 6, 'too short, and nothing shows it'
    f(60)
    f(150)
    assert ink(hers) == [9] * 6
    was = set()
    for _ in range(260):
        f(1)
        was.add(tuple(i == 0x76 for i in ink(asks)))
    assert was >= {tuple(k < n for k in range(6)) for n in (1, 2, 6)}, ('it does not say', was)
    talk = ' '.join(heard)
    assert '' not in heard, 'music in the talk'
    assert 'ASK1 HUSH ASK2 HUSH ASK3 HUSH' in talk and 'SAY1 HUSH SAY2 WRONG' in talk, talk
    assert 'SAY1 HUSH SAY2 HUSH SAY3 HUSH WRONG' in talk or 'SAY1 HUSH SAY2 HUSH SAY3 WRONG' in talk, talk
    heard.clear()
    assert not g.mark('rise') and not g.b('over'), 'any word will do'
    say((14, 14, 90))
    assert g.mark('rise') and g.b('flee') == 4, 'she is not heard'
    assert heard[-5:] == ['HUSH', 'SAY2', 'HUSH', 'SAY3', 'RIGHT'], heard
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

def hymn(s, arm):
    """What a careful player does: be there for the long note, and away when it leaves."""
    g = s.g
    go = lambda x: '' if abs(g.b('hero', 3) - x) < 4 else 'P' if g.b('hero', 3) < x else 'O'
    x, y, t, who, air = g.b('hero', 3), top(g), g.b('beat'), g.b('act'), g.b('air')
    st = g.b('stage')
    for o in ('orb0', 'orb1'):  # a note along the floor
        if st in (1, 2, 3) and g.b(o) == 1 and g.b(o, 5) > 105 and y > 105 and abs(g.b(o, 3) + 4 - x - 12) < 36:
            s.up = s.n
            return 'Q'
    if air and st == 1 and who & 2 and 28 < t < 90 and s.up < s.n - 40:
        if t > 54 or g.b('gulp'): return go(104)
        return 'Q' + (arm or '_') * (t % 6 == 0 and 60 < y < 90)
    if air and st in (1, 2):  # and a light for the high one on the way
        return 'Q' * (s.n - s.up < 16) + (arm or '_') * (
            who & 2 and st == 1 and t < 56 and not g.b('gulp') and t % 6 == 0 and y < 90 and g.b('face') < 128)
    # a shard, and then a note
    if st == 1 and who & 1 and t > 48 and g.b('orb2') == 1:
        return go(g.b('fcol') * 8 + (76 if g.b('orb2', 3) < g.b('fcol') * 8 + 66 else 36))
    if st == 1 and t > 54 and g.b('orb2') == 1 and abs(g.b('orb2', 3) + 4 - x - 12) < 22:
        return 'O' if x > 60 else 'P'
    if st == 1 and who & 1 and s.high and g.b('strip', 1): return go(min(198, g.b('fcol') * 8 + 84))
    if st == 1 and who & 1:
        d = go(g.b('fcol') * 8 + 36)  # it does not stand still
        if t < 34: return d or ('O' if g.b('face') < 128 else '')
        return arm if t in (34, 35, 48) and g.b('face') > 127 else ''
    if st == 1 and who & 2:
        if g.b('gulp') or t > 58: return go(104)  # from the air
        d = go(140 if t > 12 else 104)
        if not d and g.b('face') > 127: return 'P'
        return d or 'Q' * (28 < t < 42 and t % 2)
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
    return k + 'A' * (arm == '' and not s.g.b('act') & 2 and s.g.b('stage') in (1, 3) and 8 < s.g.b('beat') < 37)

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

def climb(s, dark):
    """What a careful player does: be under the open eye, off the light when it burns, and climb in the dark."""
    g = s.g
    x, y, air, out, t = g.b('hero', 3), top(g), g.b('air'), g.b('dark'), g.b('beat')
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
