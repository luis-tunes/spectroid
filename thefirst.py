# Plays the First on nadir.tap: with care, without ever putting out her lamp, and lost.
#   python3 thefirst.py          all three at once
#   python3 thefirst.py film     first.mp4, a try at it, picture and sound
import os,sys
os.chdir('nadir.d')
from walk import *
FRAME=70908
class Fight:
    def __init__(s,film=False):
        g=s.g=Game(False)
        if film: from film import Rec; g.p=Rec(g.z); g.z.set_tracer(g.p); g.p.on=True
        g.start(); s.log=[]; s.n=s.hits=0
    def f(s,k='',god=True):
        if god: s.g.put('hp',5)
        s.log.append(s.g.frame(k)); s.n+=1; s.hits+=god and s.g.b('hp')<5
    def enter(s):
        g=s.g
        while g.b('where')==0: s.f('P')
        s.log.clear(); s.n=s.hits=0
        for _ in range(40): s.f('P')
        assert g.b('lair')==sym['FIRST'] and g.b('stage')==0,'it woke too soon'
    def go(s,x,near=4): h=s.g.b('hero',3); return '' if abs(h-x)<near else 'P' if h<x else 'O'
    def keys(s,dark):
        """What a careful player does: be under the open eye, off the light when it burns, and climb in the dark."""
        g=s.g; x,y,air,out,t=g.b('hero',3),g.b('hero',5),g.b('air'),g.b('dark'),g.b('beat'); st,look,does=g.b('stage'),g.b('act'),g.b('perch')
        if st<2 or st==5: return ''
        ex=92 if look&1 or not look else 140; fire='W_' if s.n%10==0 else 'W'
        for o in('orb0','orb1'):
            if st<4 and g.b(o) and g.b(o,5)<120 and abs(g.b(o,3)+4-x-12)<20: return 'P' if g.b(o,3)+4<x+12 and x<150 or x<76 else 'O'
        if st==2:
            if does&1 and 48<=t<92: return s.go(56 if x<116 else 176) if t<60 else ''         # out of the light
            return s.go(ex,3) or (fire if 37<t<48 else '')
        if st==3:
            inside=62<x<178; left=x<120
            if not inside: return s.go(44 if left else 196) if t>=47 or t<3 else ('S' if s.n%4==0 and (36<x<62 or 178<=x<204) else '')+('P' if left else 'O')
            if inside:
                if t>=47 or t<3:
                    if t>66: return 'Q' if s.n%2 else ''
                    return ('S' if s.n%4==0 and (x<80 or x>158) else '')+('O' if ex==92 else 'P')
                return s.go(ex,3) or (fire if 37<t<47 else '')
        if st==4:
            left=x<120
            if not dark: return s.go(30 if left else 200)
            if y>100: return s.go(56 if left else 176) or 'Q' if t>94 or t<20 else s.go(56 if left else 176) or 'Q'
            if not out and y>70: return 'F' if s.n%2 else ''
            tx,ty=(32,60) if y>75 else (56,36)
            if not left: tx=232-tx
            if not air and y==36: return '_'+('P' if left else 'O')
            return s.go(tx,3)+('Q' if air or s.n%2 else '')
        return ''
    def play(s,dark,limit=9000):
        g=s.g; s.enter(); st=[]; r=7
        while not g.mark('first'):
            s.f(s.keys(dark)); assert s.n<limit,('it never ends',g.b('stage'),g.b('bosshp'))
            if g.b('stage')>1 and g.b('bosshp')!=r: r=g.b('bosshp'); st.append(s.n)
        for _ in range(100): s.f('')
        assert g.b('lair')==0 and g.b('foe0')==0,'it is still awake'
        while g.b('where')==1: s.f('P'); assert s.n<limit+500,'the stone holds'
        return 'over',st
def report(name,s,r):
    t=[v for v in s.log if v<200000]; return f'{name:8} {r[0]} hurt {s.hits:2} frames {len(t)} mean {sum(t)//len(t)} max {max(t)} late {sum(v>FRAME for v in t)} rays {r[1]}'
def one(how):
    s=Fight(); g=s.g
    if how=='lost':
        s.enter()
        while not g.b('over'): s.f('',False); assert s.n<9000,'it cannot hurt'
        n=s.n
        for _ in range(400): s.f('',False)
        assert g.b('where')==0 and g.b('hp')==g.b('maxhp'),'not back at the lamp'; s.enter(); [s.f('') for _ in range(300)]; assert g.b('stage')==2,'no second try'
        return report(how,s,('lost',n))
    if how=='light':                                    # the lamp never out: up to the last ray, and no further
        s.enter()
        while s.n<3000: s.f(s.keys(False))
        assert g.b('stage')==4 and g.b('bosshp')==1,('the last ray needs the dark',g.b('stage')); return report(how,s,('goes on',1))
    r=s.play(True); assert s.hits<5,'more than a life'; return report(how,s,r)
if __name__=='__main__':
    from multiprocessing import Pool
    Game()                                              # loads the tape once
    if 'film' in sys.argv:
        import film; s=Fight(True); [s.f('') for _ in range(60)]; s.play(True); film.write(s.g.p,'../first.mp4'); sys.exit()
    with Pool(3) as p: print('\n'.join(p.map(one,('dark','light','lost'))))
