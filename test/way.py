# Walks every room with the hero's own physics and proves the game can
# always be finished: from any place you can get to, there is a way on.
#   make check     takes for granted that an ember breaks a crust, that a shot
#                        lights a lamp it points at, and a cord; "make test" fires
#                        the real ones.
import sys, time, gc, numpy as np
from multiprocessing import Pool
import world, check
from robot import Plan, LEAP, RIBS, MID, LIFT
from world import TALL

POWER = {'w': 'wings', 'r': 'ember', 'd': 'gleam', 'v': 'sail', 'u': 'snuff', 'C': 'choir', 'I': 'first'}

def gains(n):
    """What there is to win in room n: letter, power or mark, place."""
    a = world.rooms[n][2]
    for y, l in enumerate(a):
        for x, c in enumerate(l):
            g = POWER.get(c) or world.gives.get((n, c)) or (world.when.get(
                (n, c), '')[1:] if c in 'FI' else None) or ('t' if c == 't' else None)
            # by a head from below
            if c == 'H' and world.opens.get(n, {}).get(c) == 'hatch' and world.rooms[n][2][(y + 1) % 22][x] == ' ':
                g = world.opens.get(n, {}).get(c)
            if c == 'F': yield c, 'falena', x * 8 + 4, y * 8 + 8  # she comes twice
            if c == 'y' and (w := cord(a, x,
                                       y)):  # at the end of a wick: any cell of it will do
                for i, j in w:
                    yield '~', g, i * 8 + 4, j * 8 + 4
            elif g:
                yield c, g, x * 8 + 4, y * 8 + (12 if c in check.ITEMS else 8)

def cord(a, x, y):
    """The cells of the wick that ends beside x,y."""
    w = set()
    todo = [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    while todo:
        i, j = todo.pop()
        if (i, j) not in w and 0 <= i < 32 and 0 <= j < 22 and a[j][i] == '~':
            w.add((i, j))
            todo += [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]
    return w

ALL = frozenset(g for n in range(len(world.rooms)) for _, g, _, _ in gains(n) if g != 't')
# what it takes to win them
NEEDS = {
    'falena': {'ember'}, 'falena2': {'falena', 'ember', 'snuff'}, 'first':
    {'sail', 'gleam', 'snuff'}
}

def there(n, c, p):
    m = world.when.get((n, 'y' if c == '~' else c))
    return not m or (m.lstrip('!') in p) != (m[0] == '!')

KIND = {'#': 1, '=': 2, 'R': 3, 'B': 4, '^': 5, 'L': 1, 'H': 1, 'X': 1, 'Z': 1, 'S': 1, 'p': 1}
# the last light; without it, no end yet
END = next((n for n, r in enumerate(world.rooms) if any('q' in l for l in r[2])), None)
SHAM = {'%': 0, '&': 4}  # false rock: true until she is out of Pendulum

class Room(Plan):
    def __init__(s, n, p, dark=0):
        s.wings = 'wings' in p
        s.sail = 'sail' in p
        o = world.opens.get(n, {})
        s.c = [
            0 if c in 'LHXZ' and o.get(c) in p else (0 if dark else 1) if c == 'N' else
            (2 if dark else 0) if c == 'z' else
            (SHAM[c] if 'falena' in p else 1) if c in SHAM else KIND.get(c, 0)
            for l in world.rooms[n][2] for c in l
        ]
        s.shade = {i for i, c in enumerate(c for l in world.rooms[n][2] for c in l) if c == 'N'}
        if n in world.blows and world.blows[n] not in p: s.c = [0 if c == 5 else c for c in s.c]
        if 'ember' in p: s.c = [0 if c == 3 else c for c in s.c]
        # a byte a pixel: this is asked millions of times
        big = np.zeros((256, 256), 'u1')
        big[:176] = np.kron(np.reshape(s.c, (22, 32)), np.ones((8, 8)))
        s.rock = np.isin(big, (1, 3, 4)).astype('u1').tobytes()

    def within(s, st):
        """Is she in the shade? Then the lamp stays out."""
        return any(((st[1] >> 8) + k >> 3) * 32 + (st[0] + i >> 3) in s.shade for i in (8, 15)
                   for k in range(3, TALL, 8))

    def hard(s, x, y):
        return s.rock[(y & 255) << 8 | x & 255]

    def dash(s, st, d):
        """Ten frames of three steps, and on until clear of a barrier; rock ends it."""
        x, yy = st[:2]
        y = yy >> 8
        left = 10
        while left:
            left -= 1
            for _ in range(3):
                fx = x + (18 if d > 0 else 5)
                if any(s.at(fx, y + k) in (1, 3) for k in RIBS):
                    return x, yy, 0, 1, st[4], 64 * d, 0, 0, 0
                if 0 <= x + 2 * d < 231: x += 2 * d
            if x == 0 or x >= 230: break
            if not left and 4 in (s.at(x + 8, y + TALL // 2), s.at(x + 16, y + TALL // 2)): left = 3
        return x, yy, 0, 1, st[4], 64 * d, 0, 0, 0

def out(st):
    x, yy, vy = st[:3]
    y = yy >> 8
    return 'W' if x == 0 else 'E' if x >= 230 else 'S' if y >= 176 - TALL else 'N' if y < 30 - TALL and vy < 0 else None

def into(side, st):
    x, yy, vy, air, was = st[:5]
    t = st[5:]
    return {
        'W': (226, yy, vy, air, was, *t), 'E': (4, yy, vy, air, was, *t), 'S':
        (x, 30 - TALL << 8, vy, air, was, *t), 'N': (x, 174 - TALL << 8, LEAP, air, was, *t)
    }[side]

def key(n, st, held, spent):
    return n, st[0] >> 2, st[1] >> 10, st[2] >> 8, st[3], held, spent

def flood(p, seeds):
    """Every state within reach of the seeds with powers p. Bit 0 of held is the jump key, bit 1 a lamp put out,
    which only counts in a room with shade or dusk: elsewhere she may light it as she likes.
    Gives the states, who leads to whom, those that touch a wanted thing, and the ways out used."""
    rooms = {}
    at = {}
    pred = []
    full = []
    todo = []
    hit = {}
    used = set()
    spots = {
        n: [
            q for q in gains(n)
            if q[1] not in p and NEEDS.get(q[1], set()) <= p and there(n, q[0], p) and
            (q[0] not in 'y~' or not world.shot or world.shot in p)
        ]
        for n in range(len(world.rooms))
    }

    def add(n, st, held, spent, frm):
        k = key(n, st, held, spent)
        i = at.get(k)
        if i is None:
            i = at[k] = len(full)
            full.append((n, st, held, spent))
            pred.append([])
            todo.append(i)
        if frm is not None: pred[i].append(frm)
        return i

    murk = {n
            for n, r in enumerate(world.rooms)
            if any(c in l for l in r[2] for c in 'Nz')} if 'snuff' in p else ()
    # the light there must be put out
    quiet = END is not None and any('q' in l for l in world.rooms[END][2])
    for s in seeds:
        add(*s, None)
    while todo:
        i = todo.pop()
        n, s0, held, spent = full[i]
        dark = held & 2
        if n == END and (not quiet or 'snuff' in p): hit.setdefault(('end', n), set()).add(i)
        for c, g, ix, iy in spots[n]:
            dx, dy = abs(s0[0] + 12 - ix), abs((s0[1] >> 8) + MID - iy)
            if c in 'FCI': hit.setdefault((g, n), set()).add(i)
            elif c == 'H':
                if dx < 5 and 0 <= (s0[1] >> 8) + 2 - iy < 6:
                    hit.setdefault((g, n), set()).add(i)
            elif dx < 10 and dy < MID + 4 or c in 'y~' and (
                    dy < 8 or dx < 8 and (c == '~' or iy < s0[1] >> 8)):
                hit.setdefault((g, n), set()).add(i)
        r = rooms.get((n, dark)) or rooms.setdefault((n, dark), Room(n, p, dark))
        near = check.near(n)
        # the counterweight takes her
        if world.ride(n) and s0[3] == 0 and s0[1] >> 8 == LIFT and 96 <= s0[0] <= 136:
            for way, side in ((1, 'N'), (2, 'S')):
                if world.ride(n) & way and (way == 1 or set(world.holds.get(n, ())) <= p):
                    world.lift(n, way) == near[side] and used.add((n, side))
                    add(world.lift(n, way), (s0[0], LIFT << 8, 0, 0, LIFT, 0, 0, 0, 0), False,
                        False, i)
        # the lamp, out or lit again
        if n in murk and not (dark and r.within(s0)): add(n, s0, held ^ 2, spent, i)
        for d in (1, -1, 0):
            for j in (0, 1, 2):
                if j == 2 and (dark or not d or spent or 'gleam' not in p): continue
                st = s0
                side = None
                if j == 2:
                    st = r.dash(st, d)
                    side = out(st)
                else:
                    for f in range(4):
                        st = r.tick(st, d, j, j and not held & 1 and f == 0)
                        side = out(st)
                        if side: break
                m = n
                if side:
                    if near[side] is None:
                        if side == 'S': continue  # check.py reports the hole
                    else:
                        used.add((n, side))
                        m = near[side]
                        st = into(side, st)
                for h in ((j == 1) | dark, ) if m == n else ((j == 1), (j == 1)
                                                             | 2) if m in murk else ((j == 1)
                                                                                     | 0, ):
                    add(m, st, h, bool(st[3]) and (spent or j == 2), i)
    return full, pred, hit, used

def back(pred, goal):
    seen = set(goal)
    todo = list(goal)
    while todo:
        for i in pred[todo.pop()]:
            if i not in seen:
                seen.add(i)
                todo.append(i)
    return seen

def name(n):
    return world.names[n]

def start():
    n, x, y = next((n, x, y) for n, r in enumerate(world.rooms) for y, l in enumerate(r[2])
                   for x, c in enumerate(l) if c == 's')
    return n, (x * 8 & 254, y * 8 << 8, 0, 1, y * 8, 0, 0, 0, 0), False, False

def one(p):
    """What powers p lead to, and what is wrong with them. The walk begins at the start of the game with them in
    hand: whoever found them on the way is somewhere on that walk too, for a power never closes anything."""
    bad = []
    new = set()
    gc.disable()  # millions of small tuples, no cycles
    full, pred, hit, used = flood(p, [start()])
    label = 'with ' + (' '.join(sorted(p)) or 'nothing')
    goals = set(hit.get(('end', END),
                        ())) if END is not None or p != ALL else set(range(len(full)))
    for (g, _), s in hit.items():
        if g in ALL:
            goals |= s
            new.add(p | {g})
    rooms = {f[0] for f in full}
    lead = [' '.join(q - p) for q in new] + ['the end'] * (('end', END) in hit)
    say = f'{label}: {len(full)} states, {len(rooms)} rooms, leads to {", ".join(sorted(lead)) or ("nowhere" if END is not None else "no end yet")}'
    if not goals: bad.append(f'{label} there is nowhere left to go')
    else:
        ok = back(pred, goals)
        lost = {(f[0], f[1][0] >> 3, (f[1][1] >> 8) + TALL - 1 >> 3)
                for i, f in enumerate(full) if i not in ok and f[1][3] == 0}
        for m in sorted({l[0] for l in lost}):
            bad.append(
                f'{label} you can be trapped in {name(m)} at cells {sorted(l[1:] for l in lost if l[0]==m)[:6]}'
            )
    if p == ALL and END is not None:  # before that a tank may wait for a power still to come
        for m, r in enumerate(world.rooms):
            if any('t' in l for l in r[2]) and len(back(pred, hit.get(('t', m),
                                                                      ()))) < len(full):
                bad.append(f'the tank in {name(m)} can be lost for good')
    return used, rooms, new, say, bad

def prove(say=print):
    """Powers only ever add up, so it is enough that each set of them leads on to a larger one, or to the end."""
    bad = []
    ways = {}
    been = set()
    todo = [frozenset()]
    seen = set(todo)
    with Pool() as pool:
        run = {p: pool.apply_async(one, (p, )) for p in (ALL, frozenset())}  # the longest first
        while todo:
            p = todo.pop(0)
            used, rooms, new, line, b = run[p].get()
            say(line)
            bad += b
            been |= rooms
            for u in used:
                ways.setdefault(u, []).append(p)
            for q in sorted(new - seen, key=sorted):
                seen.add(q)
                todo.append(q)
                run.setdefault(q, None) or run.update({q: pool.apply_async(one, (q, ))})
    for m in range(len(world.rooms)):
        if m not in been: bad.append(f'{name(m)} cannot be reached')
    for m in sorted(been - {END}):
        line = []
        for side, o in check.near(m).items():
            if o is None or not check.gaps(m)[side]: continue
            ps = ways.get((m, side))
            if not ps:
                (m,
                 side) in world.later or bad.append(f'{name(m)}: the way {side} is never used')
                continue
            least = [q for q in ps if not any(r < q for r in ps)]
            line.append(f'{side} {name(o)}' +
                        (f' ({" or ".join(" ".join(sorted(q)) for q in least)})' if frozenset(
                        ) not in least else ''))
        say(f'{name(m):16} {", ".join(line)}')
    return bad

if __name__ == '__main__':
    t = time.time()
    bad = prove()
    print(f'{time.time()-t:.0f} s')
    for b in bad:
        print('BAD ', b)
    if bad: sys.exit(1)
    print('it can always be finished' if END is not None else 'no traps; there is no end yet')
