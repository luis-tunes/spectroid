# Every tune and effect. A tune is notes on a grid, three voices of the AY-3-8912,
# sixteen steps a bar and six frames a step. How a note sounds is an instrument.
import numpy as np

CLK = 1773400
T = 6
BAR = 16 * T
N = {
    n: i
    for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])
}

def nt(s):
    return 12 * (int(s[-1]) + 1) + N[s[:-1]]

def tp(m):
    return min(round(CLK / 16 / 440 / 2**((m - 69) / 12)), 4095)

LOW = 24  # note 0 is C1

# ---- instruments: a byte a frame, volume in the low half. 16: noise, its period follows.
# 32: no tone. 64: pitch follows: 1 to 7 lower by period>>n, 9 to 15 higher, 0 true;
# where there is no note it is the period itself, over 8.
# 128+n: rest n frames. 192+n: back n bytes. 255: the envelope buzzes, tuned to the note.
def F(v, p=None, n=None, tone=1):
    return bytes([v | 16 * (n is not None) | 32 * (not tone) | 64 * (p is not None)] +
                 [x for x in (n, p) if x is not None])

def H(n):
    return bytes([128 + n])

def back(*f):
    return b''.join(f) + bytes([192 + len(b''.join(f)) + 1])

def fall(v, n, to=0):
    return b''.join(F(x) + H(n - 1) for x in range(v, to, -1)) + STAY

STAY = F(0) + back(H(63))

def vib(v, n, a, b):
    return (F(v, n), H(a), F(v, 0), H(b), F(v, n + 8), H(a), F(v, 0), H(b))

INS = dict(
    off=STAY,
    buzz=b'\xff' + back(H(63)),
    sub=fall(15, 5),  # a pulse, felt more than heard
    drone=back(F(14), H(11), F(15), H(47), F(14), H(23), F(13), H(11)),
    thump=b''.join(F(15 - k // 2, p)
                   for k, p in enumerate((25, 52, 100, 162, 219, 255))) + STAY,
    crack=b''.join(
        F(15 - k * 4 // 3, (47, 75, 102)[k] if k < 3 else None, 5 + k, k < 3)
        for k in range(10)) + STAY,
    hat=F(15, None, 1, 0) + F(11, None, 1, 0) + STAY,
    blow=b''.join(
        F(15 - k * 2, 88 + k * 68 if k < 3 else None, min(18 + k * 3, 31), k < 3) + H(2)
        for k in range(8)) + STAY,
    clank=b''.join(
        F(15 - k -
          (k > 4), (11, 17, 8)[k % 3], 2 + k) if k < 5 else F(15 - k -
                                                              (k > 4), (11, 17, 8)[k % 3])
        for k in range(10)) + STAY,
    tick=F(15, 7, 2) + F(12) + F(9) + F(6) + STAY,
    tock=F(15, 11, 2) + F(12) + F(9) + F(6) + STAY,
    pick=F(15) + H(1) + F(11) + H(3) + STAY,
    bell=fall(15, 4),
    cog=F(15) + H(5) + F(12) + H(5) + F(9) + H(5) + STAY,
    wing=b''.join(F(15 - k // 2, 12 * (k % 2)) + H(2) for k in range(6)) + STAY,
    drop=F(15, 2) + F(14, 3) + F(13, 0) + F(12, 11) + b''.join(F(x) for x in range(11, 6, -1)) +
    STAY,
    rise=b''.join(F(x, None, 31 - x * 2 + 16, 0) + H(6) for x in range(9, 16)) + back(H(63)),
    fade=b''.join(F(x, None, min(31 - x * 2 + 16, 31), 0) + H(6)
                  for x in range(15, 8, -1)) + STAY,
    lead=F(14, 4) + F(14, 5) + F(15, 0) + F(14) + H(6) + F(13) + H(1) +
    back(F(13, 7), F(13, 6), H(1), F(13, 0), F(13, 15), F(13, 14), H(1), F(13, 0)),
    voice=F(11) + F(13) + F(15) + H(17) + b''.join(vib(14, 7, 2, 1)) * 2 +
    back(*vib(13, 7, 2, 1)),
    echo=b''.join(F(v) + H(n)
                  for v, n in ((10, 9), (9, 7), (7, 9), (6, 7), (4, 6), (2, 6))) + STAY)
ID = {n: i for i, n in enumerate(INS)}
HIT = {'off', 'thump', 'crack', 'hat', 'blow', 'clank', 'tick', 'tock', 'rise',
       'fade'}  # no note

# ---- writing it down. What is written later wins.
class Bar:
    def __init__(s):
        s.ev = [[None] * 16 for _ in range(3)]

song = []

def bar():
    b = Bar()
    song.append(b)
    return b

def put(b, c, s, i, m=None, v=15):
    b.ev[c][s] = (i, m, max(0, min(15 - v, 15)))

def bass(b, root, pat, i='buzz', v=15):
    for s, c in enumerate(pat):
        if c != '.': put(b, 0, s, i, root + dict(x=0, o=12).get(c, 7), v)

def throb(b, root, pat, v=9):
    bass(b, root, pat, 'sub', v)

def under(b, root, v=9):
    put(b, 0, 0, 'drone', root, v)

def thump(b, steps):
    """A kick with a floor under it. The bass comes back when it is over."""
    for s in steps:
        was = next((e for e in b.ev[0][s::-1] if e), ('off', None, 0))
        put(b, 0, s, 'thump')
        if s < 15 and not b.ev[0][s + 1]: b.ev[0][s + 1] = was

def drum(b, i, steps, v=15, room=0):
    for s in steps:
        put(b, 1, s, i, None, v)
        if room and s < 15 and b.ev[1][s + 1] and b.ev[1][s + 1][0] == 'pick':
            b.ev[1][s + 1] = None

def crack(b, steps, v=15):
    drum(b, 'crack', steps, v, 1)

def hat(b, steps, v=8):
    drum(b, 'hat', steps, v)

def blow(b, steps, v=15):
    drum(b, 'blow', steps, v, 1)

def clank(b, steps, v=12):
    drum(b, 'clank', steps, v, 1)

def tick(b, steps, v=11):
    for n, s in enumerate(steps):
        put(b, 1, s, ('tick', 'tock')[n % 2], None, v)

def gust(b, v=6, way='both'):
    if way != 'down': put(b, 1, 0 if way == 'both' else 8, 'rise', None, v)
    if way != 'up': put(b, 1, 8 if way == 'both' else 0, 'fade', None, v)

def pick(b, ch, pat, v):
    for s in range(16):
        c = pat[s % len(pat)]
        put(b, 1, s, 'pick', ch[c % 3] + c // 3 * 12, v)

def harp(b, notes, v=9, c=1):
    for s, m in notes:
        put(b, c, s, 'bell', m, v)

def ask(b, notes, v=12):
    harp(b, [(s, nt(n)) for s, n in zip((0, 3, 6), notes)], v, 2)

def wings(b, m, v):
    for k in 0, 1, 2:
        put(b, 1, k * 3, 'wing', m, v + k * 2)
    put(b, 1, 8, 'off')

def water(b, s, n):
    for d, w in ((0, 0), (2, 4), (5, 7)):
        if s + d < 16: put(b, 2, s + d, 'drop', nt(n), 10 - w)

def play(bars, line, i, v):
    t = 0
    last = None
    for tok in line.split():
        n, l = tok.split(':')
        b = bars[t // 16] if t < len(bars) * 16 else None
        if n != '-':
            last = nt(n)
            put(b, 2, t % 16, i, last, v)
        elif i == 'voice' and last:
            put(b, 2, t % 16, 'echo', last, v)
            last = None
        else:
            put(b, 2, t % 16, 'off')
        t += int(l)

def sing(bars, line, v=11):
    play(bars, line, 'voice', v)  # where it rests, its echo is heard

def lead(b, line, v=13):
    play([b], line, 'lead', v)

def done():
    global song
    s, song = song, []
    return s

# Every zone opens with the same question, in the rhythm of the light: fifth, ninth, tenth.
# It is only answered when something is found, and at the end. Alva's theme is A E D F E in
# that rhythm, and its last note hangs. Every tune is made of the two. No zone has a major
# chord: the roots go by half steps, by the tritone, and to the minor on the sixth.
SIGNAL = 'x..x..x.........'
ROLL = [0, 3, 2, 4, 3, 5, 4, 2]
UPDN = [0, 2, 3, 4, 5, 4, 3, 2]
# ---- before the lamp: no music, only wind and water
for v, way, hum, w in ((6, 'up', 0, ()), (8, 'down', 40, (6, 'E6')), (6, 'down', 40, ()),
                       (3, 'up', 0, (2, 'B6')), (9, 'up', 40, ()), (9, 'down', 41, (4, 'E6')),
                       (3, 'down', 41, ()), (3, 'both', 0, (9, 'C7'))):
    b = bar()
    gust(b, v, way)
    under(b, hum, v - 3) if hum else put(b, 0, 0, 'off')
    if w: water(b, *w)
wind = done()

# ---- the watch, in A minor. A pulse in the dark that gathers a beat, and is alone again.
chord = dict(A=(33, 57, 64, 65),
             F=(29, 53, 56, 60),
             e=(27, 51, 57, 58),
             b=(34, 53, 58, 64),
             E=(28, 52, 53, 59))
for i, c in enumerate('AAAAAAFFAAeEAAFFAAbEAA..'):
    b = bar()
    if c == '.':
        put(b, 0, 0, 'off')
        gust(b, 4) if i < 23 else water(b, 4, 'E5')
        continue
    r, x, y, z = chord[c]
    if i < 4 or i > 19 or i == 11:
        throb(b, r, SIGNAL, 14 if i == 11 else 8 if i > 19 else 11)
        if i == 11: blow(b, (0, 3, 6), 13)
        elif i % 2: gust(b, 6)
    elif i < 12:
        throb(b, r + 12 * (r < 28), 'x..x..x.........', 13)
        harp(b, ((8, x), (11, z), (14, y)), 8)
    else:
        bass(b, r, 'x..x..x...x..xx.' if i % 2 else 'x..x..x.........')
        harp(b, ((2, x), (8, z), (10, y)), 9)
        thump(b, (0, 6) if i < 16 else (0, 3, 6, 10))
        crack(b, (12, ), 12 if i < 16 else 14)
sing(song[0:4], 'E4:3 B4:3 C5:6 -:4', 9)
sing(
    song[4:12],
    'A3:6 E4:10 D4:6 D#4:6 -:4 C4:6 G#4:10 G4:12 -:4 A3:6 E4:10 F4:12 -:4 A4:6 G4:4 D#4:6 F4:6 E4:6 -:4',
    13)
sing(
    song[12:22],
    'A4:6 E4:4 C4:6 D#4:12 -:4 C5:6 G#4:10 G4:12 -:4 E5:6 C5:4 A4:6 D#5:12 -:4 D5:6 A#4:4 E4:6 F4:6 E4:10 E4:3 B4:3 C5:6 -:4 -:16',
    14)
watch = done()

# ---- the pendulum, in C minor. A clock that counts again: the tick in fours, the wheels in threes.
def wheel(b, i, ch, v):
    """A note every three steps, over the bar line, so it meets the tick every third bar."""
    for s in range(-(i * 16) % 3, 16, 3):
        put(b, 1, s, 'cog', (ch[0], ch[2], ch[1], ch[2])[(i * 16 + s) // 3 % 4], v)

teeth = dict(C=(36, (48, 54, 55)),
             A=(32, (47, 51, 56)),
             G=(31, (47, 50, 56)),
             F=(29, (48, 53, 56)),
             D=(37, (49, 55, 56)))
for i, c in enumerate('CCCCCCAGCFAGCAFGCDAG....'):
    b = bar()
    if i > 19:  # the weight stops, and starts again
        tick(b, (0, 8), (13, 11, 9, 13)[i - 20])
        if i < 21: under(b, 36, 8)
        elif i < 23: put(b, 0, 0, 'off')
        else:
            throb(b, 31, '........x...x.xx', 14)
            crack(b, (12, 14, 15), 12)
        continue
    r, ch = teeth[c]
    if i: wheel(b, i, ch, 6 + min(i, 3) if i < 12 else 10)
    if i > 11:
        bass(b, r, ('x..xx.x.x..xx.xo', 'x..xx.x.x.xxx.oo')[i % 2])
        thump(b, (0, 6, 8, 14) if i % 2 else (0, 6, 8))
        hat(b, (2, 10), 8)
        crack(b, (4, 12), 14)
    elif i > 3:
        throb(b, r + 12 * (r < 30), 'x..xx.x.x..xx.x.', 13)
        thump(b, (0, 8)) if i > 7 else None
    elif i > 1:
        throb(b, r, 'x.......x.......', 11)
    tick(b, (0, 8) if i < 12 else (0, ), 12 + (i > 11))
    if i in (11, 19): crack(b, (10, 12, 14, 15), 13)
sing(song[0:4], 'G4:3 D5:3 D#5:6 -:4', 10)
sing(
    song[4:21],
    'C4:6 G4:10 F#4:12 -:4 D#4:6 B4:10 G#4:12 -:4 G4:6 D#4:4 C4:6 C4:6 G#4:10 B4:6 A#4:4 D#4:6 B3:12 -:4 '
    'C5:6 G4:10 B4:6 D#5:10 C5:6 G#4:10 F4:6 D4:4 G#4:6 G4:10 F#4:6 G4:6 C#5:10 B4:6 G#4:4 D#4:6 F4:6 D4:4 B3:6 -:16',
    14)
pendulum = done()

# ---- Falena, in D minor. Alva's theme backwards, slow: A Bb G A D. It is hers too.
# Three wingbeats on the signal, a hole in the dark, and the blow on step 10. The fight counts
# its bars, so nothing comes in before or after its time: bar 0 the lens, bar 1 she comes, then round.
b = bar()
ask(b, ('A4', 'E5', 'F5'), 8)
b = bar()
throb(b, 26, 'x...............', 12)
put(b, 0, 8, 'off')
wings(b, 62, 3)
crack(b, (10, ), 9)
for i, (r, m, l) in enumerate(
    ((38, 62, 'A4:8 -:2 A#4:3 G4:3'), (38, 62, 'A4:8 -:2 D5:6'), (34, 65,
                                                                  'F5:8 -:2 D5:3 A#4:3'),
     (33, 64, 'A4:8 -:2 C#5:6'), (38, 69, 'A5:8 -:2 A#5:3 G5:3'), (39, 70, 'A#5:8 -:2 G5:6'),
     (31, 67, 'D6:8 -:2 A#5:3 G5:3'), (33, 69, 'E6:8 -:2 C#6:3 E6:3'))):
    b = bar()
    bass(b, r, 'x..x..x...x.xoxx')
    put(b, 0, 8, 'off')
    wings(b, m, 5 + i // 4 * 2)
    thump(b, (0, 3, 6, 10, 13))
    hat(b, (12, ), 9)
    crack(b, (10, 14) if i % 4 < 3 else (10, 12, 13, 14, 15))
    lead(b, l, 14)
falena = done()

# ---- the way out, in D minor too: the same notes, running. Four tunes of four bars,
# one more layer for every three lamps gone.
way = ((38, (57, 62, 65), 'A4:3 A#4:3 G4:10',
        'A5:3 A#5:3 G5:6 A5:4'), (38, (57, 62, 65), 'A4:3 D5:13', 'D6:6 A5:3 D6:3 F6:4'),
       (34, (58, 62, 65), 'F5:3 D5:3 A#4:6 D5:4', 'E6:3 F6:3 D6:6 A#5:4'),
       (33, (57, 61, 64), 'A4:3 C#5:3 E5:6 G5:4', 'C#6:3 E6:3 G6:6 E6:4'))

def flee(n):
    for i, (r, c, l, h) in enumerate(way):
        b = bar()
        bass(b, r, 'x.xxx.xxx.xxx.xx' if i < 3 else 'x.xox.xox.xoxxoo')
        if n: pick(b, c, (0, 2, 1, 3) if n < 3 else (0, 2, 1, 3, 2, 4, 3, 5), 8 + n)
        thump(b, (0, 4, 8, 12))
        hat(b, (2, 6, 10, 14), 8 + n)
        if n == 1: crack(b, (4, 12), 13)
        if n > 1: crack(b, (2, 6, 10, 14), 13 + (n > 2))
        if i == 3: crack(b, ((), (14, ), (12, 14, 15), (8, 10, 12, 13, 14, 15))[n], 15)
        if n == 1 and i % 2 == 0: ask(b, ('A4', 'E5', 'F5'), 12)
        if n > 1: lead(b, h if n > 2 else l, 14 + (n > 2))
    return done()

escape1, escape2, escape3, escape4 = map(flee, range(4))

# ---- salt, in G minor. Alva's theme upside down, G C D Bb C, in bells: where it rose it falls.
# Cold and wide: half the beats of the others, and each lands harder.
salts = dict(G=(31, 55, 58, 62),
             e=(27, 54, 58, 63),
             C=(36, 55, 60, 63),
             D=(26, 56, 57, 62),
             F=(30, 54, 57, 61),
             a=(32, 56, 59, 63))
for i, c in enumerate('GGeGGeCDGaCDGeFDGaCDGeCD'):
    b = bar()
    r, x, y, z = salts[c]
    if i < 4 or i > 19:
        throb(b, r, SIGNAL, 12 if i < 4 else 13)
        if i % 2: gust(b, 5)
        else: harp(b, ((8, z + 12), (11, y + 12), (14, x + 12)), 7)
        if i > 19: blow(b, (0, ), 13)
    elif i < 12:
        throb(b, r + 12 * (r < 28), 'x..x..x.x.......', 13)
        harp(b, ((2, x + 12), (6, z + 12), (10, y + 12), (14, z + 12)), 8)
        thump(b, (0, ))
        blow(b, (8, ), 12) if i % 2 else None
    else:
        bass(b, r, 'x..x..x.x..xx.o.' if i % 2 else 'x..x..x.x...x.x.')
        harp(b, ((2, x + 12), (5, z + 12), (10, y + 12)), 10)
        thump(b, (0, 3, 6) if i % 2 else (0, 6, 11))
        blow(b, (8, ), 15)
        hat(b, (4, 13), 8)
        if i % 4 == 3: crack(b, (12, 14, 15), 14)
ask(song[0], ('D5', 'A5', 'A#5'), 10)
ask(song[2], ('D5', 'A5', 'A#5'), 8)
put(song[4], 2, 0, 'off')
play(
    song[4:12],
    'D5:6 G4:10 F#4:6 A#4:10 D#5:6 C5:10 G#4:16 G5:3 C5:3 C#5:10 B4:6 D#5:10 D5:3 D#5:3 C5:10 A4:6 G#4:10',
    'bell', 13)
sing(
    song[12:],
    'G4:6 D4:4 A#3:6 F#4:6 A#4:10 A4:6 C#5:10 G#4:6 D4:10 A#4:6 G4:4 C#5:6 B4:6 G#4:10 C5:6 D#4:10 D4:6 G#4:10 '
    'G4:6 C#4:10 A#3:6 F#3:6 -:4 G4:3 C4:3 D#4:6 -:4 A3:6 G#3:6 -:4', 13)
salt = done()

# ---- the press, in E with a flat second. Hammers on the signal, and Alva's theme in the bass,
# a bar to a note. At the end, under the iron, a heart.
def heart(b, root, v=13):
    throb(b, root, 'x.x.............', v)

for i, r in enumerate((28, 28, 29, 28, 28, 34, 29, 28, 34, 29, 28, 34, 28, 29, 28, 34, 27, 29,
                       34, 28, 28, 28, 29, 28)):
    b = bar()
    if i > 19:
        heart(b, r, 14)
        gust(b, 5) if i % 2 else blow(b, (0, ), 11)
        continue
    if i < 12:
        bass(b, r, 'x..x..x...x.x...')
        thump(b, (0, 3, 6))
    else:
        bass(b, r, 'x.xxx.xxx.xxx.xx')
        thump(b, (0, 3, 6, 10))
    if i > 3: hat(b, (2, 10, 14) if i < 12 else (2, 8, 10, 14), 8)
    clank(b, (4, 12) if i % 2 == 0 else (4, 10, 12), 13 + (i > 11))
    crack(b, (8, ) if i < 12 else (12, ), 15)
    if i in (3, 11, 19): crack(b, (12, 14, 15), 14)
ask(song[0], ('B3', 'F#4', 'G4'), 11)
ask(song[2], ('B3', 'F#4', 'G4'), 11)
for b, l in zip(
        song[4:21],
    ('E4:6 F4:2 G4:4 F4:4', 'A#3:6 E4:6 F4:4', 'G#4:6 F4:6 C4:4', 'G4:6 F4:4 E4:6', 'F4:6 A#4:10',
     'G#4:3 C5:3 B4:10', 'B4:6 A#4:4 G4:6', 'E4:16', 'E4:3 F4:3 G4:10', 'G#4:6 G4:2 F4:8',
     'B4:3 G4:3 F4:6 E4:4', 'A#4:6 E5:10', 'D#5:4 A#4:4 F#4:8', 'C5:3 B4:3 G#4:6 F4:4',
     'A#4:4 E5:4 F5:8', 'B4:12 A#4:4', '-:16')):
    lead(b, l, 13 + (b in song[12:]))
press = done()

# ---- pitch: no music. The heart of what sleeps below, and its breath.
def dark():
    for i in range(8):
        b = bar()
        heart(b, 26 if i % 4 < 3 else 27, 14 - i % 2)
        gust(b, 4) if i % 4 == 1 else blow(b, (8, ), 7) if i % 4 == 3 else None

dark()
water(song[6], 8, 'A5')
pitch = done()
# the lamp is out, and there she is: Alva's theme whole over the same heart
dark()
sing(song, 'A3:3 E4:3 D4:6 -:4 F4:3 E4:13 -:16 -:16 A4:3 E5:3 D5:6 -:4 F5:3 E5:13 -:16 -:16',
     12)
for k in 4, 5:
    gust(song[k], 3)
    song[k].ev[1] = [None] * 16
    harp(song[k], ((8, 57), (12, 65)), 8)
sleeper = done()

# ---- the Choir, in A minor. The tune is theirs: choir.asm sings E, B and C on voice B, a bar to
# each, so B is left empty here and what lies under must bear all three. The fight counts its
# bars: bar 0 is empty, bar 1 they ask, then sixteen go round. Step 10, where the note leaves them, is struck.
def toll(b, m, v):
    put(b, 2, 0, 'bell', m, v)

b = bar()
under(b, 33, 9)
toll(b, 45, 13)
b = bar()
throb(b, 33, 'x...............', 9)
put(b, 2, 0, 'off')
for i, (r, m) in enumerate(
    ((33, 57), (33, 52), (29, 53), (29, 57), (26, 50), (26, 57), (28, 56), (28, 52), (33, 60),
     (36, 55), (29, 57), (35, 54), (26, 53), (29, 57), (34, 58), (28, 56))):
    b = bar()
    k = i % 4 == 3
    if i < 8:
        throb(b, r + 12 * (r < 28), 'x..x..x...x...x.', 14)
        thump(b, (0, 10))
    else:
        bass(b, r, 'x..x..x.x.x.x.xo')
        thump(b, (0, 6, 10) if i < 12 else (0, 3, 6, 10))
    for s in (10, 12, 14) if k else (10, ):
        put(b, 2, s, 'crack' if k else 'blow', None, 15 if i > 7 else 13)
    if i % 2 == 0: put(b, 2, 0, 'bell', m, 12)
    if i > 7: put(b, 2, 7, 'bell', m + 12 * (i > 11), 12)
    if i > 7 and not k: put(b, 2, 13, 'bell', m - 1 if r in (33, 28) else m + 2, 10)
    if i < 8 and not k: put(b, 2, 14, 'bell', m + 12, 8)
choir = done()

# ---- the First, in A minor. The roots walk Alva's theme, A E D F E, a bar or two to a note,
# and every eighth bar everything stops but the signal.
RUN = ('x.xxo.xxx.xx5.xo', 'x.xxx.xoo.xxx.x5')

def drive(r, ch, l, i, hard):
    b = bar()
    bass(b, r, RUN[i % 2])
    pick(b, ch, ROLL, 11 if hard else 9)
    lead(b, l, 15 if hard else 14)
    thump(b, (0, 3, 6, 8, 11) if hard else (0, 3, 6, 10))
    hat(b, (2, 6, 10, 14), 9)
    crack(b, (4, 7, 12, 15) if hard else (4, 12))

def hits(r, fill=()):
    b = bar()
    bass(b, r, SIGNAL)
    put(b, 0, 9, 'off')
    put(b, 2, 0, 'off')
    blow(b, (0, 3, 6))
    crack(b, fill)

am, em, dm, f_, e_, bb = (57, 60, 64), (55, 59, 64), (57, 62, 65), (57, 60, 65), (56, 59,
                                                                                  64), (58, 62,
                                                                                        65)
hits(33)
hits(33, (12, 14, 15))
for i in 0, 1:
    b = bar()
    bass(b, 33, RUN[i])
    thump(b, (0, 3, 6, 10))
    hat(b, (2, 6, 10, 14), 8)
    crack(b, (4, 12) if i < 1 else (4, 8, 12, 13, 14, 15))
for i, (r, c, l) in enumerate(
    ((33, am, 'A4:3 E5:3 D5:10'), (28, em, 'B4:3 E5:3 G5:6 F5:4'), (38, dm, 'A4:3 F5:3 E5:10'),
     (38, dm, 'D5:4 F5:4 A5:8'), (29, f_, 'A5:3 C6:3 A5:6 F5:4'), (28, e_, 'G#5:12 E5:4'),
     (28, e_, 'B5:3 D6:3 C6:4 B5:6'))):
    drive(r, c, l, i, 0)
hits(28, (12, 13, 14, 15))
for i, (r, c, l) in enumerate(
    ((33, am, 'E6:6 D6:2 C6:4 D6:4'), (28, em, 'B5:10 G5:2 B5:4'), (38, dm, 'A5:3 F6:3 E6:10'),
     (34, bb, 'D6:4 F6:4 D6:4 A#5:4'), (29, f_, 'C6:6 A5:2 C6:4 F6:4'),
     (28, e_, 'E6:3 F6:3 E6:6 D6:4'), (28, e_, 'B5:4 D6:4 F6:4 E6:4'))):
    drive(r, c, l, i, 1)
hits(28)
# it looks at you
for r in 33, 34, 33, 39:
    b = bar()
    bass(b, r, 'x.....x...x.....')
    thump(b, (0, ))
    blow(b, (8, ), 13)
    hat(b, (4, 6, 14), 6)
sing(song[-4:], 'A3:3 E4:3 D4:6 -:4 F4:3 E4:9 -:4 A3:3 E4:3 D#4:6 -:4 A4:3 G4:3 D#4:6 -:4', 12)
for i, (r, c, l) in enumerate(
    ((28, e_, 'B4:16'), (29, f_, 'C5:16'), (30, (57, 60, 66), 'D#5:16'),
     (32, (56, 62, 65), 'F5:4 G#5:4 B5:4 D6:4'))):
    b = bar()
    bass(b, r, 'x' * 16)
    pick(b, c, UPDN, 8 + i)
    thump(b, (0, 4, 8, 12))
    crack(b, ((8, ), (4, 12), (4, 8, 12, 14), (4, 6, 8, 10, 11, 12, 13, 14, 15))[i],
          13 + i // 2)
    lead(b, l, 14)
first = done()

# ---- the way up. Alva's theme alone, then a voice more for every zone she passes:
# the pulse of the watch, the wheels, the bells, the hammers. At the top it is answered, and stops.
up = ((33, am), (29, (57, 60, 64)), (38, dm), (28, e_))
for i in range(32):
    b = bar()
    r, c = up[i % 4]
    if i in (28, 29): r, c = 33, (57, 61, 64)
    if i in (30, 31): r, c = ((38, (57, 62, 66)), (33, (57, 61, 64)))[i - 30]
    if i < 4: put(b, 0, 0, 'off')
    elif i < 8:
        throb(b, r, 'x..x..x.x..x..x.', 11)
        harp(b, ((0, c[0]), (4, c[2]), (8, c[1]), (12, c[2])), 8) if i > 5 else None
    elif i < 12:
        throb(b, r, 'x..x..x.x..x..x.', 13)
        wheel(b, i, c, 9)
        thump(b, (0, 8))
    elif i < 16:
        bass(b, r, 'x..x..x.x..x..x.')
        harp(b, ((2, c[0] + 12), (6, c[2] + 12), (10, c[1] + 12), (14, c[2] + 12)), 11)
        thump(b, (0, 6, 8))
        crack(b, (4, 12), 12)
    elif i < 28:
        bass(b, r, RUN[i % 2])
        pick(b, c, ROLL, 9 + i // 8)
        thump(b, (0, 3, 6, 10))
        hat(b, (2, 6, 10, 14), 8)
        clank(b, (4, ), 12) if i < 20 else None
        crack(b, (4, 12) if i < 24 else (4, 7, 12, 15), 14)
    else:
        bass(b, r, 'x.xxx.xxx.xxx.xx')
        pick(b, c, UPDN, 11)
        thump(b, (0, 4, 8, 12))
        crack(b, (4, 12), 15)
        hat(b, (2, 6, 10, 14), 9)
    if i in (15, 27): crack(b, (12, 13, 14, 15), 15)
sing(
    song[0:12],
    'A4:3 E5:3 D5:6 -:4 F5:3 E5:13 -:16 -:16 A4:3 E5:3 D5:6 -:4 F5:3 E5:13 D5:3 A5:3 G5:10 G#4:3 B4:13 A4:3 E5:3 D5:10 F5:3 E5:13 D5:3 A5:3 F5:10 G#5:6 B5:10',
    13)
for b, l in zip(
        song[12:],
    ('A4:3 E5:3 D5:10', 'F5:3 E5:13', 'D5:3 F5:3 A5:10', 'B5:6 G#5:6 E5:4', 'A5:3 E6:3 D6:10',
     'F6:3 E6:13', 'D6:6 A5:2 F5:4 A5:4', 'G#5:3 B5:3 E6:10', 'C6:6 B5:2 A5:4 E5:4',
     'A5:3 C6:3 F6:10', 'F6:4 E6:4 D6:4 A5:4', 'B5:3 D6:3 G#5:6 B5:4', 'A5:3 E6:3 D6:6 C6:4',
     'F6:3 E6:3 C6:6 A5:4', 'D6:4 F6:4 E6:4 D6:4', 'E6:16', 'E5:3 B5:3 C#6:10', 'A5:16',
     'A5:3 F#6:3 E6:10', 'C#6:16')):
    lead(b, l, 14)
for i in range(4):
    b = bar()
    under(b, 33, 10) if i < 3 else put(b, 0, 0, 'off')
    put(b, 1, 0, 'off')
    harp(b, ((0, 57), (4, 61), (8, 64), (12, 69)), 9 - i * 2) if i < 3 else None
sing(song[32:], 'A4:3 E5:3 D5:6 -:4 E4:3 B4:3 C#5:6 -:4 A4:12 -:4 -:16', 12)
rise = done()

# ---- the last light and hers, in THE HEART. Nothing else is heard there: a note a tune, held
# until the next is played, and then the dark. The light asks high, in glass; her lantern says
# the same notes an octave lower, and fuller. Wrong is no note at all. Right goes on from the
# question to its answer, C# A, and the sea is under it.
def still():
    b = bar()
    for c in 0, 1, 2:
        put(b, c, 0, 'off')
    return b

def one(f):
    f()
    still()
    return done()

def asks(m):
    b = still()
    put(b, 2, 0, 'bell', m, 15)
    put(b, 1, 0, 'bell', m + 12, 13)

def says(m):
    b = still()
    put(b, 0, 0, 'drone', m - 24, 10)
    put(b, 1, 0, 'lead', m - 12, 11)
    put(b, 2, 0, 'lead', m, 15)

def no():
    b = still()
    put(b, 0, 0, 'buzz', 30)
    put(b, 0, 2, 'buzz', 29)
    put(b, 0, 5, 'off')
    put(b, 1, 0, 'blow', None, 13)

hush = one(lambda: None)
ask1, ask2, ask3 = (one(lambda: asks(m)) for m in (76, 83, 84))
say1, say2, say3 = (one(lambda: says(m)) for m in (64, 71, 72))
wrong = one(no)
b = bar()
under(b, 33, 11)
harp(b, ((2, 73), (4, 76), (6, 81), (10, 85), (14, 88)), 11)
sing([b], 'C#5:4 A5:12', 15)
b = bar()
harp(b, ((0, 81), (4, 76), (8, 73), (12, 69)), 9)
put(b, 2, 8, 'echo', 81, 13)
for way in 'up', 'down':
    b = bar()
    under(b, 33, 9)
    gust(b, 5, way)
    if way == 'up': put(b, 2, 0, 'off')
right = done()

# ---- the sea, when it has been let in: swell and ebb, and the answer far off in the water
for i, (r, m) in enumerate(((33, 69), (33, 73), (38, 74), (38, 69), (30, 66), (30, 73), (28, 71), (28, 68))):
    b = bar()
    under(b, r, 11)
    gust(b, 11 if i % 4 < 2 else 9, 'down' if i % 2 else 'up')
    harp(b, ((0, m), (10, m + 7 if m in (69, 71, 74) else m + 3)), 10, 2)
sea = done()

# ---- something found, or a lamp lit. The question, and on frame 48 the blow: the ground falls to
# F minor, climbs by B flat and E, and comes home to a fifth with nothing in it. 240 frames, and
# the dark after them.
b = bar()
bass(b, 33, 'x..x..x.')
for k in 8, 11, 14, 15:
    put(b, 0, k, 'buzz', 29)
thump(b, (0, 3, 8, 11))
crack(b, (4, 5, 6, 7))
blow(b, (8, ))
harp(b, ((10, 53), (12, 60), (14, 65)), 13)
lead(b, 'E5:3 B5:3 C6:2 G#5:8', 15)
b = bar()
bass(b, 34, 'x.xxx.xx')
for k in range(8, 16):
    put(b, 0, k, 'buzz', 28)
harp(b, ((0, 58), (2, 61), (8, 56), (10, 59)), 13)
crack(b, (4, 12, 14, 15))
lead(b, 'F5:3 C#6:5 D6:3 B5:5', 15)
b = bar()
bass(b, 33, 'x..x..x.')
thump(b, (0, 3))
blow(b, (0, ))
harp(b, ((2, 57), (4, 64), (6, 69), (8, 76), (10, 81)), 14)
lead(b, 'A5:10 -:6', 15)
put(b, 0, 10, 'off')
still()
found = done()

# ---- the story, slow: a voice far off, then a march under it, then all of it, four bars each.
# Letters are struck on B meanwhile, so nothing that matters is there.
tale = ((33, (57, 60, 64)), (29, (56, 60, 65)), (38, (57, 62, 65)), (28, (53, 59, 64)))
for i in range(12):
    b = bar()
    r, c = tale[i % 4]
    if i < 4: under(b, r, 11)
    else: bass(b, r, 'x.....x.x.....xx')
    if 3 < i < 8: harp(b, ((2, c[0]), (6, c[1]), (10, c[2])), 11)
    if i > 7:
        blow(b, (0, ), 15)
        crack(b, (8, 14, 15), 14)
sing(song[:4], 'A3:6 E4:10 G#4:6 C4:10 D4:6 F4:10 E4:16', 13)
for b, l in zip(song[4:], ('A3:6 E4:10', 'G#4:6 C4:10', 'D4:6 A4:10', 'F4:6 B4:10',
                           'A4:6 E5:10', 'G#5:6 C5:10', 'D5:6 A5:10', 'F5:6 E5:10')):
    lead(b, l, 14)
story = done()

# ---- the opening, once, in four parts that grow with the words: the lighthouse, far and dark;
# the keepers, in bells that fall by half steps; Alva, a heart in the black, and her lantern on
# frame 1248; the way down, and the name of the game on 1920. Keys are struck on B, so B only
# keeps company.
for i, r in enumerate((33, 33, 34, 33, 29, 29, 27, 28)):
    b = bar()
    if i < 4: under(b, r, 10)
    else: heart(b, r + 12 * (r < 28), 12)
    if i % 2: gust(b, 5, 'up' if i % 4 == 1 else 'down')
ask(song[0], ('E4', 'B4', 'C5'), 9)
sing(song[1:], 'A3:12 -:4 A#3:6 E4:10 -:16 C4:6 G#4:10 G4:12 -:4 A#3:6 A4:10 F4:6 E4:6 -:4', 12)
for r in 33, 32, 31, 30:
    b = bar()
    heart(b, r, 14)
    harp(b, ((0, r + 24), (8, r + 31 - (r == 30))), 11)
play(song[8:], 'E5:6 C5:10 D#5:6 B4:10 D5:6 A#4:10 C5:6 F#4:10', 'bell', 14)
b = bar()
heart(b, 33, 14)
put(b, 1, 0, 'off')
put(b, 2, 0, 'off')
for r, l in (33, 'E4:3 B4:3 C5:10'), (29, 'G#4:6 C5:10'), (34, 'C#5:6 E5:10'):
    b = bar()
    bass(b, r, 'x..x..x...x.x.xx')
    thump(b, (0, 6))
    blow(b, (0, ))
    if r == 34: crack(b, (8, 10, 12, 13, 14, 15), 15)
    lead(b, l, 15)
for i, (r, c, l) in enumerate(
    ((33, (57, 64, 65), 'A4:3 E5:3 D#5:10'), (29, (53, 56, 60), 'C5:3 G#4:13'),
     (34, (58, 61, 65), 'A#4:6 F5:10'), (28, (53, 56, 59), 'E5:6 D5:4 B4:6'),
     (33, (57, 64, 65), 'A4:3 E5:3 D5:10'), (29, (53, 56, 60), 'F5:3 C5:13'),
     (34, (58, 61, 65), 'F5:6 C#5:4 A#4:6'))):
    b = bar()
    bass(b, r, RUN[1])
    thump(b, (0, 3, 6, 10))
    harp(b, ((2, c[0]), (8, c[1]), (14, c[2])), 12)
    crack(b, (4, 12), 14)
    if i == 4: blow(b, (0, ))
    lead(b, l, 15)
b = bar()
bass(b, 33, 'x..x..x.')
thump(b, (0, 3, 6))
blow(b, (0, 3, 6))
lead(b, 'A4:14 -:2', 15)
still()
opening = done()
TUNES = dict(found=(found, 3),
             story=(story, 4),
             opening=(opening, 24),
             wind=(wind, 0),
             watch=(watch, 0),
             pendulum=(pendulum, 0),
             falena=(falena, 2),
             escape1=(escape1, 0),
             escape2=(escape2, 0),
             escape3=(escape3, 0),
             escape4=(escape4, 0),
             salt=(salt, 0),
             press=(press, 0),
             pitch=(pitch, 0),
             sleeper=(sleeper, 0),
             choir=(choir, 2),
             first=(first, 4),
             rise=(rise, 35),
             hush=(hush, 0),
             ask1=(ask1, 1),
             ask2=(ask2, 1),
             ask3=(ask3, 1),
             say1=(say1, 1),
             say2=(say2, 1),
             say3=(say3, 1),
             wrong=(wrong, 1),
             right=(right, 2),
             sea=(sea, 0))

# ---- packing. A tune is a line a bar: where its three voices are written, and how far the
# bass is moved; then 0 and the line to go on from. A voice is a run of: 0 to 95 a note,
# 96+n n+1 steps for all that follows, 112+n quieter by n, 128+n instrument n, 160+n play
# instrument n without a note, 192 let it sound.
def write(ev, move=0):
    ev = list(ev)
    o = b''
    L = A = I = None
    s = 0
    while s < 16:
        e = ev[s]
        n = 1
        while s + n < 16 and ev[s + n] is None:
            n += 1
        if n != L:
            o += bytes([95 + n])
            L = n
        if e is None:
            o += b'\xc0'
            s += n
            continue
        i, m, a = e
        if a != (A or 0) and i != 'off':
            o += bytes([112 + a])
            A = a
        if m is None: o += bytes([160 + ID[i]])
        else:
            if i != I:
                o += bytes([128 + ID[i]])
                I = i
            k = m - LOW - move
            assert 0 <= k < 96
            o += bytes([k])
        s += n
    return o

def line(b, start=0):
    ev = [list(e) for e in b.ev]
    for e in ev:
        if start and not e[0]: e[0] = ('off', None, 0)
    low = [e[1] for e in ev[0] if e and e[1] is not None]
    move = low[0] - 48 if low else 0
    return write(ev[0], move), write(ev[1]), write(ev[2]), move & 255

def build(names, org):
    """The instruments, the notes and the named tunes, from org on: bytes, where each tune starts, and the two tables."""
    w = lambda x: bytes((x & 255, x >> 8))
    o = b''.join(w(tp(m)) for m in range(LOW, LOW + 96))
    notes = org
    blob = b''.join(INS.values())
    a = org + len(o) + 2 * len(INS)
    table = org + len(o)
    for i in INS.values():
        assert len(i) < 256
        o += w(a)
        a += len(i)
    o += blob
    seen = {}
    lines = {}
    for n in names:
        lines[n] = [line(b, not k) for k, b in enumerate(TUNES[n][0])]
        for l in lines[n]:
            for v in l[:3]:
                if v not in seen:
                    seen[v] = org + len(o)
                    o += v
    at = {}
    for n in names:
        at[n] = org + len(o)
        assert TUNES[n][1] < len(lines[n]), (n, 'goes on from after its end')
        for l in lines[n]:
            o += b''.join(w(seen[v]) for v in l[:3]) + bytes([l[3]])
        o += w(0) + w(at[n] + 7 * TUNES[n][1])
    return o, at, notes, table

# ---- the player again, step for step as in sound.asm, so that what is heard here is what the machine plays
class Voice:
    def __init__(s):
        s.wait = s.hold = s.base = s.per = s.vol = s.att = s.move = 0
        s.mix = 8
        s.pat = b''
        s.ins = s.cur = (b'\0', 0)
        s.len = 6

def frames(bars, count, loop=0):
    """count frames x 14 registers, R13 negative when not written."""
    V = [Voice() for _ in range(3)]
    R = np.zeros((count, 14), int)
    noise = ep = 0
    k = -1
    I = list(INS.values())
    L = [line(b, not j) for j, b in enumerate(bars)]
    for f in range(count):
        shape = -1
        if f % BAR == 0:
            k = k + 1 if k + 1 < len(L) else loop
            for c, v in enumerate(V):
                v.pat = L[k][c]
                v.wait = v.att = 0
                v.move = 0 if c else (L[k][3] + 128) % 256 - 128
        for c, v in enumerate(V):
            while not v.wait:
                t = v.pat[0]
                v.pat = v.pat[1:]
                if t < 96:
                    v.base = v.per = tp(t + v.move + LOW)
                    v.ins = v.cur
                    v.hold = 0
                elif t < 112:
                    v.len = (t - 95) * T
                    continue
                elif t < 128:
                    v.att = t - 112
                    continue
                elif t < 160:
                    v.cur = (I[t - 128], 0)
                    continue
                elif t < 192:
                    v.ins = (I[t - 160], 0)
                    v.base = v.hold = 0
                v.wait = v.len
            v.wait -= 1
            if v.hold: v.hold -= 1
            else:
                p, i = v.ins
                while 1:
                    x = p[i]
                    i += 1
                    if x < 128 or x == 255 or x < 192: break
                    i -= x - 192
                if x == 255:
                    ep = v.base + 8 >> 4
                    v.per = ep * 8
                    shape = 8
                    v.vol = 16
                    v.mix = 8
                elif x > 127:
                    v.hold = x - 129
                else:
                    v.vol = max((x & 15) - v.att, 0)
                    v.mix = (0 if x & 16 else 8) | (1 if x & 32 else 0)
                    if x & 16:
                        noise = p[i]
                        i += 1
                    if x & 64:
                        q = p[i]
                        i += 1
                        if not v.base: v.per = q * 8
                        else:
                            d = v.base >> (q & 7) if q & 7 else 0
                            v.per = v.base - d if q & 8 else v.base + d
                v.ins = (p, i)
            if not v.wait and v.vol == 16: v.vol = 9
            R[f, c * 2] = v.per & 255
            R[f, c * 2 + 1] = v.per >> 8
            R[f, 8 + c] = v.vol
        R[f, 6] = noise
        R[f, 7] = sum(v.mix << c for c, v in enumerate(V))
        R[f, 11] = ep & 255
        R[f, 12] = ep >> 8
        R[f, 13] = shape
    return R

# ---- effects: per frame period, volume, noise; from light to heavy, a light one never cuts a heavy one
FX = {}
fxs = bytearray()  # where each begins, and all of them

def fx(n, fr):
    FX[n] = len(fxs)
    fr = [(int(p), int(v), int(z)) for p, v, z in fr]
    assert all(0 <= p < 4096 and 0 <= v < 16 for p, v, z in fr), n
    for p, v, z in fr:
        fxs.extend((p & 255, v << 4 | p >> 8, z))
    fxs.extend(bytes(2))

def slide(a, b, n):
    """n periods from a to b, by even steps to the ear."""
    return [a * (b / a) ** (i / max(n - 1, 1)) for i in range(n)]

# the lightest first: a louder one is not cut by what stands before it
fx('tread', [(1500, 6, 27), (2300, 4, 31)])  # her foot on stone
fx('clink', [(170, 6, 9), (239, 5, 255), (170, 3, 255)])  # and on iron
fx('key', [(48, 13, 1), (420, 9, 7)])  # a letter struck
fx('winch', [(900, 12, 16), (310, 9, 255), (275, 10, 255), (250, 6, 255)])  # a tooth of the pulley
fx('land', [(2600 + i * 495, 11 - i * 3, 30) for i in range(4)])
blow3 = lambda n: [(1900 + i * 190, 14 - i * 9 // n, 31) for i in range(n)]
still3 = [(4095, 1, 31)] * 9
fx('knock', blow3(5) + still3 + blow3(5) + still3 + blow3(11))  # short, short, long, and nobody there
fx('grind', [(1300 + i % 3 * 240, 12 - i * .6, 29 - i % 4 * 4) for i in range(13)])  # a statue turns
fx('silk', [(300 + i * 90, 12 - i * .7, 3 + i) for i in range(14)])  # a door of silk or cord burns away
fx('step', [(330, 12, 9), (520, 10, 14), (760, 7, 20), (1000, 4, 26)])  # someone else's foot
fx('drip', [(p, 12 - i, 255) for i, p in enumerate(slide(260, 90, 9))])
fx('tap', [(150, 11, 6), (260, 9, 12), (420, 6, 20), (600, 3, 28)])  # a flame on rock
fx('sail',
   [(900 - i * 40, (5, 8, 11, 12, 11, 9, 7, 5, 4, 3, 2, 1)[i], 26 - i * 2) for i in range(12)])
fx('jump', [(520 - i * 34, 10 - i * .8, 255) for i in range(10)])
fx('fire', [(90 + i * i * 6, 13 - i, 255 if i % 2 else 2) for i in range(11)])
fx('spit', [(p * (1, 1.12)[i % 2], 14 - i * .8, 255) for i, p in enumerate(slide(130, 300, 15))])
fx('ready', [(p, 13 - i % 5 * 2, 255) for i, p in enumerate([168] * 5 + [112] * 5)])  # a fifth up
fx('snuff', [(p, 13 - i * .8, 8 + i * 1.5) for i, p in enumerate(slide(180, 1700, 15))])
fx('light', [(p, 14 - i * .9, 14 - i if i < 5 else 255) for i, p in enumerate(slide(900, 140, 14))])
fx('rock', [(900 - i * 30, 15 - i * .5, 24 - i) for i in range(20)])
fx('dash', [(60 + i * 22, 15 - i * .9, 1 + i) for i in range(14)])
fx('fill', [(126, 14, 255), (63, 12, 255), (63, 9, 255), (63, 6, 255)])  # a flame comes back
fx('dots', [(620 - i * 15, (5 + i // 4, 1, 3 + i // 5, 1)[i % 4], 255) for i in range(24)])  # a line of dots grows
fx('right', [(p, 14 - k * .7, 255) for p, n in ((100, 6), (126, 18)) for k in range(n)])  # the answer, C# A
fx('item', [(p, 15 - i % 3 * 2 - i // 6, 255)
            for i, p in enumerate(n for n in (126, 100, 84, 63, 50, 42, 31, 31) for _ in range(3))])
fx('door', [(1200 + i * 70, 15 - i * .56, 28 - i // 2) for i in range(21)])
# From here on the music bows for as long as they last: see effect in sound.asm.
fx('hit', [(70, 15, 1), (95, 15, 4)] +
   [(p, 15 - i * 1.4, 255) for i, p in enumerate(slide(105, 260, 9))])  # glass struck
fx('burn', [(900, 15, 3), (1100, 15, 9)] +
   [(p, 15 - i * .8, 12 + i) for i, p in enumerate(slide(250, 2200, 16))])  # an ember bursts
fx('break', [(120, 15, 2), (300, 15, 8), (160, 15, 14)] +
   [(p, 15 - i * .75, 5 + i * 1.5 if i % 3 else 255) for i, p in enumerate(slide(200, 1500, 17))])
fx('crumble', [(60, 15, 1), (90, 15, 4)] +
   [(40 + i * 7, 14 - i + i % 3, (2, 7, 12)[i % 3] + i // 2) for i in range(12)])  # salt falls in grains
fx('clang', [(70, 15, 1), (610, 15, 6)] +
   [((197, 281, 431)[i % 3], 15 - i * .9, 255) for i in range(13)])  # clockwork, three notes that quarrel
fx('flesh', [(400, 15, 20), (900, 15, 31)] +
   [(p * (1, 1.3)[i % 2], 15 - i * .8, 255 if i % 3 else 31)
    for i, p in enumerate(slide(480, 3400, 11))])  # soft, and down
fx('mend', [(120, 15, 2), (300, 15, 8), (160, 15, 14)] +
   [(p, 14 - i % 4 * 2, 255) for i, p in enumerate(q for n in (212, 168, 141, 106) for q in [n] * 4)] +
   [(106, 6 - i * 3, 255) for i in range(2)])  # it breaks, and a flame comes back
# a boss makes ready, and each has one: the Choir draws breath, the First grinds, Falena's wings shiver
fx('warn1', [(1268 - i * 5 + i % 4 * 9, 5 + i * .5, 30 - i) for i in range(20)])
fx('warn2', [(3400 - i // 5 * 560, 15 - i % 5 * 2, 31 - i // 5 * 3) for i in range(20)])
fx('warn3', [(((430, 608) if i < 12 else (406, 574))[i // 2 % 2], 9 + i % 4 * 2, 255 if i % 2 else 6) for i in range(20)])
fx('struck', [(60, 15, 1), (84, 15, 3)] +
   [((119, 84, 168)[i % 3], 14 - i * .5, 255) for i in range(27)])  # his ray lights a lantern
fx('wake', [(3000 - i * 64 + i % 4 * 60, min(6 + i * .42, 15) if i < 28 else 15 - (i - 28), 31 - i // 2)
            for i in range(40)])
fx('hurt', [(230, 15, 2), (110, 15, 5), (320, 15, 9)] +
   [(p * (1, 1.19)[i // 2 % 2], 15 - i * .7, 255) for i, p in enumerate(slide(150, 420, 19))])  # a cry
fx('fail', [(230, 15, 2), (110, 15, 5), (320, 15, 9)] +
   [(p * (1, 1.19)[i // 3 % 2], 15 - i * .38, 255) for i, p in enumerate(slide(130, 2600, 36))])
if __name__ == '__main__':
    import sys
    from ay import render, save
    for n in sys.argv[1:] or TUNES:
        bars, loop = TUNES[n]
        save(f'build/{n}.wav', render(frames(bars,
                                             len(bars) * BAR, loop)))
