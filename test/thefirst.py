# Plays the First on nadir.tap: with care, without ever putting out her lamp,
# with flames alone, and lost.
#   make nadir          all four at once
#   make nadir A=film     first.mp4, a try at it, picture and sound
import os, sys

os.environ['GAME'] = 'nadir'
from journey import *

FRAME = 70908

class Fight:
    def __init__(s, film=False):
        g = s.g = Game(False)
        if film:
            from film import Rec
            g.p = Rec(g.z)
            g.z.set_tracer(g.p)
            g.p.on = True
        g.start()
        s.log = []
        s.n = s.hits = 0

    def f(s, k='', god=True):
        if god: s.g.put('hp', 5)
        s.log.append(s.g.frame(k))
        s.n += 1
        s.hits += god and s.g.b('hp') < 5

    def enter(s):
        g = s.g
        while g.b('where') == 0:
            s.f('P')
        s.log.clear()
        s.n = s.hits = 0
        for _ in range(4):
            s.f('P')
        assert g.b('lair') == sym['FIRST'] and g.b('stage') == 0, 'it woke too soon'

    def play(s, dark, limit=9000):
        g = s.g
        s.enter()
        st = []
        r = 7
        while not g.mark('first'):
            s.f(climb(s, dark))
            assert s.n < limit, ('it never ends', g.b('stage'), g.b('bosshp'))
            if g.b('stage') > 1 and g.b('bosshp') != r:
                r = g.b('bosshp')
                st.append(s.n)
        for _ in range(100):
            s.f('')
        assert g.b('lair') == 0, 'it is still awake'
        while g.b('where') == 1:
            s.f('P')
            assert s.n < limit + 500, 'the stone holds'
        while g.b('where') == 2:
            s.f('O')
        for _ in range(60):
            s.f('')
        assert g.b('lair') == 0 and g.b('gulp') == 127, 'not as she left it'
        return 'over', st

def report(name, s, r):
    t = [v for v in s.log if v < 200000]
    return f'{name:8} {r[0]} hurt {s.hits:2} frames {len(t)} mean {sum(t)//len(t)} max {max(t)} late {sum(v>FRAME for v in t)} rays {r[1]}'

def one(how):
    s = Fight()
    g = s.g
    if how == 'lost':
        s.enter()
        while not g.b('over'):
            s.f('' if g.b('stage') else 'P', False)
            assert s.n < 9000, 'it cannot hurt'
        n = s.n
        for _ in range(400):
            s.f('', False)
        assert g.b('where') == 0 and g.b('hp') == g.b('maxhp'), 'not back at the lamp'
        s.enter()
        assert g.b('bosshp') == g.b('gulp') == 0, 'it remembers'
        return report(how, s, ('lost', n))
    if how == 'light':  # the lamp never out: up to the last ray, and no further
        s.enter()
        while s.n < 2400:
            s.f(climb(s, False))
        assert g.b('stage') in (10, 11) and g.b('bosshp') == 1, ('the last ray needs the dark', g.b('stage'))
        return report(how, s, ('goes on', 1))
    if how == 'flame':  # struck all the time, and not once moved: it must not stay still for that
        s.enter()
        while s.n < 1200:
            s.f('_' * (s.n % 8 == 0) + ('P' if g.b('hero', 3) < g.b('foe0', 3) else 'O') * (s.n % 40 == 0))
        assert g.b('bosshp') < 8 and g.b('strip', 15) or g.b('gulp'), 'flames hold it'
        return report(how, s, ('goes on', g.b('bosshp')))
    r = s.play(True)
    assert s.hits < 5, 'more than a life'
    return report(how, s, r)

if __name__ == '__main__':
    from multiprocessing import Pool
    Game()  # loads the tape once
    if 'film' in sys.argv:
        import film
        s = Fight(True)
        [s.f('') for _ in range(60)]
        s.play(True)
        film.write(s.g.p, 'first.mp4')
        sys.exit()
    with Pool(4) as p:
        print('\n'.join(p.map(one, ('dark', 'light', 'flame', 'lost'))))
