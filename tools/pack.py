# Packs rooms, sprites and music into banks, in build.
import numpy as np, subprocess, os
from scipy.ndimage import distance_transform_edt as edt
from actors import A, WATCH, CHOIR, TURN, MOTH
from singer import SINGER, BELL
from first import FIRST, CROWN, SPEAR, NARROW, heads
import world, music, rock, title

os.chdir(world.DIR)
z = np.load('rooms.npz')

def zx0(d):
    open('q.bin', 'wb').write(d)
    subprocess.run([os.environ.get('ZX0', 'zx0'), '-f', 'q.bin'],
                   capture_output=True,
                   check=True)
    d = open('q.bin.zx0', 'rb').read()
    os.remove('q.bin')
    os.remove('q.bin.zx0')
    return d

# code ends the others: see the end of spectroid.asm
banks = {k: bytearray() for k in (0, 4, 6, 1, 3, 7)}
full = lambda b: {7: 0x2F00, 4: 0x2340, 3: 0x24C0, 6: 0x2000}.get(b, 16384)

def put(d, order):
    b = next(b for b in order if len(banks[b]) + len(d) <= full(b))
    a = 0xC000 + len(banks[b])
    banks[b] += d
    return b, a

f = open('data.inc', 'w')
tab = []
# no shifts
STILL = ('wing', 'ember', 'haste', 'tank', 'cape', 'snuff', 'salt', 'spin0', 'spin1', 'dust0',
         'dust1', 'dust2', 'sing', 'urch0', 'urch1', 'bell0', 'bell1', 'boom0', 'boom1', 'boom2', 'boom3', 'hit0', 'hit1',
         'spin2', 'bell2', *BELL, *(k for k in FIRST if k[:3] == 'anc'))
# no mirror
ONE = (*(k for k in STILL if k not in FIRST or k in NARROW), *CROWN, 'sang9', 'sang10', 'moth0', 'moth1', 'wheel', *CHOIR, 'crab',
       'drop', 'life', 'glow0', 'glow1', 'roll0', 'roll1', 'eyes', 'blind', 'flea0', 'flea1', 'front', 'claws', 'flea2', 'blind0', 'slit')
# drawn often: both sides kept, to save time
TWICE = ('idle', 'idle2', 'salt0', 'salt1', 'stove', 'open', 'shot', 'jump', 'fall')

num = {}

def name(n):
    # a number the game keeps for itself: see renew
    if len(tab) % 64 == 62:
        f.write(f'S_SPARE{len(tab)} EQU {len(tab)}\n')
        tab.append(tab[-1])
    f.write(f'S_{n.upper()} EQU {len(tab)}\n')
    num[n] = len(tab)
    assert len(tab) < 191

# the hero, but where she dives or flies: 16 wide, and her light two columns
SLIM = [k for k in A if A[k][0].shape == (world.TALL, 24) and k not in ('dash', 'sail')]

def spr(k, v, m, w, turn=None):
    h = v.shape[0]
    slim = k.removesuffix('_l') in SLIM
    left = k.endswith('_l')
    out = b''
    f3 = 16 * (w == 1) + 32 * slim + 64 * (slim and left)
    for s in range(1 if k in STILL else 4):
        if turn: v, m = turn(s)
        V = np.zeros((h, (w + 1) * 8), bool)
        M = V.copy()
        V[:, s * 2:s * 2 + w * 8] = v
        M[:, s * 2:s * 2 + w * 8] = m | v
        # the hero stands in the dark
        if h == world.TALL:
            c = np.zeros_like(M)
            if slim: c[:, 0 if left and s == 0 else 8:][:, :16] = 1
            else: c[:, (s > 1) * 8:(s > 1) * 8 + 24] = 1
            M |= c & (edt(~M, sampling=(1, .45)) < 8) | slim & (edt(~M) < 2.5)
        t = np.stack([np.packbits(~M, axis=1), np.packbits(V, axis=1)], -1)
        if w == 3:  # the empty column stays at home, if there is one
            e = 3 if s < 2 else 0
            if M[:, e * 8:e * 8 + 8].any():
                f3 |= 1 << s
                assert s
            else:
                t = np.delete(t, e, 1)
        out += t.tobytes()
    name(k)
    tab.append((*put(out, (6, 3) if k == 'sail' else (3, ) if k in BELL else (1, ) if k in ('sang9', 'sang10') else (3, 1) if k in SINGER else (1, 3) if k in FIRST or k in CROWN or k.removesuffix('_l') in FIRST else (0, 4, 6, 3)), h, f3))
    assert tab[-1][1] % 2 == 0

# the effects open every bank with a tune
for n, a in music.FX.items():
    f.write(f'sfx{n} EQU {0xC000+a}\n')
a = len(music.fxs)
PLAYER = 720  # room for sound.asm, between the effects and the tunes
t, at, notes, table = music.build(music.TUNES, 0xC000 + a + PLAYER)
banks[7] += music.fxs + bytes(PLAYER) + t + bytes(a + len(t) & 1)
print('tunes', len(t))
f.write(f'PLAYER EQU {0xC000+a}\nNOTES EQU {notes}\nTABLE EQU {table}\n')
for n in music.TUNES:
    f.write(f'T_{n.upper()} EQU {at[n]}\nB_{n.upper()} EQU 7\n')
BOSS = 32  # as in spectroid.asm
SMALL = ('dart0', 'dart1', 'wave', 'orb0', 'flash', 'spark', 'glow0', 'glow1', 'roll0', 'roll1', 'ember0', 'ember1', 'dust0', 'dust1',
         'dust2', 'drop', 'life', 'hit0', 'hit1', 'wing', 'ember', 'haste', 'tank', 'cape', 'snuff', *SPEAR)
# last, for the last bank is a slow one
RARE = ('sunk', 'fallen', 'flash', 'spark', 'glow0', 'glow1', 'roll0', 'roll1', 'ember0', 'ember1', 'dust0', 'dust1', 'dust2')
# what the creatures look like when they are about to
POSES = ('front', 'spin2', 'bell2', 'claws', 'open', 'flea2', 'blind0', 'slit')
for k in (*(k for k in A if k not in RARE), 'salt', 'salt0', 'salt1', 'moth0', 'moth1', 'spin0',
          'spin1', 'wheel', 'sing', 'urch0', 'urch1', 'crab', 'drop', 'bell0', 'bell1', 'stove',
          'eyes', 'blind', 'flea0', 'flea1', *CHOIR, *RARE, *SINGER, *BELL, *POSES, *FIRST, *CROWN, *SPEAR):
    v, m = (A | WATCH | CHOIR | SINGER | BELL | FIRST | CROWN | SPEAR)[k]
    if k in SMALL or k in CROWN:  # no lower than there is something: these are drawn every frame
        h = np.flatnonzero((v | m).any(1))[-1] + 1
        v, m = v[:h], m[:h]
    if k in SMALL: spr(k, v[:, 8:16], m[:, 8:16], 1)
    else:
        spr(k, v, m, 3, TURN.get(k))  # some turn or step as they go
        if k in TWICE:
            t = TURN.get(k)
            spr(k + '_l', v[:, ::-1], m[:, ::-1], 3,
                t and (lambda s: [q[:, ::-1] for q in t(-s & 3)]))  # the mirror of a step
        elif k not in ONE:
            name(k + '_l')
            b, a, h, w = tab[-1]
            tab.append((b, a, h, w | 128 | (w & 32) * 2))
wb, a = put(np.packbits(MOTH[0], axis=1).tobytes(), (6, ))
f.write(f'WING EQU {a}\nB_WING EQU {wb}\n')
# these follow one another by adding one
for k in ('dart1', 'boom1', 'boom2', 'boom3', 'hit1', 'glow1', 'roll1'):
    assert num[k] == num[k[:-1] + str(int(k[-1]) - 1)] + 1, k
for n, ks in ((2, [f'sang{i}' for i in range(10)]), (1, ('toll0', 'toll1', 'toll2')),
              (1, ('swing0', 'swing0_l', 'swing1', 'swing1_l', 'swing2', 'swing2_l'))):
    assert all(num[b] - num[a] == n for a, b in zip(ks, ks[1:])), ks
# she is 4 cells by 4: for each row which are not empty, which are hers by less
# than two thirds, so that what is behind stays, and those
at = []
for v in MOTH:
    d = b''
    for y in range(0, 32, 8):
        c = [np.packbits(v[y:y + 8, x:x + 8], axis=1).tobytes() for x in range(0, 32, 8)]
        s = np.maximum.accumulate(v[y:y + 8], 1) & np.maximum.accumulate(
            v[y:y + 8, ::-1], 1)[:, ::-1]
        edge = [s[:, x:x + 8].mean() < .6 for x in range(0, 32, 8)]
        d += bytes((sum(any(q) << 7 - i for i, q in enumerate(c)),
                    sum(e << 7 - i for i, e in enumerate(edge)))) + b''.join(
            q for q in c if any(q))
    at.append(put(d, (wb, ))[1])
f.write(f'HIDDEN EQU {put(bytes(144),(3,))[1]}\n')  # and what she hides
f.write('MOTHS: dw ' + ','.join(map(str, at)) + '\n')
open('heads.inc', 'w').write(heads())
# renew tells pictures apart by the low six bits of their number: whoever wears two must
# not have them 64 apart
for worn in ((*(k for k in A if A[k][0].shape == (world.TALL, 24)), 'idle_l'),
             ('flash', 'dart0', 'dart1', 'spark', 'glow0', 'glow1', 'ember0', 'ember1', 'hit0', 'hit1',
              'boom0', 'boom1', 'boom2', 'boom3'),
             *(('salt0', 'salt0_l', 'salt1', 'salt1_l', 'front'), ('salt', 'sing'), ('spin0', 'spin1', 'spin2'),
               ('crab', 'claws'), ('bell0', 'bell1', 'bell2'), ('stove', 'stove_l', 'open', 'open_l'),
               ('flea0', 'flea1', 'flea2'), ('blind', 'blind0'), ('eyes', 'slit')),
             ('dash', 'dust0', 'dust1', 'dust2', 'roll0', 'roll1')):
    low6 = {num[k] & 63 for k in worn}
    assert len(low6) == len(worn), ('two pictures look the same to renew', worn)
f.write('sprites:\n')
[f.write(f' db {b},{h}\n dw {a}\n db {w}\n') for b, a, h, w in tab]
cells = {
    ' ': 0, '#': 1, '=': 2, 'R': 3, 'B': 4, '^': 5, '~': 6, 'p': 15, 'L': 8, 'H': 9, 'X': 10,
    'Z': 11, 'N': 12, 'z': 7, '%': 13, '&': 13, 'S': 15
}
kinds = {c: i + 1
         for i, c in enumerate('swrdt__ikmy') if c != '_'}
OPEN = 63
LIT = 12
kinds |= dict(v=61,
              u=59,
              q=58,
              e=13,
              g=13,
              n=14,
              f=15,
              a=16,
              o=17,
              h=LIT,
              F=BOSS,
              C=BOSS + 1,
              I=BOSS + 2,
              **{str(i): 18 + i
                 for i in range(1, 9)})
kinds |= {'0': 28, '9': 29}
low = open('rooms.inc', 'w')
low.write(f'TALL EQU {world.TALL}\n')
# she begins on the first stone under the letter s
a = world.rooms[0][2]
y, x = next(((y, l.index('s')) for y, l in enumerate(a) if 's' in l), (15, 6))
low.write(f'STARTY EQU {next(k for k in range(y, 22) if a[k][x] == "#") * 8 - world.TALL}\n')
marks = {}
if world.GAME == 'spectroid':
    marks = {m: len(world.rooms) + i for i, m in enumerate(world.marks)}

NEVER = 63  # the mark that nothing sets

def mark(name):
    m = marks.setdefault(name, len(world.rooms) + len(marks))
    assert m < NEVER, 'too many marks'
    return m

def need(s):
    return bytes([(128 if s[0] == '!' else 64) | mark(s.lstrip('!'))])

rec = []
used = sorted({z[0] for z in world.zones})
packed = [zx0(rock.pack(k)) for k in used]
size = sum(map(len, packed)) + 2 * len(used)
SB = next(b for b in (6, 1, 3) if len(banks[b]) + size <= full(b))
stone = 0xC000 + len(banks[SB])
a = stone + 2 * len(used)
for d in packed:  # where each begins, and then all of them
    banks[SB] += bytes((a & 255, a >> 8))
    a += len(d)
banks[SB] += b''.join(packed)
low.write(f'STONE EQU {stone}\nB_STONE EQU {SB}\n')
for n in range(len(world.rooms)):
    bits, at = z[f'b{n}'], z[f'a{n}']
    art = world.rooms[n][2]
    cell = bytearray()
    th = bytearray()
    for y, r in enumerate(art):
        for x, c in enumerate(r):
            cell.append(cells['~'] if world.knot(n, x, y) else cells.get(c, 0))
            if c in kinds:
                # an item, until it is taken
                if c in 'wrdtvu': th += need('!snuff' if c == 'u' else f'!{c}{n}')
                elif (n, c) in world.when: th += need(world.when[n, c])
                if c == 'g':
                    if (n, c) in world.when: th = th[:-1]
                    a = need(world.when[n, c]) if (n, c) in world.when else b''
                    k = f'k{n}'
                    th += a + need(k) + bytes(
                        (kinds[c], x * 8 + 1, y * 8)) + a + need('!' + k) + bytes(
                            (kinds['m'], x * 8, y * 8)) + a + need('!' + k)
                if c == 'q':
                    th += need('rise') + bytes((LIT, x * 8 + 1, y * 8))
                    continue
                # bit 0: it lights the whole scene; bit 1: a rope is tied to it
                px = x * 8 + (c in 'mh' or c == 'y' and n in world.whole) + 2 * world.knot(n, x, y)
                if c in 'my':
                    m = world.gives[n, c]
                    th += need(m) + bytes((LIT, px, y * 8)) + need('!' + m)
                th += bytes((kinds[c], px, y * 8))
    if n == world.great:
        th += need('rise') + bytes((kinds['q'], 0, 0))  # wherever she stands there
    ways = world.ride(n)
    # 128: down there
    up, down = world.lift(n, 1), world.lift(n, 2)
    far = 128 | down if n in world.shaft else up if up is not None and up != world.near[n][
        0] else 0
    if ways: th += bytes((18, ways, far))
    if ways & 2:
        # the last that holds wins
        for m in world.holds.get(n, ()):
            th += need('!' + m) + bytes((18, ways & 1, 0))
    # shade and dusk follow the lamp
    if any(c in r for r in art for c in 'Nz'):
        th += bytes((60, 0, 0))
    if s := [(x, c) for r in art for x, c in enumerate(r) if c in '%&']:
        x, c = s[0]
        th += need('fled') + bytes((56, 31 if x else 1, 4 if c == '&' else 0))
    if n in world.signs:
        y, x = next((y, x) for y, r in enumerate(art) for x, c in enumerate(r) if c == 'S')
        th += need('!' + world.signs[n]) + bytes((55, 0x58 + y // 8, y * 32 + x & 255))
    if n in world.blows:
        ink = {int(at[y, x])
               for y, r in enumerate(art)
               for x, c in enumerate(r) if c == '^'} - {0x47}
        assert len(ink) == 1, (n, ink)
        th += need('!' + world.blows[n]) + bytes((62, *ink, 0))
    for m, (i, j) in world.glows.get(n, {}).items():
        assert i == 0x46 or (at == i).any()
        th += need(m) + bytes((57, i, j))
    for c, m in world.opens.get(n, {}).items():
        assert any(c in r for r in art)
        th += need(m) + bytes((OPEN, cells[c], 0))
    assert sum(c in 'kmy' for r in art for c in r) < 4, ('too many places', n)
    assert len(th) < 64, ('too many things', n)
    # the game lays the rock
    bits = bits & ~(np.kron(np.array([[c in rock.ROCK for c in r] for r in art]), np.ones(
        (8, 8))) > 0)
    pix = np.packbits(bits, axis=1).T.tobytes()
    rest = at.astype('uint8').tobytes() + bytes(cell) + bytes(th) + b'\xff'
    rec.append([zx0(pix), zx0(rest)])
print('rooms', sum(len(p) for p, _ in rec), sum(len(r) for _, r in rec),
      {k: len(v)
       for k, v in banks.items()})
jobs = sorted(((len(d), n, i) for n, r in enumerate(rec) for i, d in enumerate(r)),
              reverse=True)
for _, n, i in jobs:
    rec[n][i] = put(rec[n][i], (1, 3, 7, 6, 4, 0))
# the picture of the title once more, for who comes back to it
bank, at = put(zx0(title.scr), (1, 3, 7, 6, 4, 0))
f.write(f'PICTURE EQU {at}\nB_PICTURE EQU {bank}\n')
# the story in words: see leaf in room.asm
low.write(f'STORY EQU {int(bool(world.pages))}\n')
book = b''
for r, t in world.pages.items():
    l = t.split('\n')
    book += bytes([world.names.index(r) if r else len(world.rooms)])
    for y, s in enumerate(l, 10 - len(l)):
        assert len(s) < 32, s
        if s: book += bytes([y + max(0, y - 10 + len(l)), 16 - len(s) // 2, len(s)]) + s.encode()
    book += b'\0'
bank, at = put(zx0(book + b'\xff'), (7, 3, 6, 1, 4, 0))
f.write(f'PAGES EQU {at}\nB_PAGES EQU {bank}\n')
byte = lambda v: 255 if v is None else v
low.write('rooms:\n')
[low.write(f' db {p[0]}\n dw {p[1]}\n db {r[0]}\n dw {r[1]}\n') for p, r in rec]
low.write('names:\n')
[low.write(f' db "{s.center(16)}"\n') for s in world.names]
low.write('themes: db ' + ','.join(
    str(r[0] | 128 * any('k' in l for l in r[2]) | 64 * (n in world.haunted)) for n, r in zip(world.names, world.rooms)) + '\n')
low.write('zones:\n')
[
    low.write(
        f' db {used.index(s)},{c>>3&7|c&64},{need(world.reigns[n])[0] if n in world.reigns else 0},B_{t.upper()}\n dw T_{t.upper()}\n db {need(u[0])[0] if u else 0},{u[1] if u else 0}\n'
    ) for n, (s, t, c, *u) in enumerate(world.zones)
]
low.write(f'SHOT EQU {mark(world.shot) if world.shot else 0}\n')
# the map: boxes as large as fit
mw, mh = (max(p[i] for p in world.at) + 1 for i in (0, 1))
bw = min(5, 30 // mw - 1)
bh = min(3, 18 // mh - 1)
ox, oy = 16 - (mw * (bw + 1) - 1) // 2, 4 + (17 - mh * (bh + 1)) // 2
low.write(f'ROOMS EQU {len(world.rooms)}\nBOXW EQU {bw}\nBOXH EQU {bh}\n')
beside = lambda n, side, dx, dy: (m := world.near[n][side]) is not None and world.at[m] == (
    world.at[n][0] + dx, world.at[n][1] + dy)
chart = open('map.inc', 'w')
assert len(world.regions) == len(world.zones)
chart.write('regions:\n')
[chart.write(f' db "{s.center(16)}"\n') for s in world.regions]
chart.write('plan:\n')
for n, (x, y) in enumerate(world.at):
    doors = sum((beside(n, i, *d) and not world.secret(n, i)) << i
                for i, d in enumerate(((0, -1), (0, 1), (-1, 0), (1, 0))))
    lamp = any('k' in l for l in world.rooms[n][2])
    chart.write(f' dw {0x5800+(oy+y*(bh+1))*32+ox+x*(bw+1)}\n db {doors|lamp<<4}\n')
# the marks of what there is to find: the vials, then the keepers
for label, c in (('vials', 't'), ('keepers', 'g')):
    found = [mark((c if c == 't' else 'k') + str(n)) for n, r in enumerate(world.rooms)
             if any(c in l for l in r[2])]
    chart.write(f'{label}: db ' + ','.join(map(str, found or [0])) + f'\n{label.upper()} EQU {len(found)}\n')
# the last has a counterweight
chart.write(f'climb: db {",".join(map(str,world.climb[1:]))}\nCLIMB EQU {len(world.climb)-2}\n')
f.write('around:\n')
[f.write(f' db {",".join(str(byte(v)) for v in r)}\n') for r in world.near]
for m in ('falena', 'falena2', 'choir', 'first', 'fled', 'dim', 'salt', 'crust', 'wick'): mark(m)
for k, v in marks.items():
    low.write(f'M_{k.upper()} EQU {v}\n')
n, x, y = next(((n, r.index('q'), y) for n, (_, _, a) in enumerate(world.rooms)
                for y, r in enumerate(a) if 'q' in r), (255, 1, 1))
low.write(f'ASKS EQU {n}\nASKX EQU {x}\nASKY EQU {y}\n')
low.write(f'DIAL EQU {world.dial}\n')
low.write(
    f'GREAT EQU {world.great}\nDEEP EQU {world.climb[0]}\nFIRSTUP EQU {world.climb[1]}\nFLIGHT EQU {world.flight[0]}\nWICKS EQU 10\nROPES EQU 9\nDROPS EQU 12\nNADIR EQU 32\nTOP1 EQU 5\nTOP2 EQU 2\nTOP3 EQU 3\nHAVEN EQU {world.near[world.flight[1]][1]}\n'
)
low.close()
# a mark, or a room that has been seen, for that is a mark too
known = lambda m: world.names.index(m) if m in world.names else mark(m)
# where she is awaited, by what is not done yet; what the rooms say; the keepers
to = open('goals.inc', 'w')
to.write('goals:\n')
for m, r in world.story:
    to.write(f' db {255 if m is None else known(m) | 128 * (m in world.passed)},{world.names.index(r)}\n')
to.write('hints:\n')
words = {}
for r, p, a, b, *t in world.hints:
    t = tuple(t)
    at = words.setdefault(t, f'say{len(words)}')
    to.write(f' db {world.names.index(r)},{p},{known(a)},{NEVER if b is None else known(b)}\n dw {at}\n')
to.write(' db 255\n')
for t, at in words.items():
    to.write(f'{at}:\n')
    for l in t:
        to.write(f' db "{l.center(16)}",{int(l is not t[-1])}\n')
# the keepers on the map: its mark, its room, and what must be there for it to be shown
to.write('kept:\n')
for n, r in enumerate(world.rooms):
    if any('g' in l for l in r[2]):
        to.write(f' db {mark(f"k{n}")},{n},{mark(world.when[n, "g"]) if (n, "g") in world.when else n}\n')
to.write(' db 255\n')
to.close()
chart.close()
# what falls: a room, how many, and for each where she must be, the frames of warning, its place and its width
cue = open('events.inc', 'w')
cue.write('arches:')
for r in world.arches:
    yy, xx = np.mgrid[:y * 8, :256]
    d = abs(np.hypot(xx - x * 8 - 3.5, yy - y * 8) - r) < .8
    cells = np.argwhere(d.reshape(y, 8, 32, 8).any((1, 3)))
    cue.write(f' db {",".join(f"{b},{c}" for b, c in cells)},0\n')
cue.write('cues:\n')
for n, l in world.falls.items():
    cue.write(f' db {n},{len(l)}\n')
    for on, wait, x, y, w in l:
        row = world.rooms[n][2][y][x:x + w]
        assert w < 6 and wait < 128 and (all(
            world.rooms[n][2][k][x:x + w] == '#' * w
            for k in (1, 19)) if on == 1 else row in ('#' * w, '=' * w)), ('nothing to fall', n,
                                                                           x, y, w)
        cue.write(f' db {on},{wait},{x},{y},{w}\n')
cue.write(' db 255,0\n')
cue.close()
f.write('sine: db ' +
        ','.join(str(int(round(16 + 16 * np.sin(i * np.pi / 32)))) for i in range(64)) + '\n')
[f.write(f'; bank {b} {len(v)}\n') for b, v in banks.items()]
f.close()
for b in banks:
    assert len(banks[b]) <= full(b), b
    open(f'bank{b}.bin', 'wb').write(bytes(banks[b]).ljust(full(b), b'\0'))
    print('bank', b, len(banks[b]))
open('title.scr', 'wb').write(title.scr)
