# Plays the second meeting with Falena on moth.tap: with care, in the light, and lost.
#   make falena2           all three at once
#   make falena2 A=film      falena2.mp4, a try at it, picture and sound
import os, sys

os.environ['GAME'] = 'moth'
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
        s.n = s.hits = s.press = 0

    def f(s, k='', god=True):
        if god: s.g.put('hp', 5)
        s.log.append(s.g.frame(k))
        s.n += 1
        s.hits += god and s.g.b('hp') < 5

    def enter(s):
        g = s.g
        while g.b('where') == 0:
            s.f('O')
        s.log.clear()
        s.n = s.hits = 0
        for _ in range(10):
            s.f('O')
        assert g.b('lair') == sym['BOSS'] and g.mark('falena') and g.b(
            'again'), 'not the second time'

    def play(s, dark, limit=9000):
        g = s.g
        s.enter()
        st = []
        hp = 0
        while not g.mark('falena2'):
            s.f(lure(s, dark))
            assert s.n < limit, ('it never ends', g.b('bosshp'))
            if g.b('bosshp') != hp and g.b('lair'):
                hp = g.b('bosshp')
                st.append(s.n)
        for _ in range(200):
            s.f('')
        assert g.b('lair') == 0 and g.b('foe0') == 0, 'she is still here'
        while g.b('where') == 1:
            s.f('P')
            assert s.n < limit + 500, 'the stone holds'
        return 'over', st

def report(name, s, r):
    t = [v for v in s.log if v < 200000]
    return f'{name:8} {r[0]} hurt {s.hits:2} frames {len(t)} mean {sum(t)//len(t)} max {max(t)} late {sum(v>FRAME for v in t)} given {r[1]}'

def one(how):
    s = Fight()
    g = s.g
    if how == 'lost':
        s.enter()
        while not g.b('over'):
            s.f('', False)
            assert s.n < 9000, 'she cannot hurt'
        n = s.n
        for _ in range(400):
            s.f('', False)
        assert g.b('where') == 0 and g.b('hp') == g.b('maxhp'), 'not back at the lamp'
        s.enter()
        [s.f('') for _ in range(150)]
        assert g.b('bosshp') == 0, 'no second try'
        return report(how, s, ('lost', n))
    if how == 'light':
        s.enter()
        while s.n < 3000:
            s.f(lure(s, False))
        assert g.b('bosshp') == 0, 'she came to a lamp though she saw her'
        return report(how, s, ('goes on', []))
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
        film.write(s.g.p, 'falena2.mp4')
        sys.exit()
    with Pool(3) as p:
        print('\n'.join(p.map(one, ('dark', 'light', 'lost'))))
