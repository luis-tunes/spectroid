# Loads the real tape in a simulated 128K with exact timing.
import re, subprocess, numpy as np
from skoolkit import CCMIOSimulator
from skoolkit.snapshot import Snapshot
from skoolkit.simutils import from_snapshot
from skoolkit.pagingtracer import PagingTracer
import world, os

os.chdir(world.DIR)  # all it reads and writes is there
sym = {n: int(v, 16) for n, v in re.findall(r'(\S+): EQU (\S+)', open('spectroid.sym').read())}
# What the robot does, a letter each, and the key it presses for it: left and right,
# Q jump, _ flame, A the same key held for an ember, S gleam, which is down and jump, F the
# lamp, W up, D down, E the map
KEY = {
    'O': (0xDF, 2), 'P': (0xDF, 1), 'Q': (0x7F, 4), 'A': (0x7F, 1), 'W':
    (0xFB, 1), 'D': (0xFD, 1), 'F': (0xFD, 8), '_': (0x7F, 1), 'E': (0xBF, 1),
    # the arrows, ^ with 5 6 7 8, and what the left hand does then: z jump, x flame
    '^': (0xFE, 1), '5': (0xF7, 16), '6': (0xEF, 16), '7': (0xEF, 8), '8': (0xEF, 4),
    'z': (0xFE, 2), 'x': (0xFE, 4)
}
# the whole keyboard
TYPE = {
    c: (255 - (1 << i), 1 << j)
    for i, l in enumerate(('^ZXCV', 'ASDFG', 'QWERT', '12345', '09876', 'POIUY', '\nLKJH',
                           ' .MNB'))
    for j, c in enumerate(l)
}

class Port(PagingTracer):
    def __init__(s, sim):
        s.simulator = sim
        s.out7ffd = 0
        s.border = 0
        s.outfe = 0
        s.outfffd = 0
        s.ay = [0] * 16
        s.down = set()
        s.typed = None
        s.stick = False
        s.env = -1
        s.turn = 0
        s.away = False  # nobody turns the page

    def read_port(s, r, port):
        if port & 1:
            return sum(1 << 'rldu*'.index(k) for k in s.down
                       if k in 'rldu*') if (port & 0xFF) == 31 and s.stick else 0x40 if (
                           port & 0xFF) == 31 else 0xFF
        m, r = s.simulator.memory, s.simulator.registers
        # a page of the story: it reads the keys itself, and is turned at once
        if sym['leaf'] <= m[r[12]] + 256 * m[r[12] + 1] < sym['leaf.end']:
            s.turn ^= port >> 8 == 0x7F
            return 0xFE if s.turn and not s.away and port >> 8 == 0x7F else 0xFF
        v = 0xFF
        for k in s.down & KEY.keys() | set('DQ' if 'S' in s.down else ''):
            row, bit = KEY[k]
            if not (port >> 8) & ~row & 0xFF: v &= ~bit
        if s.typed:
            row, bit = TYPE[s.typed]
            v &= ~bit if not (port >> 8) & ~row & 0xFF else 255
        return v

    def write_port(s, r, port, v, *a):
        if port & 0x8002 == 0:
            s.simulator.memory.out7ffd(v)
            s.out7ffd = v
        if port & 0xC002 == 0xC000: s.outfffd = v
        elif port & 0xC002 == 0x8000:
            s.ay[s.outfffd] = v
            if s.outfffd == 13: s.env = v

class Game:
    def __init__(s, load=True, story=False):
        if load:
            subprocess.run([
                'tap2sna.py', '-c', 'machine=128', '--start',
                str(sym['begin']), 'spectroid.tap', 'spectroid.z80'
            ],
                           check=True,
                           capture_output=True)
        s.z = from_snapshot(CCMIOSimulator, Snapshot.get('spectroid.z80'), {}, {})
        s.p = Port(s.z)
        s.z.set_tracer(s.p)
        s.m = s.z.memory
        s.r = s.z.registers
        if not story:  # no prologue, and the pages are typed at once
            if 'prologue' in sym:
                for i in range(3):
                    s.m[sym['newgame.story'] + i] = 0
            s.m[sym['leaf.letter']] = s.m[sym['leaf.pause']] = 1

    def to(s, n):
        s.z.run(stop=sym[n], interrupts=True)

    def b(s, n, o=0):
        return s.m[sym[n] + o]

    def put(s, n, v, o=0):
        s.m[sym[n] + o] = v

    def mark(s, name):
        n = sym['M_' + name.upper()]
        return s.b('marks', n >> 3) >> (n & 7) & 1

    def call(s, n, a=0):
        """Run one routine with A, from the top of the main loop."""
        s.r[12] -= 2
        s.m[s.r[12]] = sym['main'] & 255
        s.m[s.r[12] + 1] = sym['main'] >> 8
        s.r[0] = a
        s.r[24] = sym[n]
        s.to('main')

    def keys(s, k):
        s.p.down = set(k)

    def frame(s, k=''):
        s.keys(k)
        s.to('main.go')
        a = s.r[25]
        s.to('main')
        return s.r[25] - a

    def start(s):
        s.to('title')
        for i in range(8):
            s.to('title')
        s.keys('_')
        s.to('main')
        s.keys('')

    def visit(s, n, x, y):
        """Put the hero at x,y in room n, by the game's own door."""
        s.put('hero', x, 3)
        s.put('hero', 0, 4)
        s.put('hero', y, 5)
        s.put('air', 1)
        s.put('where', n)
        a = s.r[12] - 2
        s.m[a] = sym['main'] & 255
        s.m[a + 1] = sym['main'] >> 8
        s.r[12] = a
        s.r[24] = sym['enter']
        s.to('main')

    def scr(s):
        return bytes(s.m[a] for a in range(16384, 23296))

    @property
    def pos(s):
        return s.b('where'), s.b('hero', 3), s.b('hero', 5)

def rgb(raw):
    raw = np.frombuffer(raw, 'u1')
    y = np.arange(192)
    o = (y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2
    px = np.unpackbits(raw[o[:, None] + np.arange(32)], axis=1)
    at = np.repeat(np.repeat(raw[6144:].reshape(24, 32), 8, 0), 8, 1)
    c = np.where(px > 0, at & 7, at >> 3 & 7)
    v = np.where(at & 64, 255, 205)
    return np.stack([(c >> 1 & 1) * v, (c >> 2 & 1) * v, (c & 1) * v], -1).astype('u1')

def shot(raw, fn, k=3):
    from PIL import Image
    Image.fromarray(rgb(raw)).resize((256 * k, 192 * k), 0).save(fn)
