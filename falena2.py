# Plays the second meeting with Falena on moth.tap: with care, in the light, and lost.
#   python3 falena2.py           all three at once
#   python3 falena2.py film      falena2.mp4, a try at it, picture and sound
import os,sys
os.chdir('moth.d')
from walk import *
FRAME=70908
LAMPS=((44,104),(212,104),(124,136))
class Fight:
    def __init__(s,film=False):
        g=s.g=Game(False)
        if film: from film import Rec; g.p=Rec(g.z); g.z.set_tracer(g.p); g.p.on=True
        g.start(); s.log=[]; s.n=s.hits=s.press=0
    def f(s,k='',god=True):
        if god: s.g.put('hp',5)
        s.log.append(s.g.frame(k)); s.n+=1; s.hits+=god and s.g.b('hp')<5
    def enter(s):
        g=s.g
        while g.b('where')==0: s.f('O')
        s.log.clear(); s.n=s.hits=0
        for _ in range(10): s.f('O')
        assert g.b('lair')==sym['BOSS'] and g.mark('falena') and g.b('again'),'not the second time'
    def go(s,x,near=4): h=s.g.b('hero',3); return '' if abs(h-x)<near else 'P' if h<x else 'O'
    def keys(s,dark):
        """What a careful player does: light a lamp, put out her own, walk away, and shoot her while she drinks."""
        g=s.g; x,y,air,out,beat=g.b('hero',3),g.b('hero',5),g.b('air'),g.b('dark'),g.b('beat'); sip,burn=g.b('sip'),g.b('burn',1); home=g.b('perch'); st=g.b('stage')
        if st or g.b('did')==255: return ''
        fx,fy,time=g.b('foe0',3),g.b('foe0',5),g.b('foe0',10); right=g.b('foe0',7)<128
        for o in('orb0','orb1'):
            if g.b(o) and abs(g.b(o,3)+4-x-12)<18: return 'P' if (g.b(o,3)+4<x+12 and x<206) or x<20 else 'O'
        i=next((i for i in(0,2,1) if g.m[sym['ABASE']+(LAMPS[i][1]//8-1)*32+LAMPS[i][0]//8-1]!=1),None)
        if i is None: return ''
        lx,ly=LAMPS[i]; side=-1 if i==1 or i==2 and home==2 else 1; far=lx-12+side*56     # where to wait, clear of her way out
        if burn:
            if dark and not out and sip==0: return 'F' if s.n%2 else ''
            if sip==2:
                if side*(x-far)<-8: return 'OP'[side>0]
                if (g.b('face')>127)!=(side>0): return 'PO'[side>0]
                if ly>120: return '_' if s.n%12==0 else ''
                if air: return 'Q'*(y>90)+'_'*(76<y<92 and s.n%10==0)
                return 'Q' if s.n%2 else ''
            return s.go(far)
        if time: return ('Q' if air or 0<(x-fx if right else fx-x)<46 and fy>70 else '')
        if beat>34 and g.b('act')&2 and not dark: return ''
        if abs(x-lx+12)<10 and (ly>120 or y<100): return 'A' if g.b('charge')<40 else ''
        if air: return 'Q'+s.go(lx-12)
        if ly<120 and y>100: return s.go(lx-12+side*28) or 'Q'
        return s.go(lx-12)
    def play(s,dark,limit=9000):
        g=s.g; s.enter(); st=[]; hp=0
        while not g.mark('falena2'):
            s.f(s.keys(dark)); assert s.n<limit,('it never ends',g.b('bosshp'))
            if g.b('bosshp')!=hp and g.b('lair'): hp=g.b('bosshp'); st.append(s.n)
        for _ in range(200): s.f('')
        assert g.b('lair')==0 and g.b('foe0')==0,'she is still here'
        while g.b('where')==1: s.f('P'); assert s.n<limit+500,'the stone holds'
        return 'over',st
def report(name,s,r):
    t=[v for v in s.log if v<200000]; return f'{name:8} {r[0]} hurt {s.hits:2} frames {len(t)} mean {sum(t)//len(t)} max {max(t)} late {sum(v>FRAME for v in t)} given {r[1]}'
def one(how):
    s=Fight(); g=s.g
    if how=='lost':
        s.enter()
        while not g.b('over'): s.f('',False); assert s.n<9000,'she cannot hurt'
        n=s.n
        for _ in range(400): s.f('',False)
        assert g.b('where')==0 and g.b('hp')==g.b('maxhp'),'not back at the lamp'; s.enter(); [s.f('') for _ in range(150)]; assert g.b('bosshp')==0,'no second try'
        return report(how,s,('lost',n))
    if how=='light':
        s.enter()
        while s.n<3000: s.f(s.keys(False))
        assert g.b('bosshp')==0,'she came to a lamp though she saw her'; return report(how,s,('goes on',[]))
    r=s.play(True); assert s.hits<5,'more than a life'; return report(how,s,r)
if __name__=='__main__':
    from multiprocessing import Pool
    Game()                                              # loads the tape once
    if 'film' in sys.argv:
        import film; s=Fight(True); [s.f('') for _ in range(60)]; s.play(True); film.write(s.g.p,'../falena2.mp4'); sys.exit()
    with Pool(3) as p: print('\n'.join(p.map(one,('dark','light','lost'))))
