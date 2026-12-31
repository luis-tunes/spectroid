# Plays the first meeting with Falena on lens.tap: starved of shots, fed with them, and lost.
#   make falena            all three at once
#   make falena A=film       falena.mp4, a try at it, picture and sound
import os, sys

os.environ['GAME'] = 'lens'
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

    def f(s, k='', god=True):
        if god: s.g.put('hp', 5)
        s.log.append(s.g.frame(k))
        s.n += 1

    def enter(s):
        g = s.g
        while g.b('where') == 0:
            s.f('P')
        s.log.clear()
        s.n = 0
        for _ in range(10):
            s.f('P')
        assert g.b('lair') == sym['BOSS']

    def keys(s, shoot):
        """What a careful player does: walk out from under the dust, jump the dive, and maybe shoot at her."""
        g = s.g
        x, y = g.b('hero', 3), g.b('hero', 5)
        d = ''
        if g.b('foe0', 10):
            fx, right = g.b('foe0', 3), g.b('foe0', 7) < 128
            if g.b('air'): return 'Q'
            # nearer the walls she is still high
            return 'Q' if 74 < x < 158 and 0 < (x - fx if right else fx - x) < 46 else ''
        for o in ('orb0', 'orb1', 'orb2'):
            if g.b(o) and abs(g.b(o, 3) + 4 - x - 12) < 18:
                d = 'P' if (g.b(o, 3) + 4 < x + 12 and x < 206) or x < 20 else 'O'
        # under her a dive passes over
        if not d and g.b('act') & 2:
            d = 'O' if x > 10 and g.b('perch') == 2 else 'P' if x < 206 and g.b(
                'perch') != 2 else ''
        elif not d and not 70 < x < 150 and not shoot:
            d = 'P' if x < 70 else 'O'  # room on both sides
        if not d and shoot:
            px = 36 if g.b('perch') == 2 else 196
            dx = px - x
            if g.b('stage') == 0 and abs(dx) < 12: return 'W_' if s.n % 24 == 0 else 'W'
            d = 'P' if dx > 0 else 'O'
        return d

    def play(s, shoot):
        g = s.g
        s.enter()
        hits = 0
        while not g.mark('falena'):
            s.f(s.keys(shoot))
            hits += g.b('hp') < 5
            assert s.n < 4000, 'it never ends'
        for _ in range(60):
            s.f('')
        assert g.b('lair') == 0 and g.b('where') == 1 and g.b('foe0') == 0, 'she is still here'
        while g.b('where') == 1:
            s.f('P' if g.b('hero', 5) < 116 and not g.b('air') else 'O')
            assert s.n < 5000, 'the silk holds'
        while g.b('where') == 0:
            s.f('P')
        for _ in range(120):
            s.f('')
        assert g.b('lair') == 0, 'she came twice'
        return 'over', s.n, hits

def report(name, s, r):
    t = [v for v in s.log if v < 200000]
    return f'{name:8} {r[0]} hurt {r[2]:2} frames {len(t)} mean {sum(t)//len(t)} max {max(t)} late {sum(v>FRAME for v in t)}'

def one(how):
    s = Fight()
    if how == 'lost':
        s.enter()
        g = s.g
        n = 0
        while not g.b('over'):
            s.f('', False)
            assert s.n < 6000, 'she cannot hurt'
        for _ in range(400):
            s.f('', False)
        assert g.b('where') == 0 and g.b('hp') == g.b('maxhp'), 'not back at the lamp'
        s.enter()
        [s.f('') for _ in range(150)]
        assert g.b('foe0') == sym['BOSS'] and g.b('bosshp') > 20, 'no second try'
        return report(how, s, ('lost', 0, 0))
    r = s.play(how == 'fed')
    assert r[2] < 5, 'more than a life'
    return report(how, s, r)

if __name__ == '__main__':
    from multiprocessing import Pool
    Game()  # loads the tape once
    if 'film' in sys.argv:
        import film
        s = Fight(True)
        [s.f('') for _ in range(60)]
        s.play(True)
        film.write(s.g.p, 'falena.mp4')
        sys.exit()
    with Pool(3) as p:
        print('\n'.join(p.map(one, ('starved', 'fed', 'lost'))))
