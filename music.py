# Every tune and effect, as AY register frames, packed by quarter bars and channels.
import numpy as np
CLK=1773400; T=6; BAR=16*T
N={n:i for i,n in enumerate(['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'])}; N.update(Eb=3,Bb=10,Db=1,Ab=8)
def nt(s): return 12*(int(s[-1])+1)+N[s[:-1]]
def hz(m): return 440*2**((m-69)/12)
def tp(m): return int(np.clip(round(CLK/16/hz(m)),1,4095))
class Bar:
    def __init__(s):
        s.per=np.ones((BAR,3),int)*200; s.vol=np.zeros((BAR,3),int); s.noi=np.zeros((BAR,3),bool); s.ton=np.ones((BAR,3),bool)
        s.np=np.zeros(BAR,int)+8; s.ep=np.zeros(BAR,int)+94; s.sh=np.zeros(BAR,int)-1
def bass(b,root,pat,buzz=False,oct2=True):
    for i,c in enumerate(pat):
        if c=='.': continue
        m=root+(12 if c=='o' else 7 if c=='5' else 0); j=i+1
        while j<16 and pat[j]=='.': j+=1
        for f in range(i*T,min(j*T,BAR)):
            k=f-i*T; v=[14,13,12,12,11,11,10,10,9,9,8,8][min(k,11)]
            b.per[f,0]=tp(m); b.vol[f,0]=v
            if buzz and k<(j-i)*T-1:
                b.vol[f,0]=16; b.ep[f]=max(1,round(CLK/256/hz(m))); b.per[f,0]=b.ep[f]*8
                if k==0: b.sh[f]=8
def kick(b,steps):
    for s in steps:
        for k,p in enumerate((230,420,760,1300)): b.per[s*T+k,0]=p; b.vol[s*T+k,0]=15-k//2
        if b.sh[s*T]>=0: b.sh[s*T]=-1; b.sh[s*T+4]=8
def snare(b,steps,ch=1,v=13):
    for s in steps:
        for k in range(6): 
            f=s*T+k; b.noi[f,ch]=1; b.ton[f,ch]=k<2; b.per[f,ch]=420+k*160; b.vol[f,ch]=max(v-k*2,0); b.np[f]=6+k
def hat(b,steps,v=8):
    for s in steps:
        for k in range(2): b.noi[s*T+k,1]=1; b.ton[s*T+k,1]=0; b.vol[s*T+k,1]=v-k*4; b.np[s*T+k]=1
def arp(b,ch,pat,peak=10,dec=1,octs=0):
    prev=None
    for i in range(16):
        c=pat[i%len(pat)]
        if c is None: continue
        m=ch[c%3]+12*(c//3)+12*octs
        for k in range(T): b.per[i*T+k,1]=tp(m); b.vol[i*T+k,1]=max(peak-k*dec-(2 if i%4 else 0),0)
def pad(b,ch,v0,v1,octs=0):
    for f in range(BAR): b.per[f,1]=tp(ch[(f//2)%3]+12*octs); b.vol[f,1]=round(v0+(v1-v0)*f/BAR)
def lead(b,line,v=13,det=0):
    s=0
    for tok in line.split():
        n,l=tok.split(':'); l=int(l)
        if n!='-':
            m=nt(n)
            for k in range(l*T):
                f=s*T+k
                if f>=BAR: break
                vib=0 if k<12 else np.sin((k-12)*.75)*min((k-12)/14,1)*.28
                sl=-1.0*(1-k/2) if k<2 else 0
                b.per[f,2]=tp(m+vib+sl); env=v-(0 if k<3 else 1 if k<10 else 2)
                if k>l*T-4: env-=4
                b.vol[f,2]=max(env,0)
        s+=l
def ping(b,notes):
    for s,n in notes:
        for e,(d,v) in enumerate(((0,12),(3,8),(6,5),(9,3))):
            for k in range(18):
                f=(s+d)*T+k
                if f<BAR and v-k//3>b.vol[f,2]: b.per[f,2]=tp(nt(n)); b.vol[f,2]=v-k//3
CH={'Dm':(50,53,57),'Bb':(46,50,53),'C':(48,52,55),'Gm':(43,46,50),'Eb':(51,55,58),'A':(45,49,52),'F':(41,45,48),'F6':(41,45,50)}
RT={'Dm':38,'Bb':34,'C':36,'Gm':31,'Eb':39,'A':33,'F':29,'F6':29}
up=lambda c:tuple(sorted(x+12 for x in CH[c]))
UPDN=[0,2,3,4,5,4,3,2]; ROLL=[0,3,2,4,3,5,4,2]
song=[]
def bar(): b=Bar(); song.append(b); return b
for i in range(4):                                                  # ambience
    b=bar(); bass(b,26 if i<3 else 27,'x...............') 
    for f in range(BAR): b.vol[f,0]=int(8+2*np.sin(f/BAR*np.pi*2)); b.per[f,0]=tp(38 if i<3 else 39)+(f//3)%2
    ping(b,[[(0,'A5')],[(2,'D5'),(8,'E5')],[(0,'F5')],[(2,'Eb5'),(8,'Bb5')]][i])
    if i: pad(b,(62,65,69) if i<3 else (63,67,70),i,i+2)
for i in range(4):                                                  # pulse
    b=bar(); c=['Dm','Dm','Eb','Dm'][i]; bass(b,RT[c],'x..x..x.x..x..o.'); arp(b,up(c),UPDN,5+i,1); kick(b,[0,8] if i<3 else [0,4,8,12,14])
    ping(b,[(0,['A5','F5','G5','D5'][i])]); hat(b,[2,6,10,14],5+i)
A=[('Dm','A4:6 D5:6 E5:4'),('Dm','F5:10 E5:2 D5:2 C5:2'),('Bb','D5:6 Bb4:6 D5:4'),('C','E5:8 G5:4 E5:4'),
   ('Gm','Bb5:6 A5:6 G5:4'),('Dm','F5:6 E5:6 D5:4'),('Eb','Eb5:6 G5:6 Bb5:4'),('A','A5:12 C#5:4')]
for i,(c,l) in enumerate(A):
    b=bar(); bass(b,RT[c],'x..x..x.x..x..o.'); arp(b,up(c),UPDN,9); kick(b,[0,6,8]); snare(b,[4,12]); hat(b,[2,10,14]); lead(b,l)
    if i==7: snare(b,[12,13,14,15])
B=[('Dm','D6:6 A5:2 D6:4 E6:4'),('Bb','F6:6 E6:2 D6:8'),('F','C6:6 A5:2 F5:4 A5:4'),('C','G5:6 C6:2 E6:8'),
   ('Gm','D6:6 C6:2 Bb5:4 G5:4'),('F6','A5:6 F5:2 A5:4 D6:4'),('A','C#6:8 E6:4 A6:4'),('A','A6:12 -:4')]
def full(c,l,fill=0):
    b=bar(); bass(b,RT[c],'x.xox.xox.xox.xo',True); arp(b,up(c),ROLL,11); kick(b,[0,3,8,11]); snare(b,[4,12],v=15); hat(b,[2,6,10,14],10); lead(b,l,15)
    if fill: snare(b,[8,10,12,13,14,15],v=15)
for i,(c,l) in enumerate(B): full(c,l,i==7)
for i in range(4):                                                  # descent
    b=bar(); r=[38,37,36,33][i]; bass(b,r,'x.......x.....5.',True); pad(b,[(62,65,69),(61,65,68),(60,63,67),(61,64,67)][i],9,5)
    ping(b,[(0,['A5','Ab5','G5','E5'][i]),(8,['F5','F5','Eb5','C#5'][i])]); kick(b,[0,8]); 
    if i==3: snare(b,[4,6,8,10,11,12,13,14,15],v=14)
for i,(c,l) in enumerate(B[:4]+[('Bb','D6:4 F6:4 Bb6:8'),('C','G6:4 E6:4 C6:8'),('A','C#6:4 E6:4 G6:4 A6:4'),('Dm','D6:14 -:2')]): full(c,l,i==7)
idol,song=song,[]

# ---- slow things: drones, bells, flutes
def drone(b,root,fifth=True,v=8):
    for f in range(BAR):
        k=f%48; b.vol[f,0]=v if k<24 else v-1; b.per[f,0]=tp(root)+(f//6)%2
def heart(b,root):
    for s in(0,2):
        for k in range(8): b.per[s*T+k,0]=tp(root-0)+k*40 if k<4 else tp(root); b.vol[s*T+k,0]=13-k//2
def swell(b,ch,a,z):
    for f in range(BAR): b.per[f,1]=tp(ch[(f//4)%len(ch)]); b.vol[f,1]=round(a+(z-a)*(f//12)/8)
def bell(b,notes,v=12):
    for s,n in notes:
        for d,w in((0,0),(3,4),(6,7)):
            for k in range(0,24):
                f=(s+d)*T+k; q=v-w-k//4
                if f<BAR and q>b.vol[f,2]: b.per[f,2]=tp(nt(n)); b.vol[f,2]=q
def flute(b,line,v=11):
    s=0
    for tok in line.split():
        n,l=tok.split(':'); l=int(l)
        if n!='-':
            for k in range(l*T):
                f=s*T+k
                if f<BAR: b.per[f,2]=tp(nt(n)+(np.sin((k//2)*.9)*.18 if k>18 else 0)); b.vol[f,2]=max(min(v,6+k)-(3 if k>l*T-8 else 0),0)
        s+=l
def drop(b,s):
    for k in range(5): b.noi[s*T+k,1]=1; b.ton[s*T+k,1]=0; b.vol[s*T+k,1]=6-k; b.np[s*T+k]=3+k*2
# Every zone opens with the same question, in the rhythm of the light: fifth, ninth, tenth.
# It is only answered when something is found, and at the end.
def ask(b,notes,v=12): bell(b,zip((0,3,6),notes),v)
# the surface: slow, low, mostly silence, in A minor
prog=[(33,(57,64),None,None),(33,(57,64),[(4,'F6')],None),(32,(56,63),[(0,'Eb6')],None),(33,(57,60),[(6,'C6')],None),
 (33,(57,64),None,'A4:8 C5:4 E5:4'),(29,(57,65),None,'F5:12 E5:4'),(32,(56,63),None,'Eb5:8 B4:8'),(33,(57,64),None,'C5:14 -:2'),
 (38,(62,69),None,'D5:8 F5:4 A5:4'),(33,(57,64),None,'E5:12 C5:4'),(34,(58,65),None,'D5:6 Bb4:10'),(28,(56,64),None,'B4:8 G#4:8')]
for i,(r,c,be,fl) in enumerate(prog):
    b=bar(); drone(b,r); heart(b,r) if i>3 else None; swell(b,c,(2,5,3,6)[i%4],(5,3,6,2)[i%4])
    if be: bell(b,be)
    if fl: flute(b,fl)
    if i==0: ask(b,('E5','B5','C6'))
    if i%2==0: drop(b,10)
surface,song=song,[]

# the overgrowth: a figure of five notes against a bar of sixteen, so it never sits still. B minor
def pluck(b,ch,i,v=11):
    n=(ch[0],ch[2],ch[1]+12,ch[2]-12,ch[0]+12)
    for s in range(0,16,2):
        m=n[(i*8+s//2)%5]
        for k in range(12): b.per[s*T+k,1]=tp(m); b.vol[s*T+k,1]=max((v if s%4==0 else v-3)-k,0)
grow=[(35,(59,62,66),None),(35,(59,62,66),None),(31,(59,62,67),None),(28,(59,64,67),None),
 (35,(59,62,66),'F#5:6 E5:2 D5:8'),(31,(59,62,67),'B4:10 C#5:6'),(31,(59,62,67),'D5:6 B4:4 G4:6'),(28,(59,64,67),'E5:12 -:4'),
 (38,(57,62,66),'F#5:4 A5:4 F#5:8'),(33,(57,61,64),'A5:6 F#5:2 E5:8'),(28,(59,64,67),'G5:6 E5:4 C#5:6'),(30,(58,61,66),'C#5:12 -:4')]
for i,(r,c,l) in enumerate(grow):
    b=bar(); drone(b,r,v=9); pluck(b,c,i%5,9 if l else 11)
    if l: flute(b,l,12)
    elif i: bell(b,[(8,('F#5','D6','B5','G5')[i])],11)
    else: ask(b,('F#5','C#6','D6'),11)
overgrowth,song=song,[]

# the foundry: threes against fours, iron on iron. E, with a flat second
def clank(b,steps,v=12):
    for s in steps:
        for k in range(10): f=s*T+k; b.noi[f,1]=k<5; b.ton[f,1]=1; b.per[f,1]=(89,133,61)[k%3]; b.vol[f,1]=max(v-k-(k>4),0); b.np[f]=2+k
iron=[(28,None),(28,None),(29,None),(28,None),(28,'E4:8 G4:4 F4:4'),(28,'E4:12 B3:4'),(33,'A4:6 C5:6 B4:4'),(31,'G4:10 F4:6'),
 (29,'A4:4 C5:4 F5:8'),(33,'E5:6 D5:4 B4:6'),(29,'C5:8 A4:4 F4:4'),(35,'F#4:14 -:2')]
for i,(r,l) in enumerate(iron):
    b=bar(); bass(b,r,'x..x..x.x..x..x.',True); clank(b,(4,12) if i%2==0 else (4,10,12)); hat(b,(2,6,8,14),6)
    if i>3: kick(b,(0,8))
    if l: lead(b,l,13)
    elif i: bell(b,[((6,2,10,0)[i],('B5','E5','C6','G5')[i])],10)
    else: ask(b,('B4','F#5','G5'),11)
foundry,song=song,[]

# something found: the answer, in two bars, then the zone's music again
for r,c,l in((28,(64,68,71),'E5:3 B5:3 C#6:10'),(33,(61,64,69),'A5:16')):
    b=bar(); drone(b,r,v=11); arp(b,c,[0,1,2,1],9,1); lead(b,l,14)
found,song=song,[]

# ---- Falena, in D minor. Alva's theme backwards, slow: A Bb G A D. It is hers too.
# Three wingbeats on the signal, a hole in the dark, and the blow on step 10. The fight counts
# its bars, so nothing comes in before or after its time: bar 0 the lens, bar 1 she comes, then round.
def thump(b,steps):
    """A kick with a floor under it. The buzz comes back when it is over."""
    for s in steps:
        f=s*T
        for k,p in enumerate((200,420,800,1300,1750,2050)): b.per[f+k,0]=p; b.vol[f+k,0]=15-k//2
        b.sh[f:f+T]=-1
        if s<15 and b.vol[f+T,0]==16: b.sh[f+T]=8
def crack(b,steps,v=15):
    for s in steps:
        for k in range(10):
            f=s*T+k; q=v-k*4//3
            if f<BAR and q>0: b.noi[f,1]=1; b.ton[f,1]=k<3; b.per[f,1]=380+k*220; b.vol[f,1]=q; b.np[f]=5+k
def wings(b,m,v):
    """Two notes a half step apart, beating faster than the eye, brighter to the third beat."""
    for f in range(48): b.per[f,1]=tp(m+(f//3)%2); b.vol[f,1]=v+f//18*2-(f%18)//6
b=bar(); ask(b,('A4','E5','F5'),8)
b=bar(); bass(b,26,'x...............',False); wings(b,62,3); b.vol[48:60,0]=0; crack(b,(10,),9)
for i,(r,m,l) in enumerate(((38,62,'A4:8 -:2 A#4:3 G4:3'),(38,62,'A4:8 -:2 D5:6'),(34,65,'F5:8 -:2 D5:3 A#4:3'),(33,64,'A4:8 -:2 C#5:6'),
 (38,69,'A5:8 -:2 A#5:3 G5:3'),(39,70,'A#5:8 -:2 G5:6'),(31,67,'D6:8 -:2 A#5:3 G5:3'),(33,69,'E6:8 -:2 C#6:3 E6:3'))):
    b=bar(); bass(b,r,'x..x..x...x.xoxx',True); b.vol[48:60,0]=0; wings(b,m,5+i//4*2)
    thump(b,(0,3,6,10,13)); crack(b,(10,14) if i%4<3 else (10,12,13,14,15)); hat(b,(12,),9); lead(b,l,14)
falena,song=song,[]

# ---- packing
# A tune is a list of three pointers a quarter bar, one a channel, ended by 0 and where to go on.
# A block is a run of: registers that change (6 bits), frames to rest after (2 bits), values.
CHAN=((0,1,8,11,12,13),(2,3,9,6,7),(4,5,10)); Q=BAR//4
def regs(b):
    R=np.zeros((BAR,14),int)
    for c in range(3): R[:,c*2]=b.per[:,c]&255; R[:,c*2+1]=b.per[:,c]>>8; R[:,8+c]=b.vol[:,c]
    R[:,6]=b.np; R[:,7]=sum((~b.ton[:,c]).astype(int)<<c|(~b.noi[:,c]).astype(int)<<(3+c) for c in range(3))
    R[:,11]=b.ep&255; R[:,12]=b.ep>>8; R[:,13]=b.sh; return R
def pack(R,ch):
    ops=[]; last=None
    for f in R:
        m=0; d=[]
        for i,r in enumerate(ch):
            if f[13]>=0 if r==13 else last is None or f[r]!=last[r]: m|=1<<i; d.append(int(f[r]))
        last=f
        if not m and ops and ops[-1][2]<3: ops[-1][2]+=1
        else: ops.append([m,d,0])
    return b''.join(bytes([m|n<<6]+d) for m,d,n in ops)
TUNES=dict(idol=(idol,4),surface=(surface,0),overgrowth=(overgrowth,0),foundry=(foundry,0),found=(found,1),falena=(falena,2))
def build(names,org):
    """The named tunes from address org on: bytes, and where each one starts."""
    blocks={}; lists=[]; at={}; a=org
    for n in names:
        bars,loop=TUNES[n]; at[n]=a; o=[]
        for b in bars:
            R=regs(b)
            for q in range(0,BAR,Q): o+=[blocks.setdefault(pack(R[q:q+Q],c),len(blocks)) for c in CHAN]
        lists.append((o,a+loop*24)); a+=2*len(o)+4
    ad=[]
    for p in blocks: ad.append(a); a+=len(p)
    w=lambda x:bytes((x&255,x>>8))
    return b''.join(b''.join(w(ad[i]) for i in o)+w(0)+w(l) for o,l in lists)+b''.join(blocks),at

# ---- effects: per frame period, volume, noise; from light to heavy, a light one never cuts a heavy one
FX={}; fxs=bytearray()                          # where each begins, and all of them
def fx(n,fr):
    FX[n]=len(fxs); fr=[(int(p),int(v),int(z)) for p,v,z in fr]; assert all(0<=p<4096 and 0<=v<16 for p,v,z in fr),n
    for p,v,z in fr: fxs.extend((p&255,v<<4|p>>8,z))
    fxs.extend(bytes(2))
fx('land',[(2600+i*495,11-i*3,30) for i in range(4)])
fx('jump',[(520-i*34,10-i*.8,255) for i in range(10)])
fx('fire',[(90+i*i*5,15-i*.8,255 if i%2 else 2) for i in range(16)])
fx('spit',[(400+(i%2)*90-i*8,9-i*.6,255) for i in range(12)])
fx('rock',[(900-i*30,15-i*.5,24-i) for i in range(20)])
fx('dash',[(60+i*22,15-i*.9,1+i) for i in range(14)])
fx('hit',[(1500-i*40 if i%2 else 300,15-i*.45,12+i//3) for i in range(30)])
fx('break',[(200+i*90,15-i*.7,3+i) for i in range(20)])
fx('item',[(int(1773400/16/f),14-(i%8)*.8,255) for i,f in enumerate(q for n in(440,554,659,880,1109) for q in [n]*8)])
fx('door',[(1200+i*50,15-i*.4,28-i//2) for i in range(34)])
fx('hurt',[(700+(i%3)*300+i*20,15-i*.6,20 if i<4 else 255) for i in range(22)])
fx('wake',[(3000-i*45+(i%4)*60,min(6+i*.3,15) if i<40 else max(1,15-(i-40)*.7),31-i//3 if i<60 else 255) for i in range(58)])
if __name__=='__main__':
    import sys
    if 'wav' in sys.argv:
        from ay import render,save
        for n,(bars,_) in TUNES.items(): save(n+'.wav',render(np.concatenate([regs(b) for b in bars])))
