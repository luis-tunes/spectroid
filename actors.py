# The hero is a posed skeleton, drawn large and reduced to 1 bit.
import numpy as np
from PIL import Image
K=8; W,H=24,28
yy,xx=np.mgrid[0:H*K,0:W*K]; X=(xx+.5)/K; Y=(yy+.5)/K
class Fig:
    def __init__(s): s.v=np.zeros(X.shape); s.m=np.zeros(X.shape,bool)
    def put(s,d,val=1,line=.95):
        o=d<line; s.v[o]=0; s.m|=o; s.v[d<0]=val
    def limb(s,pts,ra,rb,val=1,line=.95):
        n=len(pts)-1
        d=np.full(X.shape,99.)
        for i in range(n):
            (ax,ay),(bx,by)=pts[i],pts[i+1]; dx,dy=bx-ax,by-ay
            t=np.clip(((X-ax)*dx+(Y-ay)*dy)/(dx*dx+dy*dy+1e-6),0,1); f=(i+t)/n
            d=np.minimum(d,np.hypot(X-ax-t*dx,Y-ay-t*dy)-(ra+(rb-ra)*f))
        s.put(d,val,line)
    def ell(s,c,r,val=1,line=.95,rot=0):
        a,b=X-c[0],Y-c[1]; ca,sa=np.cos(rot),np.sin(rot); a,b=a*ca+b*sa,-a*sa+b*ca
        s.put((np.hypot(a/r[0],b/r[1])-1)*min(r),val,line)
    def out(s):
        f=lambda q:q.reshape(H,K,W,K).mean((1,3))
        return f(s.v)>.5, f(s.m*1.)>.45
def P(o,a,l): return (o[0]+np.sin(np.radians(a))*l,o[1]+np.cos(np.radians(a))*l)
def hero(hip,lean,legs,arm,arm2,cape,ears=(150,-150),blink=0):
    """Alva, a moth: big hood, two feelers, two eyes in the dark, a short cape and a hand lamp.
    legs: (thigh,shin) near, far; angles from straight down, forward positive"""
    f=Fig(); hx,hy=hip; at=lambda l:P((hx,hy),180-lean,l); sh=at(6.6)
    q=[at(7.4)]; w=P(q[0],-cape[0],4.2); q+=[w,P(w,-cape[1],4.6)]                     # cape, wide at the hem
    f.limb(q,.9,2.1); f.limb([(q[1][0],q[1][1]),(q[2][0]-.4,q[2][1]+1.6)],.3,.3,0,0)
    t,sn=legs[1]; k=P((hx-.7,hy),t,4.8); an=P(k,sn,4.6); f.limb([(hx-.7,hy),k,an],1.2,.9); f.limb([an,(an[0]+1.8,an[1]+.3)],1.0,.8)
    e=P(sh,arm2[0],3.4); f.limb([sh,e,P(e,arm2[1],3.0)],.9,.8)
    t,sn=legs[0]; k=P((hx+.6,hy),t,4.9); an=P(k,sn,4.7); f.limb([(hx+.6,hy),k],1.4,1.1); f.limb([k,an],1.1,1.2); f.limb([an,(an[0]+2.2,an[1]+.3)],1.15,.9)
    f.limb([(hx,hy-.4),at(5.8)],2.0,1.7); f.limb([(hx-1.7,hy-1.4),(hx+2,hy-1.4)],.3,.3,0,0)   # tunic, belt
    h=at(10.6); h=(h[0]+.5,h[1])
    for a_ in ears: m=P((h[0]-.4,h[1]-2.4),a_,3.2); f.limb([(h[0]-.4,h[1]-2.2),m,P(m,a_*.72,2.6)],.55,.75,1,.5)
    f.ell(h,(3.7,3.5)); f.ell((h[0]+1.3,h[1]+.5),(2.4,1.9),0,0)
    for x in(.5,2.5): f.ell((h[0]+x,h[1]+.5),(.62,.3 if blink else 1.0),1,0)
    e=P(sh,arm[0],3.0); w=P(e,arm[1],3.2); f.limb([sh,e,w],1.0,1.0); f.ell(P(e,arm[1],4.4),(1.9,1.9),1,.8); f.ell(P(e,arm[1],4.6),(.6,.6),0,0)
    return f.out()
UP=(152,-152); BK=(-118,-138); LO=(-150,-172)
STAND=((14,-4),(-14,-10))
A={
 'idle': hero((11,18.6),3,STAND,(30,62),(-10,30),(28,10),UP),
 'idle2':hero((11,19.0),4,((16,-8),(-16,-12)),(28,58),(-12,30),(34,14),(146,-160),1),
 'run0': hero((11,18.0),14,((50,8),(-30,-74)),(-30,40),(50,95),(70,58),BK),
 'run1': hero((11,18.8),14,((26,-2),(-8,-88)),(-12,55),(28,80),(60,70),(-110,-130)),
 'run2': hero((11,17.8),14,((-6,-22),(30,-50)),(14,75),(-10,55),(72,82),(-104,-126)),
 'run3': hero((11,18.0),14,((-30,-72),(48,8)),(42,95),(-40,30),(66,62),BK),
 'run4': hero((11,18.8),14,((-10,-88),(26,-4)),(24,85),(-22,40),(58,74),(-110,-130)),
 'run5': hero((11,17.8),14,((32,-50),(-8,-24)),(-4,65),(14,70),(74,80),(-104,-126)),
 'jump': hero((11,17.0),8,((64,-18),(-12,-60)),(35,100),(-60,-20),(22,4),LO),
 'fall': hero((11,17.4),2,((38,-10),(-22,-34)),(70,110),(-95,-130),(118,140),(168,-168)),
 'dash': hero((12,19.2),36,((-38,-60),(-62,-78)),(70,88),(-80,-95),(84,90),(-94,-106)),
 'shot': hero((11,18.6),0,((22,0),(-22,-18)),(84,92),(60,85),(48,24),(-130,-150)),
 'aimu': hero((11,18.6),-4,((20,0),(-20,-14)),(140,178),(40,80),(24,8),(-128,-146)),
 'aimx': hero((11,18.6),-2,((22,0),(-22,-16)),(128,136),(50,85),(38,18),(-128,-146)),
 'aimd': hero((11,18.0),8,((40,-20),(-22,-40)),(40,44),(70,60),(60,50),(-126,-146)),
 'hurt': hero((11,18.4),-22,((30,10),(4,-20)),(60,100),(40,90),(10,50),(-100,120)),
}
def eye(o):
    f=Fig(); c=(12,8); f.ell(c,(6.4,6.2)); f.ell(c,(5.2,5.0),0,0); f.ell((c[0]-1.2,c[1]),(3.1,3.1)); f.ell((c[0]-1.6,c[1]),(1.3,1.4),0,0)
    for a in(-1,1): f.limb([(c[0]+3,c[1]+a*5),(c[0]+7+o,c[1]+a*(6.6-o))],1.0,.3)
    f.limb([(c[0]+6,c[1]),(c[0]+10-o,c[1]+o-1)],.9,.3); return tuple(q[:16] for q in f.out())
A['dron0']=eye(0); A['dron1']=eye(1.6)
def ball(r,h=9,ring=False):
    f=Fig(); f.ell((12,4.5),(r,r)); 
    if ring: f.ell((12,4.5),(r-1.3,r-1.3),0,0); f.ell((12,4.5),(1.1,1.1),1,0)
    return tuple(q[:h] for q in f.out())
def star(k,h=9):
    v=np.zeros((28,24),bool); 
    for i in range(-4,5):
        w=max(0,(4-abs(i))//(2 if k else 3)); v[4+i,12-w:13+w]=1; 
        if k: v[4,12+i]=1
    m=v.copy(); m[1:]|=v[:-1]; m[:-1]|=v[1:]; m[:,1:]|=v[:,:-1]; m[:,:-1]|=v[:,1:]; return v[:h],m[:h]
A['shot0']=ball(2.6); A['orb0']=ball(3.4,ring=True)
def crawl(k):
    f=Fig(); q=[(6,9.5),(10,6.4),(14.5,6.4),(18.5,9.5)]
    for i,x in enumerate((6,10,14,18)):
        o=1.6*np.sin(k*np.pi+i*np.pi); f.limb([(x,9.5),(x-2.2+o,11.5),(x-.8+o,15.2)],.75,.5)
    f.ell((12,8.6),(7.4,4.2)); 
    for x in(8,12,16): f.limb([(x-.6,5.6),(x-2.2,1.8-(x==12)*1.0)],.9,.2)
    f.limb([(6,9.4),(17,9.4)],.35,.35,0,0); f.ell((17.6,7.8),(1.2,1.1),0,0); f.limb([(18.5,10.5),(21.5,12)],.7,.3)
    return tuple(q[:16] for q in f.out())
A['craw0']=crawl(0); A['craw1']=crawl(1)
def rocket(a):
    """One for each way it can fly, 0 right, turning left."""
    f=Fig(); t=np.radians(a); c,z=np.cos(t),-np.sin(t); r=lambda x,y:(12+x*c+y*z,4.5+x*z-y*c)
    f.limb([r(-2.4,0),r(2.6,0)],1.2,1.2,1,.6)
    for y in(-1,1): f.limb([r(-2.2,0),r(-3,y*2.5)],.5,.4,1,.4)
    return tuple(q[:9] for q in f.out())
for i in range(8): A[f'rock{i}']=rocket(i*45)
def burst(k):
    f=Fig(); r=np.random.default_rng(3)
    if k==0: f.ell((12,12),(5.5,5.5)); 
    for i in range(9):
        t=i*.7+r.uniform(-.2,.2); d=(3.5,7,10)[k]*r.uniform(.8,1.05); s=(2.8,2.6,1.3)[k]*r.uniform(.8,1.1); c=(12+np.cos(t)*d,12+np.sin(t)*d); f.ell(c,(s,s)); 
        if k==1: f.ell((12+np.cos(t)*(d-1),12+np.sin(t)*(d-1)),(s*.6,s*.6),0,0)
    return tuple(q[:24] for q in f.out())
for k in range(3): A[f'boom{k}']=burst(k)
def item(kind):
    f=Fig(); c=(12,8); f.ell(c,(7.4,7.4)); f.ell(c,(6.3,6.3),0,0)
    if kind=='wing':
        for s in(-1,1):
            for j in range(3): f.limb([(12+s*.6,10.5),(12+s*(4.6-j*1.1),4.2+j*2.2)],.8,.6,1,.1)
    if kind=='pod': f.limb([(12,11.5),(12,5.2)],1.7,1.3); f.limb([(9.4,12),(14.6,12)],.7,.7)
    if kind=='haste':
        for x in(8.4,12): f.limb([(x,4.6),(x+3.2,8),(x,11.4)],.75,.75)
    if kind=='tank': f.ell((12,8.2),(3.9,3.9)); f.ell((10.7,7),(1,1),0,0)
    return tuple(q[:16] for q in f.out())
for k in('wing','pod','haste','tank'): A[k]=item(k)
if __name__=='__main__':
    n=list(A); im=np.full((5*32,10*28,3),40,'uint8')
    for i,k in enumerate(n):
        v,m=A[k]; y,x=(i//10)*32+2,(i%10)*28+2; h=v.shape[0]; t=im[y:y+h,x:x+24]; t[:]=(0,0,90); t[m]=0; t[v]=255
    Image.fromarray(im).resize((10*28*6,5*32*6),0).save('actors.png')
