# Packs rooms, sprites and music into banks, in build.
import numpy as np,subprocess,os
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
from actors import A,WATCH,FALENA,CHOIR,TURN,wing,singer
import world,first,music,rock
os.chdir(world.DIR)
from paint import show,pal,B
z=np.load('rooms.npz')
def zx0(d):
    open('q.bin','wb').write(d); subprocess.run([os.environ.get('ZX0','zx0'),'-f','q.bin'],capture_output=True,check=True)
    d=open('q.bin.zx0','rb').read(); os.remove('q.bin'); os.remove('q.bin.zx0'); return d
banks={k:bytearray() for k in(0,4,6,1,3,7)}; full=lambda b: {7:0x2A00,4:0x2900,3:0x3080,6:0x3700}.get(b,16384)      # far.asm ends bank 7, swift.asm, foes.asm and light.asm bank 4, choir.asm, first.asm and moves.asm bank 3, events.asm bank 6
def put(d,order):
    b=next(b for b in order if len(banks[b])+len(d)<=full(b)); a=0xC000+len(banks[b]); banks[b]+=d; return b,a
f=open('data.inc','w'); tab=[]
STILL=('wing','ember','haste','tank','cape','snuff','salt','spin0','spin1','dust0','dust1','dust2','sing','urch0','urch1','bell0','bell1'); ONE=(*STILL,'boom0','boom1','boom2','moth0','moth1','wheel',*FALENA,*CHOIR,'crab','drop','eyes','blind')      # no shifts; no mirror
TWICE=('idle','idle2','salt0','salt1','shot','jump','fall','aimx')                                        # drawn often: both sides kept, to save time
def name(n):
    if len(tab)%64==62: f.write(f'S_SPARE{len(tab)} EQU {len(tab)}\n'); tab.append(tab[-1])               # a number the game keeps for itself: see renew
    f.write(f'S_{n.upper()} EQU {len(tab)}\n'); assert len(tab)<191
def spr(k,v,m,w,turn=None):
    h=v.shape[0]; out=b''; f3=16*(w==1)
    for s in range(1 if k in STILL else 4):
        if turn: v,m=turn(s)
        V=np.zeros((h,(w+1)*8),bool); M=V.copy(); V[:,s*2:s*2+w*8]=v; M[:,s*2:s*2+w*8]=m|v
        if h==28: c=np.zeros_like(M); c[:,(s>1)*8:(s>1)*8+24]=1; M|=c&(edt(~M,sampling=(1,.45))<8)   # the hero stands in the dark
        if k=='fal0' and s==2: M|=edt(~M)<9                                         # so does she, where she hangs
        t=np.stack([np.packbits(~M,axis=1),np.packbits(V,axis=1)],-1)
        if w==3:                                # the empty column stays at home, if there is one
            e=3 if s<2 else 0
            if M[:,e*8:e*8+8].any(): f3|=1<<s; assert s
            else: t=np.delete(t,e,1)
        out+=t.tobytes()
    name(k); tab.append((*put(out,(0,4,6,3)),h,f3)); assert tab[-1][1]%2==0
for n,a in music.FX.items(): f.write(f'sfx{n} EQU {0xC000+a}\n')      # the effects open every bank with a tune
a=len(music.fxs); PLAYER=656                                       # room for sound.asm, between the effects and the tunes
t,at,notes,table=music.build(music.TUNES,0xC000+a+PLAYER); banks[7]+=music.fxs+bytes(PLAYER)+t+bytes(a+len(t)&1); print('tunes',len(t))
f.write(f'PLAYER EQU {0xC000+a}\nNOTES EQU {notes}\nTABLE EQU {table}\n')
for n in music.TUNES: f.write(f'T_{n.upper()} EQU {at[n]}\nB_{n.upper()} EQU 7\n')
BOSS=32                                                                                   # as in spectroid.asm
SMALL=('shot0','wave','orb0','flash','spark','ember0','ember1','dust0','dust1','dust2','drop')
RARE=('sail','flash','spark','ember0','ember1','dust0','dust1','dust2')                    # last, for the last bank is a slow one
for k in(*(k for k in A if k not in RARE),'salt','salt0','salt1','moth0','moth1','spin0','spin1','wheel','sing','urch0','urch1','crab','drop','bell0','bell1','stove','eyes','blind',*FALENA,*CHOIR,*RARE):
    v,m=(A|WATCH|FALENA|CHOIR)[k]
    if k in SMALL: spr(k,v[:,8:16],m[:,8:16],1)
    else:
        spr(k,v,m,3,TURN.get(k))                               # some turn or step as they go
        if k in TWICE: spr(k+'_l',v[:,::-1],m[:,::-1],3)
        elif k not in ONE: name(k+'_l'); b,a,h,w=tab[-1]; tab.append((b,a,h,w|128))
f.write(f'WING EQU {put(np.packbits(wing(),axis=1).tobytes(),(7,))[1]}\n')
t=np.arange(32); th=[[abs(x%8-3.5-round(2.4*np.sin(y*np.pi/8+x//8*2.2)))<.6 and (y+x//8*13)%32<20 for x in range(24)] for y in t]      # hot air, three cells wide
f.write(f'THIRD EQU {put(np.packbits(singer(2),axis=1).tobytes()+np.packbits(np.array(th),axis=1).tobytes(),(3,))[1]}\n')
f.write(f'EYES EQU {put(b"".join(np.packbits(first.eye(k),axis=1).tobytes() for k in range(3)),(3,))[1]}\n')
rays=open('rays.inc','w'); rays.write('RAYS:\n'); [rays.write(f' db {len(r)}\n dw '+','.join(f'ABASE+{(y+2)*32+x+6}' for x,y in r)+'\n') for r in first.RAYS]; rays.close()
f.write('sprites:\n'); [f.write(f' db {b},{h}\n dw {a}\n db {w}\n') for b,a,h,w in tab]
cells={' ':0,'#':1,'=':2,'R':3,'B':4,'^':5,'~':6,'p':1,'L':8,'H':9,'X':10,'Z':11,'N':12,'z':7,'%':13,'&':13}; kinds={c:i+1 for i,c in enumerate('swrdtlcikmy')}; OPEN=63; LIT=12; kinds|=dict(v=61,u=59,q=58,e=13,g=13,n=14,f=15,a=16,o=17,h=LIT,F=BOSS,C=BOSS+1,I=BOSS+2,**{str(i):18+i for i in range(1,9)})
low=open('rooms.inc','w'); marks={}
def mark(name):
    m=marks.setdefault(name,len(world.rooms)+len(marks)); assert m<64,'too many marks'; return m
def need(s): return bytes([(128 if s[0]=='!' else 64)|mark(s.lstrip('!'))])
rec=[]
used=sorted({z[0] for z in world.zones}); size=len(used)*1152
SB=next(b for b in(6,1,3) if len(banks[b])+size<=full(b)); stone=0xC000+len(banks[SB])
for k in used: banks[SB]+=rock.pack(k)
low.write(f'STONE EQU {stone}\nB_STONE EQU {SB}\n')
for n in range(len(world.rooms)):
    bits,at=z[f'b{n}'],z[f'a{n}']; art=world.rooms[n][2]; cell=bytearray(); th=bytearray()
    for y,r in enumerate(art):
        for x,c in enumerate(r):
            cell.append(cells.get(c,0))
            if c in kinds:
                if c in 'wrdtvu': th+=need('!snuff' if c=='u' else f'!{c}{n}')      # an item, until it is taken
                elif (n,c) in world.when: th+=need(world.when[n,c])
                if c=='g':
                    if (n,c) in world.when: th=th[:-1]
                    a=need(world.when[n,c]) if (n,c) in world.when else b''; k=f'k{n}'
                    th+=a+need(k)+bytes((kinds[c],x*8+1,y*8))+a+need('!'+k)+bytes((kinds['m'],x*8,y*8))+a+need('!'+k)
                if c=='q': th+=need('rise')+bytes((LIT,x*8+1,y*8)); continue
                px=x*8+(c in 'mh' or c=='y' and n in world.whole)        # bit 0: it lights the whole scene
                if c in 'my': m=world.gives[n,c]; th+=need(m)+bytes((LIT,px,y*8))+need('!'+m)
                th+=bytes((kinds[c],px,y*8))
    if n==world.great: th+=need('rise')+bytes((kinds['q'],0,0))        # wherever she stands there
    ways=world.ride(n)
    up,down=world.lift(n,1),world.lift(n,2); far=128|down if n in world.shaft else up if up is not None and up!=world.near[n][0] else 0      # 128: down there
    if ways: th+=bytes((18,ways,far))
    if ways&2:
        for m in world.holds.get(n,()): th+=need('!'+m)+bytes((18,ways&1,0))               # the last that holds wins
    if any(c in r for r in art for c in 'Nz') or (at==0x40).any(): th+=bytes((60,int((at==0).any()),0))                    # shade, dusk and drawings follow the lamp
    if s:=[(x,c) for r in art for x,c in enumerate(r) if c in'%&']: x,c=s[0]; th+=need('fled')+bytes((56,31 if x else 1,4 if c=='&' else 0))
    if n in world.blows: ink={int(at[y,x]) for y,r in enumerate(art) for x,c in enumerate(r) if c=='^'}-{0x47}; assert len(ink)==1,(n,ink); th+=need('!'+world.blows[n])+bytes((62,*ink,0))
    for m,(i,j) in world.glows.get(n,{}).items(): assert i==0x46 or (at==i).any(); th+=need(m)+bytes((57,i,j))
    assert not((at==0x40).any() and (at==7).any()),('drawings are shown in 7',n)
    for c,m in world.opens.get(n,{}).items(): assert any(c in r for r in art); th+=need(m)+bytes((OPEN,cells[c],0))
    assert sum(c in 'kmy' for r in art for c in r)<4,('too many places',n)
    assert len(th)<64,('too many things',n)
    bits=bits&~(np.kron(np.array([[c in rock.ROCK for c in r] for r in art]),np.ones((8,8)))>0)   # the game lays the rock
    pix=np.packbits(bits,axis=1).T.tobytes(); rest=at.astype('uint8').tobytes()+bytes(cell)+bytes(th)+b'\xff'
    rec.append([zx0(pix),zx0(rest)])
print('rooms',sum(len(p) for p,_ in rec),sum(len(r) for _,r in rec),{k:len(v) for k,v in banks.items()})
jobs=sorted(((len(d),n,i) for n,r in enumerate(rec) for i,d in enumerate(r)),reverse=True)
for _,n,i in jobs: rec[n][i]=put(rec[n][i],(1,3,7,6,4,0))
byte=lambda v:255 if v is None else v
low.write('rooms:\n'); [low.write(f' db {p[0]}\n dw {p[1]}\n db {r[0]}\n dw {r[1]}\n') for p,r in rec]
low.write('names:\n'); [low.write(f' db "{s.center(16)}"\n') for s in world.names]
low.write('themes: db '+','.join(str(r[0]) for r in world.rooms)+'\n')
low.write('zones:\n'); [low.write(f' db {used.index(s)},{c>>3&7|c&64},{h},B_{t.upper()}\n dw T_{t.upper()}\n db {need(u[0])[0] if u else 0},{u[1] if u else 0}\n') for s,t,c,h,*u in world.zones]
low.write(f'SHOT EQU {mark(world.shot) if world.shot else 0}\n')
# the map: boxes as large as fit
mw,mh=(max(p[i] for p in world.at)+1 for i in(0,1)); bw=min(5,30//mw-1); bh=min(3,18//mh-1)
ox,oy=16-(mw*(bw+1)-1)//2,4+(17-mh*(bh+1))//2
low.write(f'ROOMS EQU {len(world.rooms)}\nBOXW EQU {bw}\nBOXH EQU {bh}\n')
beside=lambda n,side,dx,dy: (m:=world.near[n][side]) is not None and world.at[m]==(world.at[n][0]+dx,world.at[n][1]+dy)
chart=open('map.inc','w'); assert len(world.regions)==len(world.zones)
chart.write('regions:\n'); [chart.write(f' db "{s.center(16)}"\n') for s in world.regions]
chart.write('plan:\n')
for n,(x,y) in enumerate(world.at):
    doors=sum((beside(n,i,*d) and not world.secret(n,i))<<i for i,d in enumerate(((0,-1),(0,1),(-1,0),(1,0)))); lamp=any('k' in l for l in world.rooms[n][2])
    chart.write(f' dw {0x5800+(oy+y*(bh+1))*32+ox+x*(bw+1)}\n db {doors|lamp<<4}\n')
chart.write(f'climb: db {",".join(map(str,world.climb[1:]))}\nCLIMB EQU {len(world.climb)-2}\n')                 # the last has a counterweight
chart.close()
f.write('around:\n'); [f.write(f' db {",".join(str(byte(v)) for v in r)}\n') for r in world.near]
mark('falena'); mark('falena2'); mark('choir'); mark('first'); mark('fled'); mark('dim')
for k,v in marks.items(): low.write(f'M_{k.upper()} EQU {v}\n')
n,x,y=next(((n,r.index('q'),y) for n,(_,_,a) in enumerate(world.rooms) for y,r in enumerate(a) if 'q' in r),(255,1,1)); low.write(f'ASKS EQU {n}\nASKX EQU {x}\nASKY EQU {y}\n')
low.write(f'DIAL EQU {world.dial}\n'); low.write(f'GREAT EQU {world.great}\nDEEP EQU {world.climb[0]}\nFIRSTUP EQU {world.climb[1]}\nFLIGHT EQU {world.flight[0]}\nHAVEN EQU {world.near[world.flight[1]][1]}\n'); low.close()
# what falls: a room, how many, and for each where she must be, the frames of warning, its place and its width
cue=open('events.inc','w'); cue.write('cues:\n')
for n,l in world.falls.items():
    cue.write(f' db {n},{len(l)}\n')
    for on,wait,x,y,w in l:
        row=world.rooms[n][2][y][x:x+w]; assert w<6 and wait<128 and (all(world.rooms[n][2][k][x:x+w]=='#'*w for k in(1,19)) if on==1 else row in('#'*w,'='*w)),('nothing to fall',n,x,y,w)
        cue.write(f' db {on},{wait},{x},{y},{w}\n')
cue.write(' db 255,0\n'); cue.close()
f.write('sine: db '+','.join(str(int(round(16+16*np.sin(i*np.pi/32)))) for i in range(64))+'\n')
[f.write(f'; bank {b} {len(v)}\n') for b,v in banks.items()]
f.close()
for b in banks: assert len(banks[b])<=full(b),b; open(f'bank{b}.bin','wb').write(bytes(banks[b]).ljust(full(b),b'\0')); print('bank',b,len(banks[b]))
# title: the T of the name goes on down, a lighthouse with a window for each zone
tb=np.zeros((192,256),bool); ta=np.full((24,32),0x47)
yy,xx=np.mgrid[0:192,0:256]
def poly(p):
    r=np.zeros((192,256),bool); j=len(p)-1
    for i in range(len(p)):
        (xi,yi),(xj,yj)=p[i],p[j]
        if yi!=yj: r^=((yi>yy+.5)!=(yj>yy+.5))&(xx+.5<(xj-xi)*(yy+.5-yi)/(yj-yi)+xi)
        j=i
    return r
# letters 34 by 44: outlines, holes last
L=dict(S=[[(7,0),(34,0),(34,8),(10,8),(8,10),(8,16),(10,18),(28,18),(34,24),(34,37),(27,44),(0,44),(0,36),(24,36),(26,34),(26,28),(24,26),(6,26),(0,20),(0,7)]],
 P=[[(0,0),(27,0),(34,7),(34,20),(27,27),(8,27),(8,44),(0,44)],[(8,8),(24,8),(26,10),(26,17),(24,19),(8,19)]],
 E=[[(0,0),(34,0),(34,8),(8,8),(8,18),(27,18),(27,26),(8,26),(8,36),(34,36),(34,44),(0,44)]],
 C=[[(8,0),(34,0),(34,8),(12,8),(8,12),(8,32),(12,36),(34,36),(34,44),(8,44),(0,36),(0,8)]],
 T=[[(0,0),(34,0),(34,8),(21,8),(21,44),(13,44),(13,8),(0,8)]],
 R=[[(0,0),(27,0),(34,7),(34,19),(28,26),(34,44),(25,44),(19,27),(8,27),(8,44),(0,44)],[(8,8),(24,8),(26,10),(26,17),(24,19),(8,19)]],
 O=[[(8,0),(26,0),(34,8),(34,36),(26,44),(8,44),(0,36),(0,8)],[(12,8),(22,8),(26,12),(26,32),(22,36),(12,36),(8,32),(8,12)]],
 I=[[(13,0),(21,0),(21,44),(13,44)]],D=[[(0,0),(24,0),(34,10),(34,34),(24,44),(0,44)],[(8,8),(21,8),(26,13),(26,31),(21,36),(8,36)]])
x=12
for c in 'SPECTROID':
    r=np.zeros((192,256),bool)
    for p in L[c]: r^=poly([((a-13*(c=='I'))*.68+x,b+14) for a,b in p])
    e=r&~np.roll(r,(1,1),(0,1)); sh=1.05-(yy-14)/52; tb|=(r&(sh>B[yy%8,xx%8]))|e; x+=13 if c=='I' else 28
ta[1:3]=0x47; ta[3:5]=0x45; ta[5:8]=0x41
X,Y=xx-135.5,yy-143.5; r=np.hypot(X,Y); w=np.interp(yy,(66,76,124),(3,28,6)); u=X/w; edge=(yy-66)%14<2
body=(yy>65)&(yy<124)&(abs(X)<w+2*edge); tb|=(yy>56)&(yy<67)&(abs(X)<3)
tb|=body&((.95-.75*(u+.5)**2>B[yy%8,xx%8])|(abs(X)>w-1.5)|edge)&~((yy-66)%14==2)      # a drum, narrower at each floor
tb|=(r<5)|(abs(r-14)<1.3)|(abs(r-24)<.8)|(abs(r-31)<.8)&(xx+yy&1>0)                    # and what asks, at the bottom of it
ta[8:]=0x41; ta[16:20,15:19]=0x45; ta[17:19,16:18]=0x47
for x,y in((128,72),(136,88),(128,104)):                       # somebody left the light on
    tb[y:y+8,x:x+8]=0; tb[y+1:y+7,x+2:x+6]=1; tb[y+1,x+2]=tb[y+1,x+5]=0; ta[y//8,x//8]=0x46
raw=bytearray(6912); pk=np.packbits(tb,axis=1)
for y in range(192): o=(y&0xC0)<<5|(y&7)<<8|(y&0x38)<<2; raw[o:o+32]=pk[y].tobytes()
raw[6144:]=bytes(ta.astype('uint8').ravel()); open('title.scr','wb').write(raw)
o=np.zeros((192,256,3))
for cy in range(24):
    for cx in range(32):
        v=ta[cy,cx]; m=tb[cy*8:cy*8+8,cx*8:cx*8+8]; o[cy*8:cy*8+8,cx*8:cx*8+8]=np.where(m[...,None],pal(v&7,v>>6&1),pal(v>>3&7,v>>6&1))
Image.fromarray((o*255).astype('uint8')).resize((768,576),0).save('title.png')
