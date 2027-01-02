# Plays the Choir on bell.tap: with flames; with embers; the bell let go for nothing;
# standing under it; and lost.
#   make bell             all five at once
#   make bell A=film        choir.mp4, a try at it, picture and sound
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
        s.leap, s.shot, s.west = '', 0, True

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

    def play(s, arm, keys=None):
        g = s.g
        s.enter()
        falls = []
        keys = keys or (lambda: choir(s, arm))
        while not g.mark('choir'):
            s.f(keys())
            assert s.n < 6000, ('it never ends', g.b('stage'), g.b('gulp'))
            if g.b('gulp') != len(falls): falls.append(s.n)
        fight = s.n
        for _ in range(200):
            s.f('')
        assert g.b('lair') == 0 and g.b('foe0') == 0, 'she is still here'
        while g.b('where') == 1:
            s.f('P' if g.b('hero', 3) < 90 or g.b('hero', 3) > 140 else 'PQ')
            assert s.n < 7000, 'the seal holds'
        while g.b('where') == 2:
            s.f('O')
        for _ in range(150):
            s.f('')
        assert g.b('lair') == 0 and g.b('foe0') == 0, 'not as she left it'
        return 'over', fight, falls

def report(name, s, r):
    t = [v for v in s.log if v < 200000]
    return f'{name:8} {r[0]} hurt {s.hits:2} frames {r[1]} mean {sum(t)//len(t)} max {max(t)} late {sum(v>FRAME for v in t)} of {len(t)} falls {r[2]}'

def missed(s):
    """Undoes the knot at once, whoever is under it; the bell must be hauled up again."""
    g = s.g
    s.enter()
    while g.b('hero', 3) < 60: s.f('P')
    for _ in range(600):
        s.f(('Q' if s.n % 40 < 24 else '') + ('_' if s.n % 40 in (8, 13, 18, 23) else '') + 'P' * (g.b('hero', 3) < 60))
        if g.b('furl') == 2: break
    assert g.b('furl') == 2, 'the knot holds'
    assert g.b('gulp') == 0, 'it fell on her'
    n = s.n
    while g.b('furl'):
        s.f('')
        assert s.n < n + 400, 'the bell stays down'
    return 'again', s.n, [n]

def under(s):
    """Stands where it falls."""
    g = s.g
    s.enter()
    while g.b('hero', 3) < 112: s.f('P')
    g.put('furl', 1)
    g.put('level', 0)
    g.put('struck', 0)
    n = s.hits
    for _ in range(40): s.f('')
    assert s.hits > n, 'a bell on the head is nothing'
    return 'hurt', s.n, []

def one(how):
    s = Fight()
    if how == 'missed': return report(how, s, missed(s))
    if how == 'under': return report(how, s, under(s))
    if how == 'lost':
        s.enter()
        g = s.g
        while not g.b('over'):
            s.f('', False)
            assert s.n < 9000, 'she cannot hurt'
        n = s.n
        for _ in range(400):
            s.f('', False)
        assert g.b('where') == 0 and g.b('hp') == g.b('maxhp'), 'not back at the lamp'
        s.enter()
        [s.f('') for _ in range(300)]
        assert g.b('gulp') == 0 and g.b('lair') == sym['CHOIR'], 'no second try'
        return report(how, s, ('lost', n, []))
    return report(how, s, s.play('A' if how == 'ember' else '_'))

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
        print('\n'.join(p.map(one, ('flame', 'ember', 'missed', 'under', 'lost'))))
