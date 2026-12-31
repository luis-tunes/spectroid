# Checks what is drawn: shape of the rooms, doors that meet, things, colours.
import sys, numpy as np
import world, os

W, H = 32, 22
CELLS = ' #=RBLHXZ^~pNz%&'
ITEMS = 'wrdtvu'
FOES = 'lcegnfaoFCI1234567890'
THINGS = 'sikmyhq' + ITEMS + FOES
OPEN = {'moon'}  # backdrops allowed to be bright

def near(n):
    """The rooms next door."""
    return dict(zip('NSWE', world.near[n]))

def gaps(n):
    """The cells of each side one can go through."""
    a = world.rooms[n][2]
    f = lambda s: {i for i, c in enumerate(s) if c not in '#='}
    return dict(N=f(a[0]),
                S=f(a[H - 1]) - (set(range(13, 19)) if n in world.shaft else set()),
                W=f(l[0] for l in a),
                E=f(l[W - 1] for l in a))

def shape(n):
    a = world.rooms[n][2]
    if len(a) != H or any(len(l) != W for l in a):
        yield f'is not {W} by {H}'
        return
    for y, l in enumerate(a):
        for x, c in enumerate(l):
            if c not in CELLS + THINGS: yield f'unknown cell {c!r} at {x},{y}'
            elif c in FOES + ITEMS + 's' and x * 8 > 230:
                yield f'{c} at {x},{y} is off the edge'
            elif c == '~' and not (0 < x < W - 1 and 0 < y < H - 1):
                yield f'wick at {x},{y} is on the edge'
            elif c in '13560' and not (y + 2 < H and a[y + 2][x] in '#='):
                yield f'{c} at {x},{y} has no floor two rows down'
            elif c == 'c' and not any(a[k][x] in '#=' for k in range(y + 1, min(y + 3, H))):
                yield f'crawler at {x},{y} has no floor'
    t = ''.join(a)
    foes = sum(t.count(c) for c in FOES)
    items = sum(t.count(c) for c in ITEMS)
    if foes > 4: yield f'{foes} foes, room for 4'
    if items > 1: yield f'{items} items, room for 1'
    if sham := [(x, y) for y, l in enumerate(a) for x, c in enumerate(l) if c in '%&']:
        if len({a[y][x]
                for x, y in sham}) > 1 or sorted(sham) not in ([(x, y) for x in k
                                                                for y in range(13, 18)]
                                                               for k in ((0, 1), (30, 31))):
            yield 'false rock is one door, two by five, from row 13'
    if len(world.names[n]) > 16: yield 'name longer than 16'

def doors(n):
    g = gaps(n)
    for side, o in near(n).items():
        if o is None:
            # a sky may be open; only the bottom lets the hero fall out of the world
            if side == 'S' and g[side]:
                yield f'hole in the bottom at {min(g[side])}-{max(g[side])}, and nothing below'
            continue
        opp = gaps(o)[dict(N='S', S='N', W='E', E='W')[side]]
        if g[side] != opp:
            yield f'{side} side is open at {show(g[side])}, but {world.names[o]} at {show(opp)}'

def show(s):
    return f'{min(s)}-{max(s)}' if s else 'nowhere'

def colours(n, bits, at):
    a = world.rooms[n][2]
    back = world.rooms[n][1]
    for y in range(H):
        for x in range(W):
            v = int(at[y, x])
            ink, paper, lit, c = v & 7, v >> 3 & 7, v >> 6 & 1, a[y][x]
            any_ = bits[y * 8:y * 8 + 8, x * 8:x * 8 + 8].any()
            if v >> 7: yield f'flash at {x},{y}'
            # drawn on the wall, black on black until the lamp is out
            if v in (0, 0x40): continue
            if any_ and ink == paper: yield f'ink is paper at {x},{y}'
            if paper: yield f'paper {paper} at {x},{y}'
            if any_ and lit and back not in OPEN and c not in '#=RBLHXZ^~pNz%&' and not any(
                    'q' in r[max(x - 1, 0):x + 2] for r in a[y:y + 2]):
                yield f'bright scenery at {x},{y}'

def stands(n):
    """Cells of floor with room for the hero above."""
    a = world.rooms[n][2]
    for y in range(4, H):
        for x in range(1, W - 2):
            if any(a[y][k] in '#=' for k in (x, x + 1)) and not any(a[j][k] in '#RBLHXZ'
                                                                    for j in range(y - 4, y)
                                                                    for k in (x, x + 1)):
                yield x, y

def behind(n, bits, at):
    """How much of the scenery is lit behind the hero, at worst: share, x, y."""
    a = np.array([list(l) for l in world.rooms[n][2]])
    lum = bits * np.kron(np.where(at & 7, np.where(at & 64, 1, .6), 0), np.ones(
        (8, 8))) * np.kron(~np.isin(a, ('#', '=')), np.ones((8, 8)))
    return max(
        ((lum[y * 8 - 28:y * 8, x * 8 - 4:x * 8 + 20].mean(), x, y) for x, y in stands(n)),
        default=(0, 0, 0))

if __name__ == '__main__':
    bad = 0
    z = np.load(world.DIR + '/rooms.npz')
    worst = []
    for n in range(len(world.rooms)):
        e = list(shape(n))
        if not e:
            e = list(doors(n))
            b, at = z[f'b{n}'], z[f'a{n}']
            c = list(colours(n, b, at))
            e += c[:4] + ([f'and {len(c)-4} more cells'] if len(c) > 4 else [])
            worst.append((*behind(n, b, at), n))
        for m in e:
            print(f'BAD  {world.names[n]}: {m}')
            bad += 1
    for w, x, y, n in sorted(worst, reverse=True)[:4]:
        print(f'behind the hero: {w:.0%} lit in {world.names[n]} at {x},{y}')
    if bad: sys.exit(1)
    print(len(world.rooms), 'rooms well made')
