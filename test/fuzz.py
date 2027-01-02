# Plays the game badly: random keys, in every room, through every door, and looks for
# what must never happen.   make fuzz A="seconds seed"
import random, sys, time
from multiprocessing import Pool
from journey import *

SPRITES = [sym['hero'] + o * sym['OBJ'] for o in range(14)]

def slab(g, a, n):
    return g.m.memory[a >> 14][a & 0x3FFF:(a & 0x3FFF) + n]

CODE = (0x8000, sym['codeend'] - 0x8000)

def doors(n):
    """A place to come in by each side that is open, as leave would put her there."""
    import check
    gap = check.gaps(n)
    for side, m in check.near(n).items():
        c = sorted(gap[side])
        if m is None or not c: continue
        if side in 'WE': yield side, 4 if side == 'W' else 226, (max(c) + 1) * 8 - TALL, 0, 0
        else:
            yield side, (min(c) + max(
                c) + 1) * 4 - 12 & 254, 30 - TALL if side == 'N' else 174 - TALL, 1, 0 if side == 'N' else LEAP

def enter(g, n, x, y, air, vy):
    g.put('hero', vy & 255, 8)
    g.put('hero', vy >> 8 & 255, 9)
    g.visit(n, x, y)

class Bad(Exception):
    pass

class Hands(Port):
    """In the pause the game waits for a key: press and let go. And no frame lasts for ever."""
    turns = 0
    hung = ''

    def write_port(s, r, port, v, *a):
        Port.write_port(s, r, port, v, *a)
        if port & 0xC002 == 0xC000 and v == 10:  # once an interrupt
            s.turns += 1
            if s.turns > 20: s.down = set('E') if s.turns & 8 else set()
            if s.turns > 1500: raise Bad('the game hangs')

def boxes(g):
    s = set()
    for h in SPRITES:
        for c in (12, 20):
            x, y, n = (g.m[h + c + i] for i in range(3))
            if n:
                s |= {(r, k) for r in range(y // 8, (y + n + 7) // 8) for k in range(x, x + 5)}
    return s

def look(g):
    """The frame is what it says it is."""
    bg, buf = slab(g, 0x6000, 5632), slab(g, 0xA000, 5632)
    if bg != buf and not (g.b('lair') == LENS and g.b('beats')):
        # 8 is a spider's thread
        ok = boxes(g)
        d = {(i >> 8, i & 31)
             for i in range(5632)
             if bg[i] != buf[i] and (i >> 8, i & 31) not in ok and bg[i] ^ buf[i] != 8}
        if d: raise Bad(f'traces of a sprite in the room at {sorted(d)[:6]}')

ROWS = [(y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2 for y in range(176)]

# over the door of a boss, and it blinks
SIGNS = {n: {(y, x) for y, l in enumerate(r[2]) for x, c in enumerate(l) if c == 'S'}
         for n, r in enumerate(world.rooms)}

LENS = sym['BOSS']

def screen(g):
    """What was copied is all there is to see: call it between present and think."""
    buf = slab(g, 0xA000, 5632)
    scr = slab(g, 0x4000, 6912)
    if g.b('lair') == LENS and g.b('beats'): return  # Falena takes three frames to draw
    if g.b('fest') or g.b('mend'): return  # what is found, or saved, is told straight on the screen
    # 8 is a spider's thread
    d = {(y >> 3, x)
         for y, a in enumerate(ROWS) if scr[a:a + 32] != buf[y * 32:y * 32 + 32]
         for x in range(32) if scr[a + x] ^ buf[y * 32 + x] not in (0, 8)}
    if world.ride(g.b('where')): d -= {(y, x) for y in (16, 17) for x in (14, 17)}  # the arrows of the lift
    if d: raise Bad(f'the screen is not the room at {sorted(d)[:6]}')
    # light moves there
    # and the room is dark while a thing is held up
    if g.b('fest') or g.b('fall') < 72 or g.b('taper') or g.b('going') or g.b('lair'): return
    base = slab(g, sym['ABASE'], 704)
    cell = slab(g, sym['CELL'], 704)
    ok = boxes(g) | SIGNS.get(g.b('where'), set())
    # red warns that it falls; in the blasts and the glass there is light behind
    d = [(i >> 5, i & 31) for i in range(704)
         if scr[6144 + i] != base[i] and cell[i] != 5 and (i >> 5, i & 31) not in ok
         and not (g.b('flee') == 1 and (scr[6144 + i] & 0x38
                                        or scr[6144 + i] == 0x42 and cell[i] in (1, 2)))]
    if d: raise Bad(f'a colour is left on the screen at {d[:6]}')

def body(g):
    # shade is air in the dark, and a cord that burns is air too
    h = sym['hero']
    x, y = g.m[h + 3], g.m[h + 5]
    c = slab(g, sym['CELL'], 704)
    hard = lambda px, py: py < 176 and (v := c[
        (py >> 3) * 32 + (px >> 3)]) and (v in
                                          (1, 3) or v > 7 and v & 63 != 6 and not (v == 12 and g.b('dark')))
    if x > 231 or y > 188 - TALL: raise Bad(f'she is outside at {x},{y}')
    if g.b('ride') or g.b('over') or g.b('dash'): return
    if any(hard(x + a, y + b) for a in (8, 15) for b in (*RIBS[:-1], TALL - 2)):
        raise Bad(f'she is inside the rock at {x},{y}')

def bot(r):
    """Keys held for a while, the way people do, and sometimes the wrong ones."""
    way = r.choice('OP')
    left = {}
    pull = ''
    while True:
        if r.random() < .02: way = r.choice(('O', 'P', '', 'OP'))
        for k, p, lo, hi in (('Q', .05, 1, 40), ('_', .06, 1, 6), ('A', .01, 1, 40),
                             ('S', .01, 1, 3), ('F', .006, 1, 3), ('W', .01, 2, 40),
                             ('D', .015, 2, 40),
                             ('E', .0006, 1, 2)):
            if k not in left and r.random() < p: left[k] = r.randint(lo, hi)
        if r.random() < .05:
            pull = r.choice(('', '', 'l', 'r', 'u', 'd', 'ru', 'ld')) + r.choice('* ')
        yield way + ''.join(left) + pull
        left = {k: v - 1 for k, v in left.items() if v > 1}

def play(seed):
    r = random.Random(seed)
    w = new()
    g = w.g
    free = False
    deep = 0
    stick = r.random() < .3
    g.put('kempston', stick)
    g.p = Hands(g.z)
    g.z.set_tracer(g.p)
    g.p.out7ffd = 16
    g.p.stick = stick
    f0 = slab(g, *CODE)
    bad = []
    stat = {}
    sp = g.r[12]
    keys = bot(r)
    n, (side, x, y, air, vy) = r.choice(PLACES)
    P = r.choice((0, 4, 4, 20, 22, 30, 31))
    g.put('powers', P)
    k = r.randrange(1, len(STORY) + 1)
    for m in STORY[:k]:
        v = sym['M_' + m.upper()]
        g.put('marks', g.b('marks', v >> 3) | 1 << (v & 7), v >> 3)
    w.god = r.random() < .7
    hist = []
    tag = f'seed {seed} from {world.names[n]} {side} powers {P}'
    try:
        enter(g, n, x, y, air, vy)
        was = g.b('where')
        for i in range(FRAMES):
            k = next(keys)
            hist.append(k)
            if w.god: g.put('hp', max(g.b('hp'), 3))
            g.keys(k)
            g.p.turns = 0
            g.to('main.go')
            t = g.r[25]
            if i % 8 == 4 and not g.b('over') and not g.b('ride') and g.b('where') == was:
                g.to('think')
                screen(g)
            g.to('main')
            t = g.r[25] - t
            w.n += 1
            if g.r[12] != sp: raise Bad(f'the stack moved {g.r[12]-sp}')
            at = g.b('where')
            s = stat.setdefault(at, [0, 0, 0])
            s[0] += 1
            if at == was and 'E' not in k and t < 200000:
                s[1] += t > 70908
                s[2] = max(s[2], t)
            came = at != was
            was = at
            try:
                body(g)
                free = True
                deep = 0
            except Bad:
                deep += 1
                # a door still shut: she could not have come this way
                if not free or g.b('lair') and not 15 < g.b('hero', 3) < 216 or came and (
                        g.b('hero', 3) in (4, 226) or at == room('GREAT COG')
                                         and g.b('hero', 5) > 168 - TALL and not g.mark('crust')):
                    break
                if deep > 25: raise
            if i % 8 == 0 and not g.b('over'): look(g)
            if g.b('hp') > g.b('maxhp') and not w.god: raise Bad('more life than she can have')
    except Bad as e:
        bad.append(
            (str(e), f'{tag} frame {len(hist)} in {world.names[g.b("where")]} at {g.pos[1:]}',
             seed))
    c = slab(g, *CODE)
    return bad, {0x8000 + i for i in range(CODE[1]) if c[i] != f0[i]}, stat

# in the order things happen
STORY = 'lamp house crust wick falena fled hatch salt choir furnace snuff'.split()
FRAMES = 1500
PLACES = [(n, d) for n in range(len(world.rooms)) for d in doors(n)]
if __name__ == '__main__':
    secs = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    Game()
    t = time.time()
    n = 0
    found = {}
    code = set()
    stat = {}
    with Pool() as p:
        for bad, c, s in p.imap_unordered(play, range(first, first + 100000)):
            n += 1
            code |= c
            for e, where, seed in bad:
                found.setdefault(e.split(' at ')[0], []).append((e, where))
            for k, (a, b, m) in s.items():
                q = stat.setdefault(k, [0, 0, 0])
                q[0] += a
                q[1] += b
                q[2] = max(q[2], m)
            if time.time() - t > secs:
                p.terminate()
                break
    print(n, 'plays,', n * FRAMES // 3000, 'minutes of game')
    names = sorted((v, k) for k, v in sym.items() if 0x8000 <= v < sym['codeend'])
    import bisect
    print('code written:',
          sorted({names[bisect.bisect_right(names, (a, '~')) - 1][1]
                  for a in code}))
    for k, (a, b, m) in sorted(stat.items(), key=lambda q: -q[1][1] / q[1][0])[:12]:
        print(f'{world.names[k]:16} late {100*b/a:5.1f}%  worst {m}')
    for e, l in sorted(found.items(), key=lambda q: -len(q[1])):
        print('BAD', len(l), e)
        [print('    ', *q, sep=' | ') for q in l[:4]]
    sys.exit(bool(found))
