# Plays the Choir on bell.tap: with flames, the low one first or the high one; with one
# ember each; standing under the bell; and lost.
#   make choir             all five at once
#   make choir A=film        choir.mp4, a try at it, picture and sound
import os, sys

os.environ['GAME'] = 'bell'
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
        s.n = 0
        s.hits = 0
        s.high = s.under = False
        s.up = 0

    def f(s, k='', god=True):
        if god: s.g.put('hp', 5)
        s.log.append(s.g.frame(k))
        s.n += 1
        s.hits += god and s.g.b('hp') < 5

    def enter(s):
        g = s.g
        g.put('powers', 20)  # what one has by then: the ember and the sail
        while g.b('where') == 0:
            s.f('P')
        s.log.clear()
        s.n = s.hits = 0
        for _ in range(12):
            s.f('P')
        assert g.b('lair') == sym['CHOIR'], 'nobody sings'

    def play(s, arm):
        g = s.g
        s.enter()
        st = []
        while not g.mark('choir'):
            s.f(choir(s, arm))
            assert s.n < 6000, ('it never ends', [g.b('strip', i)
                                                  for i in range(3)], g.b('stage'))
            if g.b('stage') != len(st) - 1: st.append(s.n)
        for _ in range(200):
            s.f('')
        assert g.b('lair') == 0 and g.b('foe0') == 0, 'they are still here'
        while g.b('where') == 1:
            s.f('P')
            assert s.n < 7000, 'the silk holds'
        a = [g.b('hero', 3)]
        while g.b('where') == 2:
            s.f('O')
        for _ in range(150):
            s.f('')
        assert g.b('lair') == 0 and g.b('furl') == 72, 'not as she left it'
        return 'over', s.n, st

def report(name, s, r):
    t = [v for v in s.log if v < 200000]
    return f'{name:8} {r[0]} hurt {s.hits:2} frames {len(t)} mean {sum(t)//len(t)} max {max(t)} late {sum(v>FRAME for v in t)} stages {r[2]}'

def one(how):
    s = Fight()
    if how == 'lost':
        s.enter()
        g = s.g
        while not g.b('over'):
            s.f('', False)
            assert s.n < 9000, 'they cannot hurt'
        n = s.n
        for _ in range(400):
            s.f('', False)
        assert g.b('where') == 0 and g.b('hp') == g.b('maxhp'), 'not back at the lamp'
        s.enter()
        [s.f('') for _ in range(300)]
        assert g.b('stage') == 1, 'no second try'
        return report(how, s, ('lost', 0, n))
    s.under, s.high = how == 'under', how == 'high'
    r = s.play('' if how == 'ember' else '_')
    assert s.hits == s.under, 'hurt where one should not be, or the reverse'
    return report(how, s, r)

if __name__ == '__main__':
    from multiprocessing import Pool
    Game()  # loads the tape once
    if 'film' in sys.argv:
        import film
        s = Fight(True)
        [s.f('') for _ in range(60)]
        s.play('_')
        film.write(s.g.p, 'choir.mp4')
        sys.exit()
    with Pool(5) as p:
        print('\n'.join(p.map(one, ('flame', 'high', 'ember', 'under', 'lost'))))
