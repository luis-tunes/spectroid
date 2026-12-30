# Plans each leg of the journey with a copy of the physics, then plays it on the real tape.
import sys
from collections import deque
from game import *
GRAV=0x38; LEAP=-0x4B0
def s16(v): return v-65536 if v&0x8000 else v
class Plan:
    def __init__(s,g): s.c=[g.m[sym['CELL']+i] for i in range(704)]; s.wings=g.b('powers')&1
    def at(s,x,y): return s.c[(y>>3)*32+((x&255)>>3)] if 0<=y<176 else 0
    def hard(s,x,y): return s.at(x,y) in(1,3,4)
    def floor(s,x,y,air,was):
        fy=y+28
        for bx in(x+8,x+15):
            if s.hard(bx,fy): return True
            if s.at(bx,fy)==2 and (not air or ((was+27)^fy)&0xF8): return True
        return False
    def tick(s,st,d,hold,press):
        x,yy,vy,air,was=st; y=yy>>8
        if d:
            fx=x+(18 if d>0 else 5)
            if not any(s.hard(fx,y+k) for k in(3,15,27)):
                n=x+2*d
                if 0<=n<231: x=n
        if press and (air==0 or air==1 and s.wings): air=1 if air==0 else 2; vy=LEAP
        if air==0 and not s.floor(x,y,air,was): air=1; vy=0
        if air:
            vy+=GRAV if vy>=0 or hold else GRAV*3
            if vy>=0x600: vy=0x5FF
            was=yy>>8; n=yy+vy
            if vy<0:
                n=max(n,0); 
                if s.hard(x+8,(n>>8)+2) or s.hard(x+15,(n>>8)+2): yy=was<<8; vy=0
                else: yy=n
            else:
                yy=n
                if s.floor(x,yy>>8,air,was): yy=((((yy>>8)+28)&0xF8)-28)<<8; vy=0; air=0
        return x,yy,vy,air,was
    def find(s,st,goal,limit=400000):
        q=deque([(st,False)]); par={(st,False):None}; seen={}
        M=4
        while q and len(par)<limit:
            cur=q.popleft(); st0,held=cur
            for d in(1,-1,0):
                for j in(0,1):
                    st=st0; done=False; n=0
                    for f in range(M):
                        st=s.tick(st,d,j,j and not held and f==0); n+=1
                        if goal(st): done=True; break
                        if st[1]>>8>=148 or st[0]==0 or st[0]>=230 or (st[1]>>8<2 and st[2]<0): break
                    out=st[1]>>8>=148 or st[0]==0 or st[0]>=230 or (st[1]>>8<2 and st[2]<0)
                    k=(st[0]>>2,st[1]>>10,st[2]>>8,st[3],j)
                    if done or not out and k not in seen:
                        seen[k]=1; nx=(st,bool(j)); 
                        if nx in par and not done: continue
                        if done:
                            path=[(d,j,n)]; c=cur
                            while par[c]: path.append(par[c][1]); c=par[c][0]
                            return path[::-1]
                        par[nx]=(cur,(d,j,n)); q.append(nx)
        return None
class Walker:
    def __init__(s,g,rec=None): s.g=g; s.rec=rec; s.n=0; s.late=0; s.god=True
    def f(s,k=''):
        if s.god: s.g.put('hp',max(s.g.b('hp'),3))
        t=s.g.frame(k); s.n+=1; s.late+=t>70908 and t<200000
        if s.rec: s.rec(s.g)
    def state(s):
        g=s.g; w=lambda a:g.m[a]+256*g.m[a+1]; h=sym['hero']; return g.m[h+3],w(h+4),s16(w(h+8)),g.b('air'),g.b('wasy')
    def go(s,goal,name):
        room=s.g.b('where'); s.f(''); p=Plan(s.g); path=p.find(s.state(),goal)
        if path is None: shot(s.g.scr(),'stuck.png'); raise RuntimeError(f'no way: {name} from {s.g.pos}')
        for d,j,n in path:
            for _ in range(n): s.f({1:'P',-1:'O',0:''}[d]+('Q' if j else ''))
        s.f(''); print(f'{name:28} {s.n:6} frames  at {s.g.pos} hp {s.g.b("hp")} late {s.late}')
    def side(s,w,name): 
        r=s.g.b('where'); s.go({'E':lambda t:t[0]>=230,'W':lambda t:t[0]==0,'S':lambda t:t[1]>>8>=148,'N':lambda t:t[1]>>8<2 and t[2]<0}[w],name)
        assert s.g.b('where')!=r,('did not leave',s.g.pos)
    def item(s,name):
        i=sym['item']; ix,iy=s.g.m[i+3]+12,s.g.m[i+5]+8; assert s.g.m[i],'no item'
        s.go(lambda t:abs(t[0]+12-ix)<12 and abs((t[1]>>8)+15-iy)<18 and t[3]==0,name); 
        for _ in range(3): s.f('')
        assert s.g.m[i]==0,('not taken',s.g.pos)
    def near(s,x,name): s.go(lambda t:t[3]==0 and abs(t[0]-x)<3 and t[1]>>8==116,name)
def journey(w,show=lambda:None):
    g=w.g
    w.side('E','leave the crash'); w.side('E','gate'); w.side('E','spire'); w.item('WINGS'); w.side('W','back'); w.side('W','back'); w.side('S','down the hole')
    w.side('W','to the armoury'); w.item('ROCKETS'); w.side('E','back')
    w.side('E','bone garden'); w.side('E','skull nest'); w.item('TANK 1'); w.side('W','back'); w.side('W','back'); w.side('S','deeper')
    w.near(60,'face the red door'); [w.f('O') for _ in range(3)]; w.f('A'); [w.f('') for _ in range(40)]; assert g.b('doors')&1,'door shut'
    w.side('W','silent garden'); w.item('TANK 2'); w.side('E','back'); w.side('E','turbine')
    w.near(186,'face the second door'); [w.f('P') for _ in range(3)]; w.f('A'); [w.f('') for _ in range(40)]; assert g.b('doors')&2,'door shut'
    w.side('E','shrine of haste'); w.item('HASTE'); w.side('W','back'); w.side('W','back'); w.side('S','pipe hall')
    w.near(36,'face the barrier'); dash(w,'O'); assert g.b('where')==12,g.pos; w.item('TANK 3')
    w.side('E','back'); dash(w,'P'); w.near(190,'the other barrier'); dash(w,'P'); assert g.b('where')==14,g.pos
    w.side('E','engine'); print('NADIR at',g.pos,'frames',w.n)
def dash(w,k):
    w.f(k); w.f(''); 
    for _ in range(30): w.f('')
    w.f(k+'S')
    for _ in range(26):
        r=w.g.b('where'); w.f(k)
        if w.g.b('where')!=r: break
    for _ in range(20): w.f('')
def fight(w,show=lambda:None):
    g=w.g; f=0; hits=0
    while not g.b('over') and f<12000:
        x,y,air=g.b('hero',3),g.b('hero',5),g.b('air'); k=''
        want=206 if (f//900)%2==0 else 20
        if g.b('open'):
            if air==0 and y>100 and abs(x-want)>4: k='P' if x<want else 'O'
            elif air==0 and y>100: k='Q'+('O' if want>100 else 'P')
            elif air==0: k='Q' if f%3==0 else ('O' if x>120 else 'P')
            else: k=('Q' if f%4 else '')+('_' if f%7==0 else '')+('A' if f%19==0 else '')
        else:
            orb=[(abs(g.b(o,3)-x),g.b(o,3)) for o in('orb0','orb1','orb2') if g.b(o)==1]
            foe=[(abs(g.b(o,3)-x),g.b(o,3),g.b(o,5)) for o in('foe0','foe1') if g.b(o)==6]
            if foe:
                foe.sort(); d,fx,fy=foe[0]; k='P' if fx>x else 'O'; k='' if g.b('face')==(1 if fx>x else 255) and d<70 else k
                if f%8==0: k+='_'
                if f%70<16: k+='Q'
        w.f(k); f+=1
        if f%600==0: print('fight',f,'boss',g.b('bosshp'),'hp',g.b('hp'),g.pos,'open',g.b('open'))
    print('fight over',f,'over',g.b('over'),'boss',g.b('bosshp'),'late',w.late); return f
def death(w):
    """Without the safety net: the hero can die, and starts the room again."""
    g=w.g; w.god=False; g.put('hp',1); g.put('safe',0); g.put('hero',200,3)
    for i in range(1500):
        w.f('')
        if g.b('over')==2: break
    assert g.b('over')==2,'cannot die'
    for _ in range(130): w.f('')
    assert g.b('over')==0 and g.b('hp')==g.b('maxhp'); print('died and came back')
def aims(w):
    """A shot goes where the lamp points, beam and rocket, both ways."""
    g=w.g; sg=lambda v:(v>0)-(v<0); word=lambda n,o:s16(g.b(n,o)+256*g.b(n,o+1))
    for keys,air,way in(('P',0,(1,0)),('W',0,(0,-1)),('PW',0,(1,-1)),('OW',0,(-1,-1)),('O',0,(-1,0)),('D',1,(0,1)),('PD',1,(1,1)),('OD',1,(-1,1))):
        for shoot in'_A':
            for _ in range(70): w.f('')
            g.put('hero',120,3); g.put('ammo',5); w.f(''); assert g.b('air')==0
            if keys in('W','D'): w.f('P')
            if air: [w.f('Q') for _ in range(12)]
            w.f(keys); w.f(keys+shoot); got=sg(word('shot0',6)),sg(word('shot0',8))
            assert got==way,(keys,shoot,got,way)
    print('aims eight ways')
def light(w):
    """The signal lights the scenery, never the rock, and leaves nothing behind."""
    g=w.g; w.side('E','leave the crash'); lit=dark=rest=0
    for i in range(420):
        w.f(''); hot=set()
        for o in range(14):
            h=sym['hero']+o*sym['OBJ']
            for c in(12,20):
                x,y,n=g.m[h+c],g.m[h+c+1],g.m[h+c+2]
                if n: hot|={r*32+k for r in range(y//8,(y+n+7)//8) for k in range(x,x+5)}
        d=[c for c in range(704) if c not in hot and g.m[0x5800+c]!=g.m[0x7600+c]]
        assert all(g.m[0x5800+c]=={1:5,2:3}[g.m[0x7600+c]] and g.m[sym['CELL']+c]==0 for c in d),i
        lit=max(lit,len(d)); rest=0 if d else rest+1; dark=max(dark,rest)
    assert lit>40 and dark>250,(lit,dark); print('light falls on',lit,'cells')
def tunes(w):
    """The machine plays every tune as it was written."""
    import music
    g=w.g; order=(0,1,8,11,12,2,3,9,6,7,4,5,10)
    for n,(bars,loop) in music.TUNES.items():
        R=np.concatenate([music.regs(b) for b in bars]); g.to('isr'); m=g.m; a=sym['T_'+n.upper()]
        for v,o in((a&255,0),(a>>8,1)): g.put('song',v,o)
        g.put('tunebank',sym['B_'+n.upper()]|16); g.put('left',0); g.put('sfx',0); g.put('sfx',0,1)
        for i in range(len(R)+24):
            f=R[i if i<len(R) else loop*96+i-len(R)]; g.p.env=-1; g.to('isr.quiet'); got=[g.p.ay[r] for r in order]; want=[int(f[r]) for r in order]
            assert got==want and g.p.env==f[13],(n,i,got,want,g.p.env,f[13])
            g.to('isr')
    print('plays every tune')
def pulse(w):
    """A new zone waits for the pulse, then starts on its first note."""
    import music
    g=w.g; order=(0,1,8,11,12,2,3,9,6,7,4,5,10); first=music.regs(music.TUNES['overgrowth'][0][0])[0]
    for wait in(3,40,60):
        g.put('where',0); g.put('playing',0); g.put('fanfare',1); [w.f('') for _ in range(100)]
        while g.b('beat')!=wait: g.to('isr'); g.to('isr.quiet')
        g.put('where',4); g.put('fanfare',1); w.f(''); n=0
        while g.b('next',1): last=g.b('beat'); g.to('isr'); g.to('isr.quiet'); n+=1; assert n<=48,'it never comes'
        assert last in(47,95) and [g.p.ay[r] for r in order]==[int(first[r]) for r in order],(wait,last)
    g.put('where',0); print('tunes change on the pulse')
def weight(w):
    """A jump does not silence a wound, a wound silences a jump."""
    g=w.g; now=lambda:g.b('sfxnow')+256*g.b('sfxnow',1)
    for _ in range(80): w.f('')
    w.f('Q'); assert now()==sym['sfxjump'] and g.b('sfx',1)
    g.put('safe',0); g.put('foe0',1+6); g.put('foe0',g.b('hero',3),3); g.put('foe0',g.b('hero',5)+8,5); g.put('foe0',9,28)
    for _ in range(3): w.f('Q')
    assert now()==sym['sfxhurt'],'the wound is not heard'
    g.put('foe0',0); g.put('air',0); w.f(''); w.f('Q'); assert g.b('air')==1 and now()==sym['sfxhurt'],'the jump cuts the wound'
    print('heavy sounds win')
def new(): g=Game(False); g.start(); return Walker(g)
def part(k):
    w=new(); g=w.g
    if k=='death': w.side('E','leave the crash'); death(w)
    elif k=='aims': aims(w)
    elif k=='tunes': weight(w); pulse(w); tunes(w)
    elif k=='light': light(w)
    else:
        journey(w); fight(w); assert g.b('over')==1
        for _ in range(300): w.f('')
        w.f('_'); [w.f('') for _ in range(5)]; assert g.pos[0]==0 and g.b('powers')==0
        print('finished, and started again;',w.late,'late frames of',w.n)
if __name__=='__main__':
    from multiprocessing import Pool
    Game()
    with Pool(4) as p: p.map(part,('play','death','aims','tunes','light'),1)
    print('ok')
