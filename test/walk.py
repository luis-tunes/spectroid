# Plays the journey, and then tries every part of the game alone.
from itertools import chain, product
from journey import *

def gifts(w):
    """The sail and the snuff are there to take."""
    g = w.g
    for k, bit in ((61, 16), (59, 8)):
        w.f('')
        g.put('named', 0)
        for i, v in enumerate((k, g.b('hero', 3), g.b('hero', 5) + TALL - 20, 255)):
            g.m[sym['THINGS'] + i] = v
        g.call('things')
        assert g.b('item') == k
        [w.f('') for _ in range(3)]
        while g.b('fest'):
            w.f('')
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
    x, y = g.b('hero', 3) // 8, (g.b('hero', 5) + TALL) // 8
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
    """The wall behind is black, but in the three rooms where it takes part, and a mark changes its colour."""
    import numpy as np
    g = w.g
    z = np.load('rooms.npz')
    A = sym['ABASE']
    n40 = lambda b, v: sum(g.m[b + i] == v for i in range(704))
    drawn = {n for n, r in enumerate(world.rooms) if r[1]}
    full = {n for n, r in enumerate(world.rooms)
            if any(r[2][y][x] == ' ' and z[f'a{n}'][y, x] & 7 == 1 for y in range(22) for x in range(32))}
    assert full - drawn <= {2, 10, 11, 24}, full - drawn
    assert drawn <= full, drawn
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
    print(len(drawn), 'rooms have a wall, the rest is black;', w.late, 'late frames of', w.n)

def pages(w):
    """The story in words: a page the first time in a room, and never again. It is typed, cannot be hurried, and then
    waits for a push; the night does not count it."""
    g = w.g
    w.f('')
    row = lambda y: [g.m[0x5800 + y * 32 + i] for i in range(32)]

    def enter(n):
        g.put('marks', 0, n >> 3)
        g.put('where', n)
        a = g.r[12] - 2
        g.m[a], g.m[a + 1] = sym['main'] & 255, sym['main'] >> 8
        g.r[12], g.r[24] = a, sym['enter']

    for name in filter(None, world.pages):
        enter(world.names.index(name))
        g.to('leaf.key')
        assert 5 in row(20) and any(69 in row(y) for y in range(20)), ('no words', name)
        assert not any(g.m[0x5800 + i] not in (0, 5, 69) for i in range(704)), 'something else is seen'
        g.to('main')
        assert g.b('ticks') < 40
        w.f('')
        g.call('enter')  # a second time: no page, or it would take a second at least
        assert g.b('ticks') < 30, ('told twice', name)
    # as it is for who plays: a letter every five frames, whatever is pushed
    g.m[sym['leaf.letter']], g.m[sym['leaf.pause']] = 5, 50
    enter(world.names.index('THE HEART'))
    t = g.r[25]
    g.to('leaf.key')
    l = world.pages['THE HEART'].replace('\n\n', '\n').split('\n')
    n = 5 * sum(map(len, l)) + 50 * len(l)
    assert n < (g.r[25] - t) / 70908 < n + 30, 'typed too fast or too slow'
    assert g.b('playing') + 256 * g.b('playing', 1) == sym['T_STORY'], 'no tune under it'
    g.to('main')
    print(len(world.pages), 'pages, each told once')

def prologue(w):
    """How it begins: 46 seconds by the tune, that no key cuts short, and then the night begins at nothing."""
    g = Game(False, story=True)
    for _ in range(8):
        g.to('title')
    g.keys('_')
    g.to('prologue.frame')
    a = g.r[25]
    now = lambda: g.b('now') + 256 * g.b('now', 1)
    ink = lambda y, x=0, n=32: {g.m[0x5800 + y * 32 + i] for i in range(x, x + n)}
    hero = lambda: (g.b('hero'), g.b('hero', 3), g.b('hero', 5))
    seen = {}
    last = 0
    while now() < 2300:
        g.to('prologue.frame')
        assert now() - last < 20, ('it stops', last, now())
        last = now()
        seen[last // 10] = (ink(1), ink(9, 12, 8), ink(18), [g.b(f'foe{i}', 11) for i in range(3)], hero())
    g.to('main')
    assert 2300 < (g.r[25] - a) / 70908 < 2360
    assert 0x45 in seen[30][0] and 0x41 in seen[30][1] and seen[60][1] <= {0, 1, 0x47}, 'the tower'
    assert seen[85][3] == [0x46] * 3 and seen[92][3] == [0x46, 5, 0x46] and seen[110][3] == [5] * 3, 'salt'
    assert not seen[120][4][0] and seen[130][4][0] and 0x45 in seen[145][2], 'who carries the light'
    assert seen[178][4][1] > 130 and not seen[190][4][0], 'she does not go down'
    assert {0x47, 0x45} & seen[200][0], 'no name'
    assert hero() == (1, 48, sym['STARTY']) and g.b('where') == 0 and g.b('jiffy') < 50 and not any(g.b('digits', i) for i in range(6))
    print('it begins as it should')

def chains(w):
    """The counterweight looks like a lift: chains up and down, an arrow for each way it goes, and the key by turns while she
    stands on it. The chains run with it, and it leaves them as they were."""
    g = w.g
    L, C, F = 'SHOT', 'M_CHOIR', 'M_FALENA2'
    bits = lambda c, y=136: [g.m[sym['BG'] + (y + i) * 32 + c] for i in range(8)]
    for name, up, down, *marks in (('WEIGHT HOUSE', 0, 1, L, 'WEIGHT LANDING'), ('WEIGHT LANDING', 1, 0, L),
                                   ('WEIGHT LANDING', 1, 1, L, C, F, 'THE BOTTOM'), ('THE BOTTOM', 1, 0, L, C, F)):
        for i in range(8):
            g.put('marks', 0, i)
        for m in marks:
            v = room(m) if m in world.names else sym[m]
            g.put('marks', g.b('marks', v >> 3) | 1 << (v & 7), v >> 3)
        g.visit(room(name), 124, 100)
        for _ in range(60): w.f('')
        for c, on in ((14, up), (17, down)):
            got = set()
            none = (*(0,) * 7, 255)
            for _ in range(40):
                w.f('')
                got.add(tuple(bits(c)))
            assert len(got) == 2 and none not in got if on else got == {none}, (name, c, got)
    col = lambda c: [g.m[sym['ABASE'] + y * 32 + c] for y in range(22)]
    g.visit(room('WEIGHT HOUSE'), 124, 100)
    for _ in range(40): w.f('')
    pix = [g.m[sym['BG'] + y * 32 + 13] for y in range(176)]
    runs = set()
    for _ in range(40):
        w.f('D')
        runs.add(tuple(col(13)))
        if g.b('where') != room('WEIGHT HOUSE'): break
    assert len(runs) > 3, 'the chains hang still'
    for _ in range(200): w.f('')
    assert g.b('where') == room('WEIGHT LANDING') and not g.b('ride')
    below = [g.m[sym['BG'] + y * 32 + 13] for y in range(150, 176)]
    assert below == pix[150:] and 0x30 in below, 'the chain is broken'
    print('the lift looks like one')

def keepers(w):
    """Her touch lights a keeper, and it burns ever after. The one at the cliff is not there before the snuff."""
    g = w.g
    put = lambda n, v: (k := sym['M_' + n.upper()],
                        g.put('marks',
                              g.b('marks', k >> 3) & ~(1 << (k & 7)) | v << (k & 7), k >> 3))
    found = 0
    put('snuff', 0)
    g.visit(0, 200, FLOOR)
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
            g.visit(n, x * 8 - 8 & 254, y * 8 + 16 - TALL)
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

QUIET = ('THE STAIR', 'TWO HANDS', 'THE SUNDIAL', 'THE HEART')

def plain(w):
    """No room with a way on either side is crossed by holding one key: she must jump, or it hurts."""
    g = w.g
    w.god = False
    tried = 0
    for n, (_, _, art) in enumerate(world.rooms):
        if world.near[n][2] is None or world.near[n][3] is None or world.names[n] in QUIET: continue
        if any(c in l for l in art for c in 'FCI'): continue  # whoever is there sees to it
        for k, x, col, far in (('P', 6, 0, 3), ('O', 224, 31, 2)):
            foot = max(y for y in range(22) if art[y][col] not in '#=S') + 1
            for m in range(8):
                g.put('marks', 0, m)
            g.put('marks', 1 << (sym['M_LAMP'] & 7), sym['M_LAMP'] >> 3)
            g.put('powers', 0)
            g.put('hp', 5)
            g.visit(n, x, foot * 8 - TALL)
            g.put('flee', 0)
            for _ in range(400):
                w.f(k)
                if g.b('where') != n or g.b('hp') < 5: break
            assert g.b('where') != world.near[n][far] or g.b('hp') < 5, (world.names[n], k, 'is a corridor')
            tried += 1
    print(tried, 'ways through, none of them plain')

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
            near = 8 if side == 2 else 222
            cell = lambda y: g.m[0x5800 + y * 32 + col]
            g.put('powers', 18)

            def push(keys, frames=60):
                g.visit(n, near, FLOOR)
                [w.f('') for _ in range(35)]
                g.put('hero', near, 3)
                w.f('')
                for i in range(frames):
                    w.f(k + (keys if i == 2 else ''))
                return g.b('where')

            put(0)
            g.visit(n, near, FLOOR)
            assert push('') == n and push('S') == n, ('no rock', n)
            for i in range(480):
                w.f('')
                assert cell(15) != 7, ('it is given away too soon', n)
            put(1)
            g.visit(n, near, FLOOR)
            lit = []
            for i in range(480):
                w.f('')
                lit.append((cell(15) == 7, cell(12) == 7))
            assert any(a for a, _ in lit) and not any(b for _, b in lit), ('no light', n)
            assert push('') == (n if glass else o) and push('S') == o, (
                'she does not go through', n)
            plan = g.z.memory.banks[sym['B_FAR']][sym['plan'] - 0xC000 + 3 * n + 2]
            assert plan and not plan >> side & 1, 'the map tells'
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
    g.visit(world.dial, 40, FLOOR)
    assert told() == '    00:00:00    '
    [w.f('') for _ in range(260)]
    line = lambda: any(g.m[0x4000 + 0x1000 + 6 * 32 + 256 * k + 12] for k in range(8))
    assert told()[4:9] == '10:00' and g.b('named') >= 40 and line(), (told(), g.b('named'))
    was = told()
    g.visit(0, 60, FLOOR)
    [w.f('') for _ in range(120)]
    assert told() == was
    g.put('coded', 1)
    g.visit(world.dial, 40, FLOOR)
    [w.f('') for _ in range(300)]
    assert told() == was and not g.b('named'), 'it tells what it does not know'
    print('the night is told:', was.strip())

def medals(w):
    """Gold under ten minutes, silver under twenty, bronze under thirty, and none for who came by a code."""
    g = w.g
    for code, night, want in ((0, (9, 5, 9, 0, 0, 0), 'GOLD  MEDAL'), (0, (0, 0, 0, 1, 0, 0), 'SILVER  MEDAL'),
                              (0, (9, 5, 9, 2, 0, 0), 'BRONZE  MEDAL'), (0, (0, 0, 0, 3, 0, 0), 'MEDALS: UNDER 30'),
                              (0, (0, 0, 0, 0, 1, 0), 'MEDALS: UNDER 30'), (1, (0, ) * 6, 'NO TIME: BY CODE')):
        g.put('coded', code)
        for i, v in enumerate(night):
            g.put('digits', v, i)
        g.r[1] = 0 if code else 1  # carry, as hour gives it
        g.call('medal')
        assert text(g, 22, 8, 16).strip() == want, (night, text(g, 22, 8, 16))
    print('the medals are given')

def feasts(w):
    """The world waits while she holds up what she found; a lamp fills her life a flame at a time."""
    g = w.g
    g.visit(room('GREAT COG'), 60, FLOOR)
    w.f('')
    x, y = g.b('item', 3) - 8, g.b('item', 5) + 12 - TALL
    g.visit(room('GREAT COG'), x, y)
    n = 0
    while not g.b('fest'):
        w.f('')
        n += 1
        assert n < 60
    at = g.pos
    n = 0
    while g.b('fest'):
        w.f('O')
        n += 1
        assert n < 300
    w.f('')
    assert 150 < n and g.pos == at and not g.b('item') and g.b('maxhp') == 6
    base = [g.m[sym['ABASE'] + i] for i in range(704)]
    assert sum(g.m[0x5800 + i] != b for i, b in enumerate(base)) < 60, 'the dark stays'
    w.god = False
    g.put('hp', 1)
    g.visit(room("KEEPER'S HOUSE"), 40, FLOOR)
    seen = [1]
    for i in range(120):
        w.f('')
        if g.b('hp') != seen[-1]: seen.append(g.b('hp'))
    assert seen == [1, 2, 3, 4, 5, 6] and not g.b('fest') and g.b('camp') == room("KEEPER'S HOUSE") + 1, seen
    print('found things are held up, lamps heal', n)

def death(w):
    """Without the safety net: the hero can die, and starts the room again."""
    g = w.g
    w.god = False
    g.put('hp', 1)
    g.put('safe', 0)
    g.put('hero', 162, 3)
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
    for keys, air, way in (('P', 0, (1, 0)), ('W', 0, (0, -1)), ('PW', 0, (0, -1)),
                           ('O', 0, (-1, 0)), ('D', 1, (1, 0)), ('PD', 1, (1, 0)),
                           ('PW', 1, (0, -1)), ('OD', 1, (-1, 0))):
        for shoot in '_A':
            for _ in range(70):
                w.f('')
            g.put('hero', 152, 3)
            g.put('shot2', 0)
            w.f('')
            assert g.b('air') == 0
            if keys in ('W', 'D', 'PW', 'PD'): w.f('P')
            if air: [w.f('Q') for _ in range(12)]
            w.f(keys)
            if shoot == '_':
                w.f(keys + shoot)
                got = sg(word('shot0', 6)), sg(word('shot0', 8))
            else:
                [w.f(keys + shoot) for _ in range(6)]
                assert g.b('shot2') == 4
                g.put('charge', 40)
                w.f(keys)
                assert g.b('shot2') == 2, (keys, 'not thrown')
                got = sg(word('shot2', 6)), sg(word('shot2', 8) + 0x180 - 0x28)
            assert got == way, (keys, shoot, got, way)
    [w.f('') for _ in range(70)]
    x = g.b('hero', 3)
    [w.f('PW') for _ in range(20)]
    assert g.b('hero', 3) == x and g.b('hero', 1) & ~1 == sym['S_AIMU'], 'she walks as she points up'
    print('aims ahead and up')

def light(w):
    """The signal lights the scenery, never the rock, and leaves nothing behind."""
    g = w.g
    k = sym['M_LAMP']  # not lit yet: blue
    g.put('marks', g.b('marks', k >> 3) & ~(1 << (k & 7)), k >> 3)
    g.visit(world.names.index('THE LANTERN'), 180, FLOOR)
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
    assert lit > 20 and dark > 250, (lit, dark)
    print('light falls on', lit, 'cells')

def edges(w):
    """Rock stops a dash that starts inside a barrier; nobody jumps out over the edge."""
    g = w.g
    g.put('powers', 7)
    g.visit(room('THE FALL'), 226, LIFT)
    [w.f('') for _ in range(6)]
    w.f('P')
    w.f('PS')
    [w.f('') for _ in range(40)]
    assert g.b('dash') == 0, ('frozen', g.pos)
    g.visit(room('THE CLIFF'), 170, 112 - TALL)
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
        for k, v in dict(song=a & 255, left=0, sfx=0, next=0, layer=0, mute=0).items():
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
        g.put('where', room('SALT TREE'))
        g.put('fanfare', 1)
        w.f('')
        assert g.b('layer') == 131, 'a zone begins with its bass alone'
        g.put('layer', 0)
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

def layers(w):
    """The drums and the melody come with what is awake; by a lamp there is only wind."""
    g = w.g
    tune = lambda: g.b('playing') + 256 * g.b('playing', 1)
    for name, t in ('THE FALL', 'WIND'), ('SALT TREE', 'SALT'):
        g.put('where', room(name))
        g.put('fanfare', 1)
        w.f('')
        assert tune() == sym['T_' + t], (name, 'plays another tune')
    for i in range(4):
        g.put(f'foe{i}', 0)
    for boss, awake, want in (0, 0, 131), (0, 1, 128), (0, 0, 129), (64, 1, 194), (64, 0, 195):
        g.put('layer', 128 | boss | g.b('layer') & 3)
        for _ in range(9):
            g.put('foe0', 23 * awake)
            g.put('foe0', 200, 3)
            g.put('foe0', 0x46 * awake, sym['INK'])
            g.put('daze', 0)
            w.f('')
        assert g.b('layer') == want, (boss, awake, g.b('layer'))
        while g.b('left') != 47:
            g.to('isr')
            g.to('isr.quiet')
        for k, c in enumerate((9, 10)):
            assert not want >> k & 1 or not g.p.ay[c], (boss, awake, 'is not silent')
    g.put('foe0', 0)
    g.put('knock', 2)
    w.f('')
    w.f('')
    assert g.b('sfxnow') + 256 * g.b('sfxnow', 1) == sym['sfxknock'], 'nothing knocks'
    g.put('where', 0)
    print('the tune follows what is awake')

def weight(w):
    """A jump does not silence a wound, a wound silences a jump."""
    g = w.g
    now = lambda: g.b('sfxnow') + 256 * g.b('sfxnow', 1)
    for _ in range(80):
        w.f('')
    w.f('Q')
    assert now() == sym['sfxjump'] and g.b('sfx', 1)
    g.put('safe', 0)
    g.put('foe0', 21)
    g.put('foe0', g.b('hero', 3), 3)
    g.put('foe0',
          g.b('hero', 5) + TALL - 20, 5)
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

def heard(w):
    """What she does and what is done to her each has a sound, and the music bows to the heavy ones."""
    g = w.g
    names = {v: n[3:] for n, v in sym.items() if n[:3] == 'sfx' and n not in ('sfx', 'sfxnow')}

    def after(keys, n=40):
        """The sounds begun while these keys are held, and the loudest the music was meanwhile."""
        g.put('sfx', 0)
        g.put('sfx', 0, 1)
        out = []
        last = was = top = 0
        for i in range(n):
            w.f(keys if isinstance(keys, str) else keys[i] if i < len(keys) else '')
            at = g.b('sfx') + 256 * g.b('sfx', 1)
            now = g.b('sfxnow') + 256 * g.b('sfxnow', 1)
            if at and at - now <= 6 and (at <= was or now != last):
                out.append(names.get(now))
            last = now if at else 0
            was = at
            if at and now >= sym['sfxhit'] and at - now >= 3:
                top = max(top, g.b('regs', 2), g.b('regs', 13))
        return out, top

    def foe(kind, life, dx=30):
        for i in range(4):
            g.put(f'foe{i}', 0)
            g.put('daze', 0, i)
        x, y = g.b('hero', 3), g.b('hero', 5)
        for o, v in ((0, kind), (3, x + dx), (5, y + TALL - 16), (7, 1), (28, life)):
            g.put('foe0', v, o)

    g.visit(room('THE GATE'), 100, FLOOR)
    g.put('hp', 3)
    for c in range(3, 30):  # an empty floor
        for r in range(18):
            g.m[sym['CELL'] + r * 32 + c] = 0
    w.f('P')
    [w.f('') for _ in range(20)]
    foe(21, 9)
    s, top = after(['_'], 24)
    assert s[0] == 'fire' and 'hit' in s and top <= 10, (s, top)
    foe(21, 1)
    g.put('hp', g.b('maxhp'))
    assert 'crumble' in after(['_'], 80)[0] and not g.b('foe0'), 'a flame for who lacks none'
    # whoever is dazed leaves a flame, that sinks, mends her once, or goes out
    for taken in (1, 0):
        g.put('hp', 3)
        foe(21, 1)
        g.put('daze', 60, 3)
        s = after(['_'], 70)[0]
        assert 'crumble' in s and g.b('foe0') == sym['EMBERS'] and g.b('hp') == 3, (s, g.b('foe0'))
        if taken:
            g.put('foe0', g.b('hero', 3) + 8, 3)
            s = after('', 60)[0]
            assert s == ['mend'] and g.b('hp') == 4 and not g.b('foe0'), (s, g.b('hp'))
        else:
            g.put('foe0', g.b('hero', 3) + 90, 3)
            [w.f('') for _ in range(340)]
            assert g.b('hp') == 3 and not g.b('foe0'), 'a flame that never goes out'
    foe(21, 9, 4)
    g.put('safe', 0)
    s, top = after('', 12)
    assert s == ['hurt'] and top <= 10, (s, top)
    # a wound is one flame, before the bell and after it
    choir = sym['M_CHOIR']
    old = g.b('marks', choir >> 3)
    for rung, lair, lost in ((0, 0, 1), (1, 0, 1), (1, 32, 1)):
        g.put('marks', old | rung << (choir & 7), choir >> 3)
        for n, v in (('hp', 5), ('safe', 0), ('stun', 0), ('lair', lair)):
            g.put(n, v)
        g.call('wound')
        assert g.b('hp') == 5 - lost, (rung, lair, g.b('hp'))
    g.put('lair', 0)
    g.put('marks', old, choir >> 3)
    foe(0, 0)
    [w.f('') for _ in range(70)]
    g.put('powers', 2 | 8 | 16)
    s = after(['F'], 20)[0]
    assert s == ['snuff'] and g.b('dark'), s
    [w.f('') for _ in range(40)]
    s = after(['S'], 40)[0]
    assert s == ['dash'] and not g.b('dark'), s
    s = after('Q', 60)[0]
    assert s.count('sail') == 1, s
    g.put('safe', 200)
    note = 0x5B00  # one made in memory, as the Choir's
    for i in range(120):
        g.m[note + i] = (126, 9 << 4, 255)[i % 3]
    for at, bows in ((note, True), (sym['sfxtap'], False)):
        top = 0
        for i in range(60):
            for k in 'sfx', 'sfxnow':
                g.put(k, at & 255)
                g.put(k, at >> 8, 1)
            g.to('isr')
            g.to('isr.quiet')
            top = max(top, g.b('regs', 2), g.b('regs', 13))
        assert (top <= 10) == bows, (bows, top)
    g.to('main')
    print('every blow is heard')

def comes(w):
    """A room opens from where she comes in, soon enough; cold air leaves no line in it."""
    g = w.g
    lines = lambda: sum(g.m[sym['BG'] + r * 256 + c + 32 * k] != 0 for r in range(22)
                        for c in range(32) if g.m[sym['CELL'] + r * 32 + c] == 5 for k in range(8))
    keep = g.b('marks', 5)
    g.put('marks', keep & ~16, 5)
    a = g.r[25]
    for n, x, y in ((1, 4, FLOOR), (24, 226, FLOOR), (18, 20, 30 - TALL), (13, 30, 174 - TALL)):
        g.put('marks', g.b('marks', n >> 3) | 1 << (n & 7), n >> 3)  # no page of the story
        a = g.r[25]
        g.visit(n, x, y)
        assert g.r[25] - a < 25 * 70908, ('slow to come in', n, (g.r[25] - a) / 70908)
        if n in world.blows: assert g.b('cold') and not lines(), ('cold air is seen', n)
        assert all(g.m[0x5800 + i] == g.m[sym['ABASE'] + i] for i in range(20)
                   if y == FLOOR), ('not all of it came', n)
    g.put('hero', 255, sym['SPR'])
    g.visit(1, 4, FLOOR)
    assert any(g.m[sym['BG'] + i] for i in range(5632)), 'hurt at a door, she wipes the room'
    g.visit(24, 40, FLOOR)
    g.call('fulfil', sym['M_FURNACE'])
    assert not g.b('cold') and lines(), 'the air has no lines once warm'
    g.put('marks', keep, 5)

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
    y = g.b('hero', 5)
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
    comes(w)
    g.call('things')
    assert not g.b('cold')
    print('marks open and close')

def rides(w):
    """The counterweight takes her down and back, and leaves both rooms as they were."""
    g = w.g

    def room():
        b, a, c = (bytearray(g.m[sym[a] + i] for i in range(n)) for a, n in (('BG', 5632), ('ABASE', 704), ('CELL', 704)))
        for x in (14, 17):  # the arrows take turns with the keys, and the chains run: see chains
            a[17 * 32 + x] = 0
            b[136 * 32 + x:144 * 32 + x:32] = bytes(8)
        for x in (13, 18):
            a[x::32] = bytes(v & 63 for v in a[x::32])
        return b, a, c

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
                                or g.b('hero', 5) + TALL == g.b('deck')), (n, g.pos, g.b('deck'))
        assert g.pos == (to, 112, LIFT), g.pos
        assert g.b('squat') and g.b('ghost0') == 11, 'it stops without weight'

    for n in range(len(world.rooms)):
        if world.ride(n) & 2:
            for h in world.holds.get(n, ()):
                i = sym['M_' + h.upper()]
                g.m[sym['marks'] + (i >> 3)] |= 1 << (i & 7)
            m = world.lift(n, 2)
            g.visit(m, 112, LIFT)
            w.f('')
            low = room()
            g.visit(n, 112, LIFT)
            w.f('')
            top = room()
            ride('D', m)
            now = room()
            assert now == low, [(k, i, a[i], b[i]) for k, (a, b) in enumerate(zip(now, low)) for i in range(len(a)) if a[i] != b[i]][:9]
            ride('W', n)
            now = room()
            assert now == top, [(k, i, a[i], b[i]) for k, (a, b) in enumerate(zip(now, top)) for i in range(len(a)) if a[i] != b[i]][:9]
            print('the counterweight goes down and up', n)

def lamps(w):
    """A lamp lights by a touch or a shot, opens what waited, and calls the fallen back."""
    g = w.g
    w.side('E', 'cliff')
    [w.f('P') for _ in range(20)]
    [w.f('') for _ in range(20)]
    at = sym['THINGS']
    cell = sym['CELL'] + 5 * 32 + 9
    x, y = g.b('hero', 3) & 0xF8, g.b('hero', 5) + TALL - 20 & 0xF8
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
    put(9, x + 8, y)
    [w.f('') for _ in range(130)]
    assert g.b('camp') == g.b('where') + 1 and lit(x + 8, y), 'the lamp does not save'
    old, w.god = w.god, False
    g.put('hp', 1)
    [w.f('') for _ in range(9)]
    assert g.b('hp') == 1, 'a lamp mends more than once a visit'
    g.call('things')
    [w.f('') for _ in range(130)]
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
    g.m[sym['hero'] + 5] = Y * 8 + 6 - TALL // 2
    [w.f('') for _ in range(420)]
    for i in range(704):
        by = abs(i % 32 - X) < 2 and abs(i // 32 - Y) < 2  # the lamp itself, and what is about it
        assert g.m[sym['ABASE'] + i] == (0x46 if g.m[sym['CELL'] + i] == 0 and
                                         (by or old[i] != 0x47) else old[i]), ('the lantern', i % 32,
                                                                              i // 32)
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
        for v in ('safe', 'nipped', 'stun', 'pace', 'air', 'dark', 'cool', 'gun', 'orb0', 'orb1', 'orb2'):
            g.put(v, 0)
        g.put('hero', hx, 3)
        g.put('hero', FLOOR, 5)
        g.put('hp', 5)
        w.god = False
        g.call('things')

    put(13, 60, 128, 60)
    assert foe(5) == FLOOR, 'not on its feet'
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
    run(40)
    assert g.b('hp') == 4, 'one can stand inside it'
    put(15, 140, 128, 80, 'O')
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
    x = foe(3)
    run(16)
    assert foe(3) == x and foe(11) == 0x45, 'it does not stand for a moment'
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
    # the moth goes round the lamp that is not lit, and keeps off it
    put(14, 40, 60, 60, more=(11, 200, 64))
    run(300)
    a = []
    for _ in range(260):
        run(1)
        a.append((foe(3) + 12 - 204, foe(5) + 8 - 64))
    assert all(abs(x) < 40 and abs(y) < 24 for x, y in a), (min(a), max(a))
    assert max(x for x, _ in a) > 24 and min(x for x, _ in a) < -24, 'it does not go round'
    # and with none it stays, dim, whatever she does
    put(14, 64, 16, 60)
    run(2)
    for k in ('', 'P', '_', 'O', 'Q'):
        for _ in range(40):
            run(1, k)
            assert (foe(3), foe(5), foe(11)) == (64, 16, 3), ('it does not stay', k)
    contact(w, put)
    ends(w, put)
    warns(w, put)
    print('light wakes, turns, draws and drives away')
    deeper(w, put)

def warns(w, put):
    """Each shows what it will do for a tick or so before it does it, and stays where it is until then."""
    g = w.g
    for kind, y, hx, face, pose, least in ((15, 128, 60, 'P', 'FRONT', 18), (16, 16, 120, 'O', 'SPIN2', 11),
                                           (21, 128, 80, 'O', 'CLAWS', 14), (24, 128, 60, 'O', 'OPEN', 22),
                                           (25, 60, 60, 'P', 'SLIT', 12), (28, 128, 60, 'P', 'FLEA2', 12)):
        put(kind, 120, y, 20 if kind == 16 else hx, face)
        if kind == 16:  # not as she comes in, for that may be in the middle of a tick
            [w.f('') for _ in range(30)]
            g.put('hero', hx, 3)
        s = sym['S_' + pose]
        seen = []
        at = None
        for i in range(200):
            w.f('')
            if g.b('foe0', 1) in (s, s + (pose == 'OPEN')):
                seen.append((g.b('foe0', 3), g.b('foe0', 5)))
            elif seen: break
        assert least <= len(seen) <= 30 and len(set(seen)) == 1, (pose, len(seen), set(seen))
    # the bellows fill by halves, and the moth folds its wings when it has arrived
    put(23, 120, 128, 20)
    a = []
    for i in range(192):
        w.f('')
        if not a or a[-1] != g.b('foe0', 1): a.append(g.b('foe0', 1))
    a = ''.join({sym['S_BELL0']: 'f', sym['S_BELL1']: 'b', sym['S_BELL2']: 'h'}.get(v, '') for v in a)
    assert 'hfbh' in a, a
    put(26, 120, 60, 60)
    [w.f('') for _ in range(20)]
    assert g.b('foe0', 1) == sym['S_BLIND0']
    w.f('_')
    [w.f('') for _ in range(4)]
    assert g.b('foe0', 3) == 120 and g.b('foe0', 11) == 0x44, 'it does not listen first'

def ends(w, put):
    """Each comes apart in its own time, hurts nobody as it does, and leaves nothing behind."""
    g = w.g
    buf = lambda: bytes(g.m[sym['BUF'] + i] for i in range(32 * 168))
    for kind, y in ((15, 128), (16, 64), (19, 128), (20, 100), (21, 128), (23, 128), (24, 128), (26, 70), (28, 128), (29, 60)):
        put(kind, 120, y, 60, 'O')
        g.put('foe0', 0)
        [w.f('') for _ in range(20)]
        clean = buf()
        g.put('foe0', kind)
        g.put('foe0', 120, 3)
        g.put('foe0', y, 5)
        g.put('foe0', 1, 28)
        g.put('hp', 5)
        g.put('dark', 9)
        g.put('foe0', sym['S_CRAB'], 1)
        g.put('orb0', 0)
        g.m[sym['shot0']] = 1 if kind == 24 else 3
        for o, v in ((3, 128), (5, y + 8), (10, 50), (6, 0), (7, 0), (8, 0), (9, 0)):
            g.put('shot0', v, o)
        n = low = 0
        for i in range(140):
            w.f('')
            if g.b('foe0') == sym['DEAD']:
                n += 1
                low = max(low, g.b('foe0', 5))
                if n == 1: g.put('hero', 112, 3)
        assert 20 < n < 90 and not g.b('foe0') and g.b('hp') == 5, (kind, n, g.b('foe0'), g.b('hp'))
        assert kind not in (16, 20, 26) or low > 120, (kind, low, 'it does not fall')
        g.put('hero', 60, 3)
        [w.f('') for _ in range(40)]
        assert buf()[32 * 40:32 * 168] == clean[32 * 40:32 * 168], (kind, 'something is left')

def contact(w, put):
    """Whoever hurts hurts whoever stays, again and again, and nobody is hurt at the door or by what is dark."""
    g = w.g
    for kind in (15, 16, 17, 20, 21, 24, 25, 26, 28):
        put(kind, 60 if kind == 17 else 120, 20 if kind == 16 else 128, 56 if kind == 17 else 116)
        g.put('hp', 9)
        g.put('maxhp', 9)
        g.put('dark', 50 * (kind in (20, 21)))  # her light would send them away
        hits = []
        for i in range(200):  # she goes back to it each time
            was = g.b('hp')
            x, h = g.b('foe0', 3), g.b('hero', 3)
            w.f('' if g.b('stun') or abs(x - h) < 3 else 'P' if x > h else 'O')
            if g.b('hp') < was: hits.append(i)
        assert len(hits) >= 2 and g.b('foe0'), (kind, hits)
        assert all(b - a >= 50 for a, b in zip(hits, hits[1:])), (kind, hits)
        g.put('maxhp', 5)
    # against a wall she is thrown over to the other side
    put(20, 40, 128, 40)
    for r in range(18):
        g.m[sym['CELL'] + r * 32 + 5] = 1
    g.put('foe0', 48, 3)
    n = 0
    while g.b('hp') == 5 and n < 9:
        w.f('')
        n += 1
    [w.f('') for _ in range(30)]
    assert g.b('hero', 3) > 56, ('she stays where it is', g.b('hero', 3))
    # what feels no flame stops it, but for an ember
    put(14, 140, 124, 60)
    w.f('')
    w.f('P_')
    seen = set()
    for _ in range(40):
        w.f('')
        if g.b('shot0') == 9: seen.add((g.b('shot0', 11), g.b('shot0', 3)))
    assert seen and all(i == 7 and x < 150 for i, x in seen), ('it goes through', seen)
    # at the door
    seen = 0
    for n in range(len(world.rooms)):
        g.visit(n, 100, 100)
        at = [(g.b(f'foe{i}', 3), g.b(f'foe{i}', 5)) for i in range(4) if g.b(f'foe{i}') in (15, 17, 21, 24)]
        for x, y in at[:1]:
            g.put('safe', 0)
            g.visit(n, x, y + 16 - TALL)
            assert g.b('safe') == 25, ('hurt at the door', world.names[n])
            seen += 1
    assert seen > 2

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
    assert foe(5) == FLOOR and a and seen, 'she does not sing'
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
    assert foe(3) < 170, 'it is deaf'
    # the flea: glows, leaps over whoever walks on, hits whoever stays, sleeps in the dark
    put(28, 120, 128, 56)
    run(3)
    n = 0
    while foe(11) != 0x44:
        run(1)
        n += 1
        assert n < 9, 'it does not wake'
    x = foe(3)
    run(8)
    assert foe(5) == 128, 'no warning'
    top = 128
    for _ in range(90):
        run(1)
        top = min(top, foe(5))
    assert 70 < top < 92 and foe(5) == 128 and foe(3) < 80, ('leap', top, foe(3), foe(5))
    assert g.b('hp') == 4, 'it misses who stands'
    put(28, 120, 128, 60)
    run(90, 'P')
    assert g.b('hp') == 5, 'it hits who runs under'
    put(28, 120, 128, 56)
    g.put('dark', 50)
    run(60)
    assert foe(3) == 120 and foe(5) == 128 and foe(11) == 4, 'it leaps in the dark'
    # the echo: goes where she went, stands when she stands, hurts who turns back
    put(29, 0, 0, 40)
    run(30, 'P')
    assert foe(1) == 255, 'too soon'
    run(56, 'P')
    x = foe(3)
    assert foe(1) != 255 and foe(5) == FLOOR and 100 < g.b('hero', 3) - x < 140, (x, g.b('hero', 3))
    run(60)
    x = foe(3)
    run(60)
    assert foe(3) == x and g.b('hp') == 5, 'it does not stand'
    n = 0
    while g.b('hp') == 5:
        run(1, 'O')
        n += 1
        assert n < 90, 'one walks through it'
    run(3)
    assert foe(1) == 255, 'it stays'
    # when the bell has rung they are wilder
    def rate(kind):
        put(kind, 200 if kind < 24 else 60, 128, 60, 'O')
        c = old = 0
        for _ in range(384):
            w.god = True
            g.put('safe', 20)  # no blow stops it
            run(1)
            v = g.b('foe0', 11) == (0x45 if kind == 19 else 0x46)
            c += v and not old
            old = v
        w.god = False
        return c
    calm = rate(19), rate(24)
    m = sym['M_CHOIR']
    g.put('marks', g.b('marks', m >> 3) | 1 << (m & 7), m >> 3)
    wild = rate(19), rate(24)
    assert calm[0] in (3, 4, 5) and calm[1] in (3, 4, 5) and wild[0] in (7, 8, 9) and wild[
        1] in (7, 8, 9), (calm, wild)
    g.put('marks', g.b('marks', m >> 3) & ~(1 << (m & 7)), m >> 3)
    print('the deeper ones sing, float, follow, fall, blow, throw, stare, listen, leap and follow')

def arms(w):
    """The ember is thrown, waits and bites; the gleam dazes; the dark hides; fire runs along a wick."""
    g = w.g
    w.f('')
    g.put('powers', 15)
    X, Y = 60, FLOOR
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
            g.put('foe0', 1, 7)
            g.put('foe0', life, 28)

    set()
    w.f('A')
    w.f('')
    assert not g.b('shot2') and not g.b('charge'), 'a tap is an ember'
    [w.f('A') for _ in range(18)]
    assert g.b('shot2') == 4 and g.b('charge') < 40
    w.f('')
    assert not g.b('shot2') and not g.b('charge'), 'thrown too soon'
    set()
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
    g.put('foe0', 21)
    g.put('foe0', x, 3)
    g.put('foe0', 128, 5)
    g.put('foe0', 1, 7)
    g.put('foe0', 9, 28)
    for _ in range(60):
        w.f('')
    assert g.b('foe0', 28) == 7 and g.b('shot2') != 3, ('it does not bite', g.b('foe0', 28))
    set()
    throw(w)
    for _ in range(170):
        w.f('')
    assert g.b('shot2') == 0, 'it burns for ever'
    set((21, X + 30, 128))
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
    set((19, X + 30, 128))
    w.f('F')
    w.f('')
    assert g.b('dark') and g.b('hero', 11) == 0x41
    w.f('')
    assert g.b('dark') and all(g.m[0x5800 + 23 * 32 + i] == 1
                               for i in range(26, 31)), 'sparks in the dark'
    for _ in range(140):
        w.f('')
        assert not any(g.b(o) == 1 for o in ('orb0', 'orb1', 'orb2')), 'it sees in the dark'
    set((19, X + 30, 128))
    w.f('_')
    assert not g.b('dark') and g.b('daze', 3) and g.b('shot0') == 1 and g.b(
        'hero', 11) == 0x47, 'no flare'
    set()
    w.f('F')
    w.f('')
    [w.f('A') for _ in range(6)]
    assert g.b('shot2') == 4 and not g.b('dark'), 'the ember does not light her lamp'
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
    assert g.m[cell(14, 15)] != 6, 'a flame does not light a wick'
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
    """The hero sinks on landing and rises, raises dust, goes dim when hurt and blinks after it."""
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
    gone = []
    g.put('safe', 50)
    for _ in range(60):
        w.f('')
        inks.append(g.b('hero', 11))
        gone.append(g.b('hero', 1) == 255)
    assert inks == [0x42] * 10 + [0x47] * 50, inks
    assert not any(gone[:10]) and not any(gone[50:]) and sum(gone) == 20, gone
    g.put('fanfare', 180)
    w.f('')
    assert g.b('hero', 1) == sym['S_AIMU']
    print('gestures')

def passing(w):
    """A turn, a stop after a run, a long fall, and getting up: each has its picture, for as long as it
    lasts, and none where the keys say otherwise."""
    from feel import place
    g = w.g
    w.god = False
    look = lambda: {v: n for n, v in sym.items() if n[:2] == 'S_' and 'SPARE' not in n}[g.b('hero', 1)][2:].removesuffix('_L')
    def after(*keys):
        r = []
        for k in keys:
            w.f(k)
            r.append(look())
        return r
    place(w, 16, FLOOR)
    [w.f('') for _ in range(5)]
    run = ['P'] * 20
    assert not {'TURN', 'SKID', 'KNEEL'} & set(after(*run))
    r = after(*['O'] * 6)
    assert r[:3] == ['TURN'] * 3 and 'RUN' in r[3], r
    place(w, 16, FLOOR)
    after(*['P'] * 8)
    assert 'SKID' not in after(*[''] * 6), 'a few steps are no run'
    place(w, 16, FLOOR)
    after(*run)
    assert [k[:4] for k in after(*[''] * 6)] == ['SKID'] * 4 + ['IDLE'] * 2
    place(w, 16, FLOOR)
    after(*run)
    after('')
    assert 'RUN' in after('P')[0], 'a key does not end the stop'
    def fall(h, k=''):
        place(w, 16, FLOOR)
        g.put('hero', FLOOR - h, 5)
        g.put('air', 1)
        while g.b('air'): w.f('')
        return [look()] + after(*[k] * 9)
    assert fall(80).count('KNEEL') == 8 and fall(80, 'P').count('KNEEL') == 1
    assert 'KNEEL' not in fall(56), 'she kneels for a small fall'
    place(w, 16, FLOOR)
    r = after('Q', *[''] * 50)
    assert 'KNEEL' not in r, 'she kneels after a jump'
    for over in (0, 1):
        yard(w)  # she came back to the room as it is
        [w.f('') for _ in range(30)]
        place(w, 16, FLOOR)
        g.put('hero', FLOOR - 40 * over, 5)
        g.put('hp', 0)
        g.put('over', 2)
        g.put('wait', 100)
        at, seen = [], []
        while g.b('over'):
            w.f('')
            seen.append(look())
            if g.b('ghost1') and g.b('over'): at.append((g.b('ghost1', 3), g.b('ghost1', 5)))
        assert at[0][0] == 33 and at[-1] == (49, FLOOR + TALL - 9), at
        assert [k for i, k in enumerate(seen[:-1]) if k != seen[i - 1]] == ['HURT', 'SUNK', 'FALLEN'], seen
    r = after(*[''] * 50)
    assert [k for i, k in enumerate(r) if i == 0 or k != r[i - 1]][:3] == ['FALLEN', 'SUNK', 'KNEEL'] and r[-1][:4] == 'IDLE', r
    g.put('rise', 40)
    w.f('P')
    assert not g.b('rise') and g.b('pace'), 'she lies and will not move'
    print('turns, stops, kneels, falls and gets up')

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
    for y, word in ((5, 'VIALS   0/5'), (7, 'KEEPERS 0/5')):
        assert text(g, y, 20, 11) == word, text(g, y, 20, 11)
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
                                   'urch1', 'bell0', 'bell1', 'boom0', 'boom1', 'boom2', 'boom3',
                                   'hit0', 'hit1', 'spin2', 'bell2'):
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
                small = H < 10
                o, W = (8, 8) if small else (0, 24)
                q = slice(x, x + W)
                want = np.zeros((H + 2, 256), bool)
                want[1:-1, q] = V[:, o:o + W]
                assert (a == want).all(), (k, left, x, 'pixels')
                assert not (b & ~want)[1:-1, q][M[:, o:o + W]].any() and b[0].all(
                ) and b[-1].all() and b[:, :max(0, x - 8)].all() and b[:, x + W + 8:].all(), (
                    k, left, x, 'mask')
                n += 1
    K = sym['KNEES']
    for k, (v, m) in A.items():  # on bent knees it loses the rows under the fold
        if v.shape[0] != TALL: continue
        for left in (0, 1):
            for x in (98, 100, 102, 104):
                for low in (1, 3, 5):
                    for i in range(32 * (TALL + 2)):
                        g.m[buf + 32 * 39 + i] = 0
                    g.put('squat', low)
                    g.m[h + 1] = sym_of('S_' + k.upper() + '_L' * left)
                    g.m[h + 3] = x
                    g.m[h + 5] = 40
                    g.r[8] = h >> 8
                    g.r[9] = h & 255
                    g.call('draw')
                    a = np.unpackbits(
                        np.array([g.m[buf + 32 * 40 + i] for i in range(32 * TALL)],
                                 'u1')).reshape(TALL, 256) > 0
                    V = v[:, ::-1] if left else v
                    want = np.zeros((TALL, 256), bool)
                    want[low:K + low, x:x + 24] = V[:K]
                    want[K + low:, x:x + 24] = V[K + low:]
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
    """One button: a tap shoots and up jumps; fire held, up aims, and long is an ember."""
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
    f('')
    f('u*', (0, -1))
    [f('u*') for _ in range(3)]
    assert g.b('air') == 0, 'a jump nobody asked for'
    f('u')
    assert g.b('air'), 'and then none at all'
    rest()
    g.put('powers', 2)
    f('*', (1, 0))
    [f('*') for _ in range(9)]
    f('*')
    assert g.b('dash') == 0
    f('')
    f('d')
    assert g.b('dash'), 'no dash'
    rest()
    top = []
    for i in range(40):
        w.f('u*' if 5 < i < 20 else 'u')
        top.append(Y())
    assert 46 <= FLOOR - min(top) <= 50, ('a shot cuts the jump', FLOOR - min(top))
    rest()
    g.put('powers', 4)
    [w.f('*') for _ in range(22)]
    assert g.b('charge') == 40 and g.b('shot2') == 4
    w.f('')
    assert not g.b('pad') and g.b('shot2') == 2
    print('one button is enough')

def leave(w):
    """T on the map asks, N and the game's keys stay, Y goes to the title as it was loaded."""
    import title
    g = w.g
    say = lambda: text(g, 19, 0, 11).strip()

    def type_(c):
        g.p.typed = c
        [g.to('map.draw') for _ in range(3)]
        g.p.typed = None
        g.to('map.draw')

    def pause():
        g.keys('E')
        g.to('map.draw')
        g.keys('')
        [g.to('map.draw') for _ in range(3)]
        assert say() == 'T QUIT'

    g.put('hp', 3)
    sp = g.r[12]
    was = g.pos
    pause()
    type_('Y')
    assert say() == 'T QUIT', 'gone without a question'
    type_('T')
    assert say() == 'QUIT? Y/N'
    type_('N')
    assert say() == 'T QUIT'
    type_('Y')
    type_('T')
    g.keys('_')
    g.to('main')
    g.keys('')
    [w.f('') for _ in range(9)]
    assert g.pos[:2] == was[:2] and g.b('hp') == 3, 'the game was lost'
    pause()
    type_('T')
    g.p.typed = 'Y'
    g.to('title')
    want = title.scr
    got = g.scr()
    assert got == want, sum(a != b for a, b in zip(got, want))
    [g.to('blink') for _ in range(50)]
    assert text(g, 22, 6, 20) == 'SPACE START   C CODE', text(g, 22, 6, 20)
    g.p.typed = None
    g.keys('_')
    g.to('main')
    g.keys('')
    [w.f('') for _ in range(5)]
    assert g.pos[0] == 0 and g.b('hp') == 5 and g.r[12] == sp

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
    # two that players wrote down on v1.0.0, near the end: they must go on working. Both
    # were lost, and the star must send them to Falena
    show = globals()['text']
    mid = sym['BOXH'] // 2 * 32 + sym['BOXW'] // 2
    for old, top in (('WPHUARSE9P4T8878999B', 9), ('4MF8AR6H9P4T8979999B', 15)):
        w.g = g = Game(False)
        g.to('title')
        g.to('title')
        g.p.typed = 'C'
        g.to('recall')
        g.p.typed = None
        g.to('recall.down')
        type_(g, old)
        assert g.b('powers') == 30 and g.b('maxhp') == top and all(
            g.mark(n) for n in ('falena', 'choir', 'snuff')) and not g.mark('falena2')
        g.keys('')
        [w.f('') for _ in range(4)]
        assert show(g, 23, 4, 5).strip() == f'{top}/{top}', show(g, 23, 4, 5)
        g.keys('E')
        g.to('map.draw')
        g.keys('')
        assert show(g, 5, 20, 11) == f'VIALS   {(top-5)//2}/5', 'the vials'
        star = set()
        for _ in range(100):
            g.to('map.draw')
            star.add(g.m[0x5800 + SEATS[room('THE LENS')] + mid])
        assert 0x47 in star, 'no star over THE LENS'
        print('an old code still works, with', show(g, 7, 20, 11).lower())
        g.keys('P')
        g.to('main')
        g.keys('')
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
    assert g.pos == (0, 32, FLOOR) and g.b('air') == 0, g.pos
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
    x, y = g.b('hero', 3) // 8 + 1, (g.b('hero', 5) + TALL // 2) // 8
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
    g.to('input')  # the key that turned the page is let go
    g.to('morning.key')
    at = [g.m[0x5800 + i] for i in range(768)]
    assert min(at) > 7, 'some night is left'
    print('morning came to', seen, 'rooms')

SEATS = [int(v) - 0x5800 for v in re.findall(r'^ dw (\d+)', open('map.inc').read(), re.M)]

def ghosts(w):
    """On a keyboard of bare wires three keys at the corners of a square press the fourth. What is held together in play presses nothing else that means something."""
    cell = {k: v for k, v in KEY.items() if k != 'A'}
    n = 0
    letters = product(('', 'O', 'P'), ('', 'W', 'D'),
                      ('', 'Q', '_', 'F', 'Q_'))
    arrows = product(('^', '^5', '^8'), ('', '7', '6'), ('', 'z', 'x', 'zx', '_'))
    for hand in map(''.join, chain(letters, arrows)):
        down = {cell[k] for k in hand}
        was = set()
        while was != down:
            was = set(down)
            down |= {(r, b) for r, q in was for p, b in was if (r, b) not in was and (p, q) in was}
        more = [k for k in cell if cell[k] in down and k not in hand]
        assert not more, (hand, 'presses', more)
        n += 1
    print(n, 'handfuls of keys press no other')
    g = w.g

    def does(k):
        g.keys(k)
        g.call('input')
        return g.b('pad'), g.b('aim')

    for a, b in (('^', ''), ('^5', 'O'), ('^8', 'P'), ('^7', 'W'), ('^6', 'D'), ('z', 'Q'),
                 ('x', '_'), ('^87zx', 'PWQ_'), ('6', 'O')):
        assert does(a) == does(b), (a, 'is not', b)
    print('the arrows do what the letters do')

def text(g, row, col, n):
    """The letters on the screen."""
    s = ''
    for c in range(col, col + n):
        b = [g.m[0x4000 + (row & 24) * 256 + (row & 7) * 32 + 256 * k + c] for k in range(8)]
        s += next((chr(i) for i in range(32, 128)
                   if [(v := g.m[0x3C00 + i * 8 + k]) | v >> 1 for k in range(8)] == b), '?')
    return s

def said(g):
    """What is on the row under the room, or nothing."""
    return text(g, 22, 8, 16).strip() if g.m[0x5800 + 22 * 32 + 8] & 7 else ''

def life(w):
    """One flame and a number: it burns low under a half, and beats red at the last."""
    g = w.g
    w.god = False
    ink = lambda r, c: g.m[0x5800 + r * 32 + c]
    for hp, top, want in ((5, 5, '5/5'), (3, 5, '3/5'), (2, 5, '2/5'), (9, 15, '9/15'),
                          (15, 15, '15/15'), (99, 99, '99/99'), (7, 9, '7/9')):
        g.put('hp', hp)
        g.put('maxhp', top)
        [w.f('') for _ in range(4)]
        assert text(g, 23, 4, 5).strip() == want, (text(g, 23, 4, 5), want)
        assert ink(23, 1) == ink(23, 4) == 0x47 and ink(22, 1) == (0x47 if hp > top // 2 else 1)
    g.put('hp', 1)
    seen = {(w.f(''), ink(23, 1))[1] for _ in range(100)}
    assert seen == {0x47, 0x42}, seen
    print('life is told in a number')

def story(w):
    """The star on the map stands where the next thing is, and the journey does them in that order."""
    g = w.g
    marks = [room(m) if m in world.names else sym['M_' + m.upper()] for m, _ in world.story[:-1]]

    def asked():
        g.keys('E')
        g.to('map.draw')
        g.keys('')
        star = set()
        for _ in range(100):
            g.to('map.draw')
            star |= {i for i in range(96, 640) if g.m[0x5800 + i] == 0x47}
        g.keys('_')
        g.to('main')
        g.keys('')
        w.f('')
        return star

    for i in range(8):
        g.put('marks', 0, i)
    w.f('')
    mid = sym['BOXH'] // 2 * 32 + sym['BOXW'] // 2
    for m, (_, name) in zip(marks + [None], world.story):
        n = room(name)
        assert SEATS[n] + mid in asked(), ('no star', name)
        if m is not None: g.put('marks', g.b('marks', m >> 3) | 1 << (m & 7), m >> 3)
    m = room('PITCH DARK')  # by the hidden door she has SNUFF and has not been there
    g.put('marks', g.b('marks', m >> 3) & ~(1 << (m & 7)), m >> 3)
    m = sym['M_FALENA2']
    g.put('marks', g.b('marks', m >> 3) & ~(1 << (m & 7)), m >> 3)
    for p, name in ((0, 'HOURGLASS'), (8, 'THE LENS')):
        g.put('powers', p)
        assert SEATS[room(name)] + mid in asked(), ('no star', name)
    print('the map tells where she is awaited')

def wardens(w):
    """The map shows each keeper where she has been, grey, then yellow; the one at the cliff only once it is there."""
    g = w.g

    def put(*l):
        for i in range(8):
            g.put('marks', 0, i)
        for m in l:
            v = room(m) if m in world.names else sym['M_' + m.upper()]
            g.put('marks', g.b('marks', v >> 3) | 1 << (v & 7), v >> 3)

    def inks():
        g.put('where', room('THE GATE'))
        g.keys('E')
        g.to('map.draw')
        g.keys('')
        g.to('map.draw')
        got = [g.m[0x5800 + SEATS[n] + sym['BOXH'] // 2 * 32] for n in (0, 12, 15, 20, 28)]
        g.keys('_')
        g.to('main')
        g.keys('')
        w.f('')
        return got

    w.f('')
    five = [world.names[n] for n in (0, 12, 15, 20, 28)]
    put()
    assert not any(k in (7, 0x46) for k in inks())
    put(*five)
    a = inks()
    assert a[0] not in (7, 0x46) and a[1:] == [7] * 4, a
    put(*five, 'snuff', 'k15', 'k20')
    assert inks() == [7, 7, 0x46, 0x46, 7]
    print('the keepers are on the map')

def follow(w):
    """From now on, what the star asks for is what comes next."""
    g = w.g
    todo = [room(m) if m in world.names else sym['M_' + m.upper()] for m, _ in world.story[:-1]]
    f = w.f

    def g_(k=''):
        f(k)
        while todo and g.b('marks', todo[0] >> 3) >> (todo[0] & 7) & 1:
            todo.pop(0)
        assert not any(g.b('marks', m >> 3) >> (m & 7) & 1 for m in todo), ('out of order', todo)

    w.f = g_
    return todo

def hints(w):
    """No room tells a key. Only the last says what is left to do."""
    g = w.g

    def at(name, powers, *marks, x=60, y=FLOOR):
        for i in range(8):
            g.put('marks', 0, i)
        for m in marks:
            v = room(m) if m in world.names else sym[m]
            g.put('marks', g.b('marks', v >> 3) | 1 << (v & 7), v >> 3)
        g.put('powers', powers)
        g.put('known', 0)
        g.visit(room(name), x, y)
        for _ in range(230):
            w.f('')
        return said(g)

    for want, *a in (('', 'THE CLIFF', 0), ('', "KEEPER'S HOUSE", 0, 'SHOT'), ('', 'THE HEART', 8),
                     ('ONLY YOURS BURNS', 'THE LANTERN', 8, 'THE CLIFF', 'M_RISE')):
        got = at(*a)
        assert got == want, (a, got, want)
    g.put('flee', 1)  # no time for it
    assert at('WICKWORKS', 4).startswith('RUN WEST')
    print('the rooms keep quiet')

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
        cold = (np.array([list(r) for r in world.rooms[n][2]]) == '^') & (n in world.blows)
        want = np.where(cold, 0, z[f'a{n}'])
        dots = np.where(np.kron(cold, np.ones((8, 8))) > 0, 0, z[f'b{n}'])
        see = np.ones((22, 32), bool)  # a statue that stands is painted in
        for y, l in enumerate(world.rooms[n][2]):
            for x, c in enumerate(l):
                if c in 'eg':
                    see[y - 2:y + 3, x - 1:x + 3] = 0
                    if world.when.get((n, c), '!')[0] == '!':
                        assert px[y * 8 + 16 - TALL:y * 8 + 16, x * 8 - 8:x * 8 + 16].sum() > 100 and (
                            at[y - 2:y + 3, x - 1:x + 3]
                            == 1).sum() >= 6 and not g.b('foe0') in (13, ), ('no statue', n)
        if n == room('THE HEART'):  # what is said there is written on the wall
            see[[10, 12], 13:23] = 0
        assert (px == dots)[np.kron(see, np.ones((8, 8))) > 0].all() and (
            at == want)[see].all(), ('not as painted', n, int((px != dots).sum()))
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
    g.visit(room('THE LANTERN'), 60, FLOOR)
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
    g.put('hero', 30 - TALL, 5)
    g.put('hero', 0xFB, 9)
    w.f('')
    assert g.b('where') == room('WEIGHT LANDING') and g.mark(
        'hatch'), 'the hatch does not open from below'
    g.visit(room('THE GATE'), 60, FLOOR)
    [w.f('') for _ in range(5)]
    g.put('stun', 9)
    g.put('pace', 64)
    g.put('over', 2)
    g.put('wait', 0)
    for v, n in zip((room('THE GATE') + 1, 60, FLOOR), ('camp', 'campx', 'campy')):
        g.put(n, v)
    [w.f('') for _ in range(20)]
    assert g.pos == (room('THE GATE'), 60, FLOOR), ('she wakes and slides', g.pos)
    # one corner was safe
    g.visit(room('THE LENS'), 224, FLOOR)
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
    g.visit(room('THE CLIFF'), 48, FLOOR)
    g.to('main.go')
    g.to('think')
    screen(g)
    g.to('main')
    g.visit(room('SALT TREE'), 184, 37)  # a lip of rock thinner than her steps let her in
    for i in range(20):
        w.f('P')
        body(g)
    # an ember over the top of the room fell on the stack
    g.visit(room('WICKWORKS'), 60, FLOOR)
    o = sym['shot2']
    for a, v in ((0, 2), (3, 146), (4, 0), (5, 1), (6, 0), (7, 3), (8, 0), (9, 1), (10, 60)):
        g.m[o + a] = v
    for i in range(20):
        w.f('')
        assert not g.m[o] or g.m[o + 5] < 176, ('an ember outside', g.m[o + 3], g.m[o + 5])
    print('old faults stay away')

def lairs(w):
    """A boss lets nobody out, but who cannot win may go; and there is a sign on the way in."""
    g = w.g

    def go(name, x, y, powers, *marks):
        for i in range(8):
            g.put('marks', 0, i)
        for m in marks:
            n = sym['M_' + m]
            g.put('marks', g.b('marks', n >> 3) | 1 << (n & 7), n >> 3)
        g.put('powers', powers)
        g.visit(room(name), x, y)
        g.put('flee', 0)
        for _ in range(12):
            w.f('')

    def out(key):
        r = g.b('where')
        for _ in range(130):
            g.put('hp', 5)
            w.f(key)
        return g.b('where') != r

    for name, x, key, powers, marks in (('THE LENS', 40, 'O', 12, ('FALENA', 'FLED')),
                                        ('NADIR', 40, 'O', 10, ('FALENA', 'FLED', 'CHOIR'))):
        go(name, x, FLOOR, powers, *marks)
        assert g.b('lair') and not out(key), (name, 'lets her out')
        go(name, x, FLOOR, 0, *marks)
        assert out(key), (name, 'keeps who cannot win')
    go('THE BELL', 40, FLOOR, 18)
    assert [g.m[sym['CELL'] + i] for i in (2, 7, 32 * 13)] == [14] * 3, 'the bell is open'
    go('THE BELL', 40, FLOOR, 18, 'CHOIR')
    assert g.m[sym['CELL'] + 2] == 0, 'shut for nothing'
    for name, x, col, mark in (('WICKWORKS', 40, 30, 'FALENA2'), ('NO FLOOR', 200, 0, 'FALENA2'),
                               ('THE GALLERY', 200, 8, 'CHOIR'), ('THE BOTTOM', 40, 30, 'FIRST')):
        row = 18 if col == 8 else 11
        for done in 0, 1:
            go(name, x, FLOOR, 0, 'FALENA', 'FLED', *[mark] * done)
            seen = set()
            for _ in range(96):
                w.f('')
                seen.add(g.m[0x5800 + row * 32 + col])
            assert seen == ({6} if done else {2, 0x42}), (name, done, seen)
    print('no way out of a boss, and a sign on the way in')

def sym_of(n):
    return IDS.get(n)

def part(k):
    w = new(k != 'play')
    g = w.g
    if k in ('aims', 'stick', 'feel', 'passing'): yard(w)
    if k == 'death': w.side('E', 'cliff')
    if k == 'dusk': w.side('E', 'leave the crash')
    if k == 'tunes':
        weight(w)
        heard(w)
        pulse(w)
        layers(w)
    if k == 'feel':
        from feel import feel
        feel(w)
    elif k != 'play': globals()[k](w)
    else:
        todo = follow(w)
        journey(w)
        assert g.b('over') == 1 and not todo, todo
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
                     'rides', 'arms', 'gestures', 'passing', 'air', 'gifts', 'shade', 'heart', 'keepers',
                     'walls', 'hollow', 'plain', 'night', 'medals', 'feasts', 'faults', 'ghosts', 'hints', 'prologue', 'chains', 'life',
                     'story', 'pages', 'wardens', 'leave', 'lairs'), 1)
    print('ok')
