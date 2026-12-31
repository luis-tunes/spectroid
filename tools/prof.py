# Where the frame goes: plays the journey, and times each part.
import io, contextlib
from journey import *

FRAME = 70908

class Timed(Game):
    log = []

    def frame(s, k=''):
        s.keys(k)
        s.to('main.go')
        r = s.b('where')
        t = [s.r[25]]
        for n in ('think', 'render', 'main'):
            s.to(n)
            t.append(s.r[25])
        p = [b - a for a, b in zip(t, t[1:])]
        # not while a room or a door opens
        if r == s.b('where') and sum(p) < 200000: s.log.append((r, *p))
        return t[3] - t[0]

def row(name, L):
    n = len(L)
    tot = [sum(l[1:]) for l in L]
    print(f'{name:16}{n:6}' + ''.join(f'{sum(l[i] for l in L)//n:7}{max(l[i] for l in L):7}'
                                      for i in (1, 2, 3)) +
          f'{sum(tot)//n:7}{max(tot):7}{sum(t>FRAME for t in tot):6}')

def interrupt(g, n=200):
    t = []
    for _ in range(n):
        g.to('isr')
        a = g.r[25]
        g.to('isr.quiet')
        t.append(g.r[25] - a)
    return sum(t) // n, max(t)

if __name__ == '__main__':
    import world
    g = Timed()
    g.start()
    w = Walker(g)
    with contextlib.redirect_stdout(io.StringIO()):
        journey(w)
    print(
        f'{"T-states":16}{"frames":>6}{"copy":>7}{"max":>7}{"think":>7}{"max":>7}{"draw":>7}{"max":>7}{"all":>7}{"max":>7}{"late":>6}'
    )
    for r in range(len(world.rooms)):
        L = [l for l in g.log if l[0] == r]
        if L: row(world.names[r], L)
    row('all', g.log)
    print('interrupt', *interrupt(g), 'of', FRAME)
