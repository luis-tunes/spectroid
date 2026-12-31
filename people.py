# Plays the game as people do, late and with slips, and counts what it costs them.
#   python3 people.py           three kinds of player, four games each
#   python3 people.py 40 new    forty games of one kind
# A player sees the foes as they were some frames ago, follows a way through the room
# with the hero's own physics, and leaves it when what was seen would touch the hero.
import sys,random
from collections import Counter,deque
from multiprocessing import Pool
import world
from walk import Plan,s16,sym
from game import Game
# frames late, slips a hundred choices, how far ahead, detours a room, pulses between shots
KIND=dict(new=(20,22,24,2,16),fair=(14,10,36,1,12),good=(9,3,48,0,8))
HARM={7,15,16,17}; room=world.names.index
GOALS=[('lamp','THE LANTERN'),('house',"KEEPER'S HOUSE"),('ember','HOURGLASS'),('crust','GREAT COG'),('wick','WICKWORKS'),('falena','THE LENS'),('end','DEEP SHAFT')]
LIMIT=30000
class Stop(Exception): pass
class Player:
    def __init__(s,seed,kind):
        s.late,s.slip,s.far,s.detours,s.pulse=KIND[kind]; s.rnd=random.Random(seed)
        g=s.g=Game(False); g.start(); s.n=0; s.seen=deque(maxlen=s.late+9); s.hurt=Counter(); s.cause=Counter(); s.died=Counter(); s.time=Counter(); s.first={}; s.low={}
        s.been=set()
    def f(s,k=''):
        """A frame. What is seen, who is hurt, and where."""
        g=s.g; r=g.b('where'); h=g.b('hp'); g.frame(k); s.n+=1; s.time[r]+=1
        if g.b('hp')<h and g.b('where')==r: s.hurt[r]+=1; s.cause[r,'dive' if r==room('THE LENS') and g.b('foe0',10) else 'dust' if r==room('THE LENS') else g.b('foe0')]+=1
        s.low[r]=min(s.low.get(r,99),g.b('hp'))
        if g.b('where')!=r: s.seen.clear()
        s.first.setdefault(g.b('where'),(s.n,g.b('hp'))); s.seen.append(s.look())
        if g.b('over')==2:
            s.died[r]+=1; s.late=max(8,s.late-2)          # and learns a little
            while g.b('over'): g.frame(''); s.n+=1
            s.seen.clear()
        if s.n>LIMIT: raise Stop
    def look(s):
        m=s.g.m; L=[]
        for i in range(4):
            a=sym['foe0']+i*sym['OBJ']; k=m[a]
            if k in HARM and (k!=15 or m[a+11]&64): L.append((i,k,m[a+3]+12,m[a+5]+(20 if k==15 else 8),12,18))
        for i in range(3):
            a=sym['orb0']+i*sym['OBJ']
            if m[a]==1: L.append((9+i,0,m[a+3]+4,m[a+5]+4,8,14))
        return L
    def state(s):
        g=s.g; h=sym['hero']; w=lambda a:g.m[a]+256*g.m[a+1]; b=lambda v:v-256 if v&128 else v
        return g.m[h+3],w(h+4),s16(w(h+8)),g.b('air'),g.b('wasy'),b(g.b('pace')),b(g.b('part')),g.b('want'),g.b('edge')
    def foes(s):
        """Where they seem to be, and where they seem to go."""
        if len(s.seen)<=s.late: return []
        old=s.seen[-s.late-1]; was={o[0]:o for o in s.seen[max(0,len(s.seen)-s.late-9)]}; L=[]
        for i,k,x,y,w,h in old:
            p=was.get(i); n=8 if p else 1; L.append((x,y,(x-p[2])/n if p else 0,(y-p[3])/n if p else 0,w+2,h+2))
        return L
    def safe(s,p,st,keys,foes):
        """Frames until these keys lead into a foe."""
        old=0
        for t,(d,j) in enumerate(keys):
            st=p.tick(st,d,j,j and not old); old=j; x,y=st[0]+12,(st[1]>>8)+15; a=t+s.late
            for fx,fy,vx,vy,w,h in foes:
                if abs(x-fx-vx*a)<w and abs(y-fy-vy*a)<h: return t
            if st[0]==0 or st[0]>=230 or st[1]>>8>=148: break
        return 99
    def keys(s,d,j): return {1:'P',-1:'O',0:''}[d]+('Q' if j else '')
    def go(s,goal,tries=20):
        """To where goal says, or out of the room."""
        g=s.g; r=g.b('where'); D=sum(s.died.values()); path=[]
        while g.b('where')==r and sum(s.died.values())==D:
            if g.b('stun') or g.b('freeze'): s.f(''); path=[]; continue
            st=s.state()
            if goal(st): return True
            if not path:
                p=Plan(g); q=p.find(st,goal,60000)
                if q is None:
                    s.stay(12); tries-=1
                    if tries<1: return False
                    continue
                path=[(d,j) for d,j,n in q for _ in range(n)]
            foes=s.foes(); slip=s.rnd.randrange(100)<s.slip
            if slip and s.rnd.random()<.5: [s.f('') for _ in range(s.rnd.randrange(4,24))]; path=[]; continue
            if foes and not slip:
                if s.shoot(): path=[]; continue
                ahead=path[:s.far]; ahead+=[(0,0)]*(s.far-len(ahead)); t=s.safe(p,st,ahead,foes)
                if t<99:
                    best=max(((s.safe(p,st,([(d,1)]*24+[(d,0)]*s.far)[:s.far] if j else [(d,0)]*s.far,foes),d==path[0][0],j,s.rnd.random(),d) for d in(path[0][0] or 1,-(path[0][0] or 1),0) for j in(0,1)))
                    if best[0]>t:
                        d,j=best[4],best[2]
                        for i in range(26 if j else 8):
                            s.f(s.keys(d,j and i<24))
                            if g.b('where')!=r or g.b('stun'): break
                        path=[]; continue
            for d,j in path[:8]:
                s.f(s.keys(d,j))
                if g.b('where')!=r or g.b('stun') or g.b('freeze'): path=[]; break
            else: path=path[8:]
            if path==[] and g.b('where')==r and not g.b('stun') and goal(s.state()): return True
        return g.b('where')!=r
    def shoot(s):
        """At what is level, near enough, and can be broken or turned."""
        g=s.g; x,y=g.b('hero',3)+12,g.b('hero',5)+15
        if not g.mark('lamp') or len(s.seen)<=s.late or g.b('air'): return False
        L=[(abs(o[2]-x),o[2],o[1]) for o in s.seen[-s.late-1] if o[1] in(7,15,17) and abs(o[3]-y)<14 and abs(o[2]-x)<110]
        if not L: return False
        dist,fx,k=min(L)
        if dist<34 or k==17 and s.rnd.random()<.6: return False
        d='P' if fx>x else 'O'
        if (g.b('face')==1)!=(d=='P'): s.f(d)
        s.f('_'); [s.f('') for _ in range(s.pulse)]; return True
    def stay(s,n,until=lambda:False):
        """Wait with open eyes, and get out of the way."""
        g=s.g; r=g.b('where'); D=sum(s.died.values())
        while n>0 and g.b('where')==r and not until() and D==sum(s.died.values()):
            foes=s.foes(); d=j=0
            if foes and not g.b('stun') and s.rnd.randrange(100)>=s.slip:
                p=Plan(g); st=s.state(); t,_,j,_,d=max((s.safe(p,st,([(d,1)]*24+[(d,0)]*s.far)[:s.far] if j else [(d,0)]*s.far,foes),not d and not j,j,s.rnd.random(),d) for d in(0,1,-1) for j in(0,1))
            for i in range(26 if j else 8):
                if g.b('where')==r: s.f(s.keys(d,j and i<24)); n-=1
    def side(s,w): return s.go({'E':lambda t:t[0]>=230,'W':lambda t:t[0]==0,'S':lambda t:t[1]>>8>=148,'N':lambda t:t[1]>>8<2 and t[2]<0}[w])
    def spot(s):
        """Somewhere on a floor, to see what is there."""
        a=world.rooms[s.g.b('where')][2]; L=[(x*8,y*8-28) for y in range(5,19) for x in range(3,26) if all(a[y][x+i] in'=#' for i in range(3)) and all(a[y-k][x+i] not in'=#RLHXp' for k in(1,2,3) for i in range(3))]
        x,y=s.rnd.choice(L); s.go(lambda t:t[3]==0 and abs(t[0]-x)<5 and abs((t[1]>>8)-y)<10,tries=1)
    def done(s,m): return s.g.b('powers')&4 if m=='ember' else s.g.b('where')==room('DEEP SHAFT') if m=='end' else s.g.mark(m)
    def way(s,to):
        """The next door to a room, by the shortest way on the map that is open."""
        a=s.g.b('where'); shut={('WEIGHT LANDING','S'),('GREAT COG','S') if not s.g.mark('crust') else 0,('WICKWORKS','W') if not s.g.mark('falena') else 0,('WICKWORKS','N'),('THE ROPE','N'),('COUNTERWEIGHT','N'),("KEEPER'S HOUSE",'S') if not s.g.mark('house') else 0}
        q=deque([(a,'')]); seen={a}
        while q:
            n,w=q.popleft()
            if n==to: return w[0]
            for d,m in zip('NSWE',world.near[n]):
                if m is not None and m not in seen and (world.names[n],d) not in shut and m<=room('DEEP SHAFT'): seen.add(m); q.append((m,w+d))
        raise Stop
    def play(s):
        g=s.g
        while True:
            m,n=next(((m,n) for m,n in GOALS if not s.done(m)),(0,0)); r=g.b('where')
            if not m: return s
            if r not in s.been:
                s.been.add(r)
                if r!=room('THE LENS'): [s.spot() for _ in range(s.detours) if g.b('where')==r]
            if g.b('where')!=r: continue
            if r!=room(n):
                w=s.way(room(n))
                if world.ride(r)&2 and w=='S':
                    if s.go(lambda t:t[3]==0 and t[1]>>8==100 and 100<=t[0]<=130):
                        for _ in range(40):
                            s.f('D')
                            if g.b('where')!=r: break
                        while g.b('ride'): s.f('')
                else: s.side(w)
            else: getattr(s,'do_'+m)()
    def do_lamp(s): s.go(lambda t:s.g.mark('lamp') or t[3]==0 and 66<=t[0]<=82 and t[1]>>8==100); s.f('')
    def do_house(s):
        r=s.g.b('where'); s.go(lambda t:t[3]==0 and abs(t[0]-98)<3 and t[1]>>8==116)
        for i in range(40):
            if s.g.b('where')==r: s.f('W_' if i==20 else 'P' if i<2 else 'W')
        if s.g.mark('house'): s.stay(90)
    def do_ember(s):
        i=sym['item']; x,y=s.g.m[i+3]+12,s.g.m[i+5]+8; s.go(lambda t:abs(t[0]+12-x)<12 and abs((t[1]>>8)+15-y)<18 and t[3]==0); s.f('')
    def throw(s,x):
        r=s.g.b('where'); s.go(lambda t:t[3]==0 and abs(t[0]-x)<3 and t[1]>>8==116)
        for i in range(4+22):
            if s.g.b('where')==r: s.f('P' if i<2 else 'A' if i>3 else '')
        s.f(''); s.stay(60)
    def do_crust(s): s.throw(56)
    def do_wick(s): s.throw(104); s.stay(120,lambda:s.g.mark('wick'))
    def do_falena(s):
        g=s.g; r=g.b('where'); past=deque(maxlen=s.late+1); D=sum(s.died.values()); n=0; hold=''
        while g.b('where')==r and not g.mark('falena') and sum(s.died.values())==D:
            past.append({k:g.b(*k) if isinstance(k,tuple) else g.b(k) for k in(('foe0',10),('foe0',3),('foe0',7),'act','perch','stage',*((o,i) for o in('orb0','orb1','orb2') for i in(0,3)))})
            v=past[0]; x=g.b('hero',3); d=''; n+=1
            if n%8==0 and s.rnd.randrange(100)<s.slip: hold=s.rnd.choice(('','O','P')); [s.f(hold) for _ in range(s.rnd.randrange(4,16))]; continue
            if v['foe0',10]:
                fx,right=v['foe0',3],v['foe0',7]<128; fx+=(2.5 if right else -2.5)*s.late
                d='Q' if g.b('air') or 74<x<158 and 0<(x-fx if right else fx-x)<46 else ''
            else:
                for o in('orb0','orb1','orb2'):
                    if v[o,0] and abs(v[o,3]+4-x-12)<18: d='P' if (v[o,3]+4<x+12 and x<206) or x<20 else 'O'
                if not d and v['act']&2: d='O' if x>10 and v['perch']==2 else 'P' if x<206 and v['perch']!=2 else ''
                elif not d and v['stage']==0:
                    dx=(36 if v['perch']==2 else 196)-x; d=('W_' if n%(s.pulse*3)==0 else 'W') if abs(dx)<12 else 'P' if dx>0 else 'O'
                if d in('P','O') and any(v[o,0] and 0<(v[o,3]+4-x-12)*(1 if d=='P' else -1)<40 and abs(v[o,3]+4-x-12)>=18 for o in('orb0','orb1','orb2')): d=''       # not back under it
            s.f(d)
def one(a):
    s=Player(*a); end=True
    try: s.play()
    except Stop: end=False
    return a[1],end,s.n,dict(s.hurt),dict(s.died),dict(s.time),dict(s.first),s.g.b('where'),dict(s.low),dict(s.cause)
def main(n,kinds):
    Game()                                      # loads the tape once
    with Pool() as p: R=p.map(one,[(i,k) for k in kinds for i in range(n)],1)
    for k in kinds:
        L=[r for r in R if r[0]==k]; ok=[r for r in L if r[1]]; mean=lambda i,m:sum(r[i].get(m,0) for r in L)/n
        print(f'{k}: {len(ok)} of {n} through, {sum(r[2] for r in ok)/max(len(ok),1)/3000:.1f} minutes, fell {sum(sum(r[4].values()) for r in L)/n:.1f} times',[world.names[r[7]] for r in L if not r[1]] or '')
        print(f'  {"":16}{"hurt":>6}{"fell":>6}{"secs":>6}{"life on entry":>15}{"lowest":>8}')
        c=sum((Counter(r[9]) for r in L),Counter()); print('  by',{f'{world.names[m]} {w}':round(v/n,1) for (m,w),v in c.items()})
        for m,name in enumerate(world.names):
            F=[r[6][m][1] for r in L if m in r[6]]; O=[r[8][m] for r in L if m in r[8]]
            if F and m<room('DEEP SHAFT'): print(f'  {name:16}{mean(3,m):6.1f}{mean(4,m):6.1f}{mean(5,m)/50:6.0f}{sum(F)/len(F):15.1f}{sum(O)/len(O):8.1f}')
if __name__=='__main__':
    a=sys.argv[1:]; n=int(a.pop(0)) if a and a[0].isdigit() else 4; main(n,a or list(KIND))
