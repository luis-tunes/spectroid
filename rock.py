# Six kinds of stone. Each is one 128x64 picture that joins itself at the sides;
# the Spectrum lays it over the solid cells of a room. lay() here is what it does.
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
W,H=128,64
yy,xx=np.mgrid[0:H,0:W]
B=np.tile(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32,(H//4,W//4))
def noise(s,seed):
    n=gaussian_filter(np.random.default_rng(seed).standard_normal((H,W)),s,mode='wrap'); return n/n.std()
def grad(h): return (np.roll(h,-1,0)-np.roll(h,1,0))/2,(np.roll(h,-1,1)-np.roll(h,1,1))/2
def light(h,rough=.8):
    gy,gx=grad(h); return np.clip((.55*gx+.75*gy+.62)/np.sqrt(gx**2+gy**2+rough),0,1.3)
def cells(p,w=(1,1)):
    """Nearest stone and how far its edge is, on a torus."""
    q=np.concatenate([p+(a*H,b*W) for a in(-1,0,1) for b in(-1,0,1)]); w=np.array(w,float)
    d,i=cKDTree(q*w).query(np.stack([yy.ravel(),xx.ravel()],1)*w,k=2)
    return (d[:,1]-d[:,0]).reshape(H,W),(i[:,0]%len(p)).reshape(H,W),d[:,0].reshape(H,W)
def blocks(rows,widths,seed,slip=0):
    """Laid courses: distance to the joint, and whose block it is."""
    r=np.random.default_rng(seed); e=np.zeros((H,W)); own=np.zeros((H,W),int); y=0; k=0
    for h in rows:
        x=int(r.integers(0,W)); left=W
        while left>0:
            w=int(r.choice(widths)); w=left if left-w<min(widths) else w
            for i in range(w):
                c=(x+i)%W
                for j in range(h): e[(y+j)%H,c]=min(i+.5,w-i-.5,j+.5,h-j-.5); own[(y+j)%H,c]=k
            x+=w; left-=w; k+=1
        y+=h
    return e,own
def yv(o):
    """How far down its own stone a point is."""
    d=np.zeros((H,W)); run=np.zeros(W)
    for y in range(2*H): run=np.where(o[y%H]==o[(y-1)%H],run+1,0); d[y%H]=run
    return d
def vigia():                                    # worn stones, laid in courses
    r=np.random.default_rng(6); p=np.array([(j*10.67+5,i*18.29+(j%2)*9.1) for j in range(6) for i in range(7)])+r.uniform(-1.7,1.7,(42,2)); e,o,d=cells(p,(1.55,1))
    l=light(np.minimum(e,3.6)*.9+.2*noise(1.6,2))*(.95+.5*r.random(42)[o])-.018*yv(o)+.08; l[e<1.1]=0; return np.clip(l,0,1.3)
def pendulo():                                  # bronze plates, riveted, streaked with green
    e,o=blocks((16,24,24),(24,32,40),4); r=np.random.default_rng(3); l=light(np.minimum(e,3)*.9)*(.85+.55*r.random(o.max()+1)[o])
    run=gaussian_filter((np.random.default_rng(8).random((H,W))>.985)*1.,(6,.8),mode='wrap')*8; l=l-.55*np.clip(run,0,1)-.012*yv(o)
    for k in range(o.max()+1):
        ys,xs=np.where((o==k)&(e>4)&(e<5))      # a rivet in each corner
        if not len(ys): continue
        X=np.unique(xs); X=X if X[-1]-X[0]<60 else np.sort((X+W//2)%W)-W//2
        for cy in(ys.min(),ys.max()):
            for cx in(X[0],X[-1]):
                dy,dx=yy-cy,(xx-cx+W//2)%W-W//2; q=np.hypot(dy,dx); l=np.where(q<3.2,0,l); l=np.where(q<2,1.1-.5*(dy+dx>1),l)
        if k%2:
            cy,cx=(ys.min()+ys.max())/2,(X[0]+X[-1])/2; R=(ys.max()-ys.min())/2-1; q=np.hypot(yy-cy,(xx-cx+W/2)%W-W/2)
            if R>4: l=np.where(q<R,.25+.9*(np.abs(q-R+1)<1)+.9*(q<R*.4),l); l=np.where(np.abs(q-R*.4-1)<.9,0,l)
    l[e<1]=0; return np.clip(l,0,1.2)
def sal():                                      # facets
    r=np.random.default_rng(12); p=np.stack([r.uniform(0,H,58),r.uniform(0,W,58)],1); e,o,d=cells(p,(1,1.25))
    a=r.uniform(0,2*np.pi,58)[o]; cy,cx=p[o][...,0],p[o][...,1]; Y=(yy-cy+H/2)%H-H/2; X=(xx-cx+W/2)%W-W/2
    s=np.sign(np.cos(a)*X+np.sin(a)*Y); l=.62+.30*r.uniform(-1,1,58)[o]+s*.30-.03*Y; l[np.abs(np.cos(a)*X+np.sin(a)*Y)<.6]=1.1; l[e<.9]=0; return np.clip(l,0,1.2)
def lagar():                                    # herringbone brick, burnt
    u,v=xx//8,yy//8; k=(u-v)%4; hor=k<2
    fx=np.where(hor,(xx-yy//8*8)%32,xx%8); w=np.where(hor,16,8); fy=np.where(hor,yy%8,(yy-(xx//8*8)+16+8)%32); h=np.where(hor,8,16)
    fy=np.where(hor,fy,np.where(k==2,yy%8,yy%8+8)); fy=np.where(hor,fy,np.where(k==3,yy%8,yy%8+8)); e=np.minimum(np.minimum(fx+.5,w-fx-.5),np.minimum(fy+.5,h-fy-.5))
    o=np.where(hor,((yy//8)*131+((xx-yy//8*8)%128)//32*17),((xx//8)*57+((yy-(xx//8*8)+8)%64)//32*29+500))%997
    r=np.random.default_rng(4); l=light(np.minimum(e+.3*noise(1.3,5),2.5)*.8+.12*noise(1,7)); l*=.85+.75*r.random(1000)[o]; l[e<1]=0; return l
def breu():                                     # nothing but rims
    r=np.random.default_rng(7); p=np.stack([r.uniform(0,H,26),r.uniform(0,W,26)],1); e,o,d=cells(p); g=light(np.minimum(e,4)*1.2,.5)
    l=np.where((e>1)&(e<3.2),np.clip(g-.62,0,1)*2.4,0); return l
def nadir():                                    # stone that has run like water, ring inside ring
    d=np.full((H,W),1e9)
    for cy,cx in((20,30),(46,92),(2,78),(52,8)):
        Y=(yy-cy+H/2)%H-H/2; X=(xx-cx+W/2)%W-W/2; d=np.minimum(d,np.hypot(Y*1.15,X))
    d=d+1.3*noise(5,9); s=np.sin(d*2*np.pi/6.5); return np.clip(.45+.75*s,0,1.1)*np.clip(1.15-.012*d,.4,1)
KINDS=dict(vigia=vigia,pendulo=pendulo,sal=sal,lagar=lagar,breu=breu,nadir=nadir)
def cap(k):
    """What lies on top of the stone, where you walk: 16 cells of 8 lines."""
    x,y=np.mgrid[0:8,0:W][::-1]; r=np.random.default_rng(21); n=gaussian_filter(r.standard_normal(W),2,mode='wrap'); n/=n.std(); bb=B[:8]
    if k=='vigia': e=np.minimum(x%32,(x+11)%32); l=np.where(y==0,1,np.where(y==1,.0,.85-.09*y))*(e>0); l[7]=0
    if k=='pendulo': l=np.where(y<2,1,0)+(y>=3)*(y<6)*((x%8)<5)*.9                       # a rack of teeth
    if k=='sal': h=3.6+1.7*n; l=np.where(y<h,1.1,0)    # crust
    if k=='lagar': e=x%16; l=np.where(y==0,1,np.where(y<6,.95-.12*y,0))*(e>0)*(1-.25*((x//16)%3==1))
    if k=='breu': l=np.where(y==0,1,np.where((y==2)&(np.sin(x*.4+n)>.2),1,0))
    if k=='nadir': l=np.where(y==0,1,.5+.75*np.sin(y*2*np.pi/3.4+.5*n))
    return l>bb
#          stone, top. Not used before the rooms of the zone are there
INKS=dict(vigia=(1,5),pendulo=(4,5),sal=(5,5),lagar=(2,3),breu=(1,1),nadir=(3,5))
ZONE=('vigia','sal','lagar','vigia')            # the stone of each theme in world.py
ROCK='#L'                                       # cells that look like rock
def pack(k):
    """What the Spectrum keeps of a stone, a cell at a time: 16 by 8, then 16 tops."""
    return b''.join(np.packbits(t[y:y+8,x:x+8],axis=1).tobytes() for t in(KINDS[k]()>B,cap(k)) for y in range(0,len(t),8) for x in range(0,W,8))
def start(n): return n*5&15,n*3&7                                       # where room n begins in the torus
def lay(n,k,art,ink):
    """Pixels and colours of the rock of room n, as the game lays it. ink: body, tops."""
    s=np.array([[c in ROCK for c in r] for r in art]); p=np.pad(s,1,mode='edge'); ox,oy=start(n); T,top=KINDS[k]()>B,cap(k)
    up,dn,lf,rt=(~p[:-2,1:-1],~p[2:,1:-1],~p[1:-1,:-2],~p[1:-1,2:])
    deep=s.copy()
    for _ in range(2): e=np.pad(deep,1,mode='edge'); deep=deep&e[:-2,1:-1]&e[2:,1:-1]&e[1:-1,:-2]&e[1:-1,2:]
    bits=np.zeros((176,256),bool); at=np.zeros((22,32),int)
    for y,x in np.argwhere(s):
        X=(x+ox)%16*8; Y=(y+oy)%8*8; t=(top[:,X:X+8] if up[y,x] else T[Y:Y+8,X:X+8]).copy()
        if deep[y,x]: t&=np.indices((8,8)).sum(0)%2==0
        if dn[y,x]: t[7]=0
        if lf[y,x]: t[:,0]=0
        if rt[y,x]: t[:,7]=0
        bits[y*8:y*8+8,x*8:x*8+8]=t; at[y,x]=ink[int(up[y,x])]|(0 if deep[y,x] else 0x40)
    return s,bits,at
