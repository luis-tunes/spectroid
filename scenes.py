# Sculptures behind the rooms, as distance fields.
import numpy as np
N=np.newaxis
def sm(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -sm(-a,-b,k)
def ell(p,c,r): return (np.linalg.norm((p-np.array(c))/np.array(r),axis=-1)-1)*min(r)
def cap(p,a,b,ra,rb):
    a,b=np.array(a,float),np.array(b,float); ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1)
    return np.linalg.norm(p-a-t[...,N]*ab,axis=-1)-(ra+(rb-ra)*t)
def box(p,c,r,e=.03):
    q=np.abs(p-np.array(c))-np.array(r); return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-e
def tor(p,c,R,r):
    q=p-np.array(c); return np.hypot(np.hypot(q[...,0],q[...,1])-R,q[...,2])-r
def mir(p): p=p.copy(); p[...,0]=np.abs(p[...,0]); return p
def head(p):
    p=mir(p); d=ell(p,(0,.55,0),(.98,1.0,.85)); d=sm(d,ell(p,(0,-.35,.12),(.62,.85,.6)),.25)
    d=sm(d,cap(p,(.10,.30,.95),(.95,.86,.40),.15,.12),.08); d=sm(d,cap(p,(0,.55,.86),(0,.0,1.02),.06,.10),.10)
    d=sm(d,cap(p,(.30,-.02,.78),(.80,.22,.42),.13,.12),.14); d=smax(d,-ell(p,(.42,.20,.86),(.31,.19,.42)),.05)
    d=smax(d,-cap(p,(.55,-.25,.75),(.50,-.75,.55),.10,.12),.14); d=smax(d,-box(p,(0,-.52,.8),(.36,.13,.4)),.05)
    for i in range(4): d=np.minimum(d,cap(p,(.05+.1*i,-.38,.66-.05*i),(.05+.1*i,-.68,.62-.05*i),.045,.03))
    for i in range(5):
        a=.27*i; x,y=np.sin(a)*.92,.62+np.cos(a)*.86; d=sm(d,cap(p,(x*.9,y*.96,.1),(x*1.62,y+.72-.17*i,-.25),.15,.012),.08)
    for i in range(3): d=sm(d,cap(p,(0,.80+.17*i,.86-.1*i),(.55-.08*i,.98+.17*i,.55-.1*i),.035,.02),.05)
    for a,b,r in(((.98,.15,0),(1.75,-1.9,-.3),.13),((.78,-.1,.2),(1.15,-2.2,.1),.08),((.55,-.75,.2),(.62,-2.3,.2),.08),((.18,-1,.3),(.2,-2.3,.3),.06)): d=sm(d,cap(p,a,b,r,r+.03),.1)
    return d
def idol(p): return head((p-np.array([0,.35,0]))/.93)*.93
def skull(p):
    q=p.copy(); c,s=np.cos(.38),np.sin(.38); x,z=p[...,0]+.25,p[...,2]; q[...,0]=x*c-z*s; q[...,2]=x*s+z*c; q[...,1]=p[...,1]-.25; q=mir(q)/1.3
    d=ell(q,(0,.45,-.1),(.95,.95,1.05)); d=sm(d,box(q,(0,-.45,.55),(.38,.3,.3),.1),.3)
    d=smax(d,-ell(q,(.40,.28,.80),(.27,.25,.4)),.06); d=smax(d,-ell(q,(0,-.12,.98),(.11,.17,.3)),.05)
    d=sm(d,cap(q,(.35,-.02,.75),(.85,.1,.1),.1,.08),.1)
    for i in range(4): d=np.minimum(d,cap(q,(.06+.115*i,-.62,.86-.05*i),(.06+.115*i,-1.0,.84-.05*i),.055,.03))
    d=sm(d,cap(q,(.7,1.0,-.1),(1.5,1.9,-.5),.2,.02),.2); return d*1.1
def moon(p):
    d=np.full(p.shape[:-1],9.)
    for x,h,r,z in((-2.6,.7,.35,-.6),(-1.9,-.1,.25,0),(1.7,.3,.3,-.3),(2.5,1.5,.42,-.8),(3.2,.4,.3,0),(.9,-.5,.22,.2)):
        d=np.minimum(d,cap(p,(x,-2.2,z),(x+.25,h,z),r*1.5,.03)*.9)
        d=np.minimum(d,cap(p,(x+.1,-.6+h*.3,z),(x+.7,h*.6+.1,z+.2),r*.4,.02)*.9)
    # wreck
    d=sm(d,cap(p,(-1.7,-1.55,1.0),(-.2,-1.15,1.0),.36,.12),.05); d=np.minimum(d,cap(p,(-1.5,-1.5,.9),(-2.1,-.6,.5),.10,.03)); return d
def gate(p):
    q=mir(p); d=smax(tor(q,(0,-.4,0),1.55,.30),-q[...,1]-2.6,.01)
    a=np.arctan2(q[...,0],q[...,1]+.4); d=d-.05*np.maximum(0,np.cos(a*18))**4
    d=np.minimum(d,box(q,(1.55,-1.5,0),(.32,1.2,.35))); d=sm(d,ell(q,(0,1.45,.3),(.34,.42,.25)),.1); d=smax(d,-ell(q,(.13,1.5,.55),(.08,.06,.1)),.02)
    d=np.minimum(d,cap(q,(1.9,.6,0),(3.4,1.9,-.4),.16,.04)); return d*.85
def spire(p):
    q=p.copy(); a=q[...,1]*1.1; c,s=np.cos(a),np.sin(a); x,z=p[...,0]-.3,p[...,2]; q[...,0]=x*c-z*s; q[...,2]=x*s+z*c
    d=box(q,(0,0,0),(.42,2.6,.42),.08)*.6
    for y in(-1.2,-.1,1.0): d=np.minimum(d,ell(p,(.3,y,0),(.95,.10,.95)))
    for i,x in enumerate((-2.4,2.6)): d=np.minimum(d,cap(p,(x,-2.2,-.7),(x*.9,1.1-i*.6,-.7),.4,.22))
    return d
def hands(p):
    q=mir(p); d=sm(cap(q,(1.7,-2.0,0),(1.0,-.55,.2),.34,.26),ell(q,(.82,-.25,.25),(.34,.42,.2)),.15)
    for i,(x,y,l) in enumerate(((.42,.15,.62),(.62,.32,.8),(.86,.38,.78),(1.08,.28,.62))):
        k=(x*.86,y+l*.55,.42); d=sm(d,cap(q,(x*.95+.05,y-.25,.25),k,.115,.10),.05); d=sm(d,cap(q,k,(x*.45,y+l*.98,.62),.10,.06),.03)
    d=sm(d,cap(q,(.55,-.35,.35),(.24,.02,.75),.11,.07),.06)
    return np.minimum(d,tor(p,(0,.55,-.5),1.35,.07))
def ribs(p):
    q=mir(p); d=np.hypot(p[...,0]+.12*np.sin(p[...,1]*2),p[...,2]+.8)-.2-.07*np.cos(p[...,1]*9)
    for i in range(6):
        y=1.7-.66*i; r=1.9-.12*abs(i-2); d=np.minimum(d,cap(q,(.1,y,-.8),(r*.75,y+.2,-.5),.13,.12)); d=sm(d,cap(q,(r*.75,y+.2,-.5),(r,y-.45,.35),.12,.09),.08); d=sm(d,cap(q,(r,y-.45,.35),(r*.62,y-.85,.75),.09,.02),.06)
    return d*.85
def garden(p):
    d=np.full(p.shape[:-1],9.)
    for x,h,z,r in((-2.35,.95,-.2,.95),(.15,.15,.5,.70),(2.3,1.25,-.5,1.05),(-1.0,-.75,.9,.40),(1.45,-.55,.9,.45)):
        b=(x+.15,h,z); d=np.minimum(d,cap(p,(x,-2.2,z),b,.26*r,.13*r))
        d=sm(d,smax(ell(p,b,(r,r*.62,r)),-ell(p,(b[0],b[1]-r*.55,b[2]+.1),(r*.88,r*.62,r*.9)),.03),.05)
        for k in range(7): t=k*.9; d=np.minimum(d,cap(p,(b[0]+np.sin(t)*r*.7,b[1]-.05,b[2]+np.cos(t)*r*.7),(b[0]+np.sin(t)*r*.8,b[1]-r*1.2,b[2]+np.cos(t)*r*.7),.04,.015))
    return d*.8
def turbine(p):
    q=p-np.array([0,.1,0]); a=np.arctan2(q[...,1],q[...,0]); r=np.hypot(q[...,0],q[...,1]); d=np.minimum(tor(p,(0,.1,0),1.75,.18),ell(p,(0,.1,.25),(.42,.42,.4)))
    n=10; b=(a+r*.45)%(2*np.pi/n)-np.pi/n; bl=np.maximum(np.maximum(np.abs(b*r)-.17,np.abs(q[...,2]+b*r*.6)-.05),r-1.7); d=np.minimum(d,bl*.7)
    d=np.minimum(d,tor(p,(0,.1,0),2.15,.07)); q=mir(p)
    return np.minimum(d,cap(q,(2.1,.1,0),(4,.1,-.2),.24,.24))
def eye(p):
    d=ell(p,(0,.2,0),(1.25,1.25,1.0)); d=smax(d,-ell(p,(0,.2,1.05),(.55,.55,.35)),.04); d=np.minimum(d,ell(p,(0,.2,.72),(.26,.36,.2)))
    q=mir(p); lid=smax(ell(p,(0,.2,.05),(1.42,1.42,1.12)),-(np.abs(p[...,1]-.2)-.62+.18*p[...,0]**2),.05); lid=smax(lid,-ell(p,(0,.2,0),(1.27,1.27,1.02)),.02); d=np.minimum(d,lid)
    for i in range(7):
        a=-1.2+i*.42; c,s=np.cos(a),np.sin(a); d=sm(d,cap(q,(c*1.1,.2+s*1.1,-.3),(c*2.7,.2+s*2.1-.2,-.5),.15,.04),.12)
    return d
def pipes(p):
    d=np.full(p.shape[:-1],9.)
    for x,z,r in((-2.7,0,.3),(-1.9,-.5,.2),(-.6,-.7,.42),(.5,-.2,.16),(1.5,-.6,.34),(2.5,0,.24)):
        c=np.hypot(p[...,0]-x,p[...,2]-z)-r-.05*np.maximum(0,np.cos(p[...,1]*4+x))**16; d=np.minimum(d,c)
    for y,z,r in((1.1,.2,.17),(-.5,.35,.22)): d=sm(d,np.hypot(p[...,1]-y,p[...,2]-z)-r-.04*np.maximum(0,np.cos(p[...,0]*5))**14,.06)
    d=np.minimum(d,ell(p,(.4,.35,.4),(.5,.5,.3))); return smax(d,-ell(p,(.4,.35,.75),(.33,.33,.2)),.03)*.85
def bell(p):
    """A cracked bell on chains, over the armoury."""
    q=mir(p); y=p[...,1]; r=np.hypot(p[...,0],p[...,2])
    prof=np.interp(y,(-1.05,-.85,-.5,.2,.9,1.25,1.45),(1.42,1.28,1.02,.80,.68,.48,.05))
    d=np.maximum(r-prof,np.maximum(-1.0-y,y-1.45))*.7; d=smax(d,-(np.maximum(r-prof+.14,y-1.0)*.7),.02)
    for h,w in((-.72,1.20),(.05,.86),(.80,.72)): d=np.minimum(d,np.hypot(r-w,y-h)-.055)
    c=np.abs(p[...,0]-.38-.10*np.sin(y*9))-.035*np.clip(1-y,0,2); d=smax(d,-np.maximum(np.maximum(c,y-.55),.1-p[...,2]),.01)
    d=np.minimum(d,cap(p,(0,.6,0),(.12,-1.15,.1),.07,.09)); d=np.minimum(d,ell(p,(.12,-1.28,.1),(.25,.25,.25)))
    for i in range(7): d=np.minimum(d,tor(p,(0,1.5+.24*i,.1),.12,.045) if i%2 else cap(p,(0,1.42+.24*i,.1),(0,1.6+.24*i,.1),.055,.055))
    for i in range(9): t=i/8; d=np.minimum(d,ell(q,(.62+1.9*t,.92+1.0*t*t,0),(.13,.08,.07)))
    return d
def helix(p):
    """Two roots wound round each other, with rungs."""
    y=p[...,1]; d=np.full(y.shape,9.); a=y*1.75
    for k in(0,np.pi):
        x,z=1.15*np.cos(a+k),.75*np.sin(a+k); d=np.minimum(d,(np.hypot(p[...,0]-x,p[...,2]-z)-.23-.05*np.sin(y*13+k))*.45)
    for i in range(-6,7):
        h=i*.38; b=h*1.75; d=np.minimum(d,cap(p,(1.15*np.cos(b),h,.75*np.sin(b)),(-1.15*np.cos(b),h,-.75*np.sin(b)),.055,.055))
        if i%2: d=np.minimum(d,ell(p,(0,h,0),(.17,.17,.17)))
    return d*.9
def tree(p):
    """A dead tree that holds lanterns."""
    d=cap(p,(.2,-2.3,0),(-.1,-.4,.1),.46,.27); d=sm(d,cap(p,(-.1,-.4,.1),(.15,.6,0),.27,.17),.1)
    for x in(-1.1,-.5,.9,1.4): d=sm(d,cap(p,(.15,-1.3,.1),(x,-2.0,.4),.2,.05),.15)
    B=(((-.1,-.3,.1),(-1.2,.5,.2),(-2.3,.75,.1)),((.05,.2,0),(.95,.9,.2),(2.2,1.0,.1)),((.15,.6,0),(-.45,1.3,.1),(-1.3,1.7,0)),((.15,.6,0),(.6,1.4,-.1),(1.3,1.9,0)),((-1.2,.5,.2),(-1.7,1.15,.1),(-2.5,1.5,0)),((.95,.9,.2),(1.5,.45,.4),(2.5,.3,.3)))
    for i,(a,b,c) in enumerate(B): r=.16 if i<4 else .09; d=sm(d,cap(p,a,b,r,r*.65),.08); d=sm(d,cap(p,b,c,r*.65,.025),.04)
    for x,y,l in((-2.0,.7,.6),(-1.2,.5,.95),(1.5,.92,.5),(2.2,.35,.55),(-.9,1.5,.35),(.95,.9,1.1)):
        d=np.minimum(d,cap(p,(x,y,.2),(x,y-l,.2),.018,.018)); d=np.minimum(d,ell(p,(x,y-l-.2,.2),(.17,.24,.17)))
    return d*.9
def glass(p):
    """An hourglass, almost run out."""
    y=p[...,1]-.15; r=np.hypot(p[...,0],p[...,2]); q=mir(p); w=.12+.92*np.sin(np.clip(np.abs(y)/1.45,0,1)*2.0)**1.3
    d=np.abs(np.maximum(r-w,np.abs(y)-1.42)*.55)-.03; d=smax(d,-(np.maximum(np.maximum(np.abs(p[...,0])-w+.16,np.abs(y)-1.3),-p[...,2])),.02)
    d=np.minimum(d,np.maximum(r-w+.10,np.maximum(-1.4-y,y+.62+r*.75))*.5); d=np.minimum(d,cap(p,(0,.1,0),(0,-.9,0),.035,.035))
    for h in(-1.55,1.55): d=np.minimum(d,np.maximum(r-1.32,np.abs(y-h)-.10)); d=np.minimum(d,np.maximum(r-1.05,np.abs(y-h*1.1)-.10))
    for x,z in((1.18,.35),(.75,-.95)):
        d=np.minimum(d,np.maximum(np.hypot(q[...,0]-x,q[...,2]-z)-.09-.05*np.cos(y*7)**2,np.abs(y)-1.5)*.8)
    return d
def heart(p):
    """An iron heart, riveted and piped."""
    q=p-np.array([0,.05,0]); d=ell(q,(-.42,.35,0),(.85,.80,.70)); d=sm(d,ell(q,(.50,.30,0),(.78,.76,.66)),.12); d=sm(d,cap(q,(.05,-.1,0),(.28,-1.25,.1),.82,.16),.3)
    d=smax(d,-(np.abs(q[...,0]+.02-.22*q[...,1])-.03),.05); a=q[...,1]*.8+q[...,0]*.6; d=smax(d,-(np.abs(a-.05)-.025),.04)
    for t in range(9):
        x=-1.1+t*.27; y=(.18-x*.6)/.8; z=np.sqrt(max(.02,.62-.42*x*x)); d=np.minimum(d,ell(q,(x,y,z),(.06,.06,.08)))
    for a_,b_,c_,r in(((-.35,.9,0),(-.5,1.5,0),(-1.6,1.75,-.1),.23),((.3,.9,0),(.35,1.6,0),(.35,2.4,0),.28),((.95,.5,0),(1.6,.75,0),(2.0,2.3,-.1),.17),((-1.1,0,0),(-1.8,-.25,0),(-3.3,-.25,0),.18),((.7,-.55,0),(1.5,-.8,0),(3.3,-.8,0),.15)):
        d=sm(d,cap(q,a_,b_,r,r),.06); d=sm(d,cap(q,b_,c_,r,r),.04); d=np.minimum(d,ell(q,b_,(r*1.35,)*3))
    return d*.9
def chair(p):
    """One empty chair, a round hole in its tall back."""
    p=(p-np.array([-1.5,-.1,0]))/.95; c=np.cos(.95); s=np.sin(.95); p=np.stack([p[...,0]*c+p[...,2]*s,p[...,1],p[...,2]*c-p[...,0]*s],-1)
    d=smax(box(p,(-.5,.6,0),(.07,1.05,.52)),.24-np.hypot(p[...,1]-1.05,p[...,2]),.02); d=np.minimum(d,box(p,(.1,-.5,0),(.62,.08,.52)))
    for x in(-.5,.62):
        for z in(-.44,.44): d=np.minimum(d,cap(p,(x,-.5,z),(x,-2.3,z),.08,.08))
    return d*.7
def lantern(p):
    """The great lamp: one bulb of glass, ring inside ring."""
    p=(p-np.array([-.94,.28,0]))/.86; y=p[...,1]; r=np.hypot(p[...,0],p[...,2]); q=np.hypot(p[...,0],y)
    d=np.linalg.norm(p,axis=-1)-1.12+.07*np.clip(np.cos(q*17),-.3,1); d=np.minimum(d,ell(p,(0,0,1.0),(.24,.24,.2)))
    for h,a,b in((1.12,.50,.13),(-1.12,.55,.13)): d=np.minimum(d,np.maximum(r-a,np.abs(y-h)-b))
    return np.minimum(d,np.maximum(r-.24,np.maximum(y+1.2,-2.8-y)))*.6
def lens(p):
    """Flat, as the choir is: skies.py draws them."""
    return np.full(p.shape[:-1],9.)
choir=face=lens
def chain(p):
    """One great chain; its open links hang between the ledges."""
    d=np.full(p.shape[:-1],9.)
    for i in range(8):
        k=p-np.array([0,1.82-.47*i,.2]); q=np.hypot(k[...,0],np.maximum(np.abs(k[...,1])-.05,0)); e=np.hypot(q-.31,k[...,2])-.115
        d=np.minimum(d,cap(k,(0,-.2,0),(0,.2,0),.12,.12) if i%2<1 else e)
    return d*.85
def landing(p):
    """The great pendulum, stopped at the end of its swing."""
    d=cap(p,(1.02,1.9,0),(1.72,.25,0),.055,.055); q=p-np.array([1.80,.04,0])
    d=np.minimum(d,smax(np.linalg.norm(q/np.array([1,1,.45]),axis=-1)-.68,-(np.abs(np.hypot(q[...,0],q[...,1])-.53)-.035),.02)*.45)
    return d
def cog(p):
    """One great wheel, more than the room can hold."""
    q=p-np.array([-2.45,-.12,0]); r=np.hypot(q[...,0],q[...,1]); a=np.arctan2(q[...,1],q[...,0]); z=np.abs(q[...,2])
    k=np.clip(np.cos(a*18)*2.2,-1,1); d=np.maximum(np.maximum(r-1.72-.13*k,1.18-r),z-.16)
    s=np.abs(np.sin(a*2.5))*r/2.5; d=np.minimum(d,np.maximum(np.maximum(s-.11,z-.09),r-1.3)); return np.minimum(d,np.maximum(r-.45,z-.22))*.55
def wicks(p):
    """One candle, never lit. It stands on the ledge."""
    q=p-np.array([-1.62,0,0]); r=np.hypot(q[...,0],q[...,2]); a=np.arctan2(q[...,2],q[...,0]); y=q[...,1]
    d=smax(r-.38,y-1.02+.08*np.cos(a-.6),.06)
    for t,l in((.5,-.1),(1.25,.45),(1.9,-.4),(2.7,.2)): c,s=.38*np.cos(t),.38*np.sin(t); d=sm(d,cap(q,(c,.96,s),(c,l,s),.06,.10),.05)
    return np.minimum(np.maximum(d,-.70-y),cap(q,(0,1.0,0),(.07,1.40,0),.05,.04))*.7
def counter(p):
    """One weight, hanging still, its point down."""
    q=p-np.array([.45,.1,0]); y=q[...,1]; r=np.hypot(q[...,0],q[...,2])
    w=np.interp(y,(-1.25,-.35,.25,.42,.55),(.02,.70,.70,.55,.2)); d=np.maximum(r-w,np.maximum(-1.27-y,y-.55))*.6
    d=np.maximum(d,.04-np.hypot(r-.72,y+.02)); d=np.minimum(d,tor(q,(0,.72,0),.17,.055)); return np.minimum(d,cap(q,(0,.88,0),(0,2.4,0),.045,.045))*.85
def sand(p):
    """An hourglass on its stone, nearly run out."""
    q=p-np.array([.19,.40,0]); x=np.abs(q[...,0]); y=q[...,1]; r=np.hypot(x,q[...,2]); z=np.abs(q[...,2])
    w=.07+.62*np.sin(np.clip(np.abs(y)/1.0,0,1)*2.25)**.9; d=np.maximum(np.maximum(np.abs(x-w)-.045,z-.05),np.abs(y)-1.0)*.6
    for h in(-1.05,1.05): d=np.minimum(d,np.maximum(r-.78,np.abs(y-h)-.075))
    d=np.minimum(d,np.maximum(r-w+.13,np.maximum(-.96-y,y+.42+r*.6))*.5); return np.minimum(d,np.maximum(r-w+.13,np.maximum(.1-y,y-.30))*.5)
def rope(p):
    """One great rope of three strands, down through the floor."""
    x=p[...,0]+1.31; z=p[...,2]; a=p[...,1]*3.2; d=np.full(x.shape,9.)
    for k in range(3): b=a+k*2*np.pi/3; d=np.minimum(d,np.hypot(x-.21*np.cos(b),z-.21*np.sin(b))-.235)
    return d*.7
def void(p):
    """Nothing: the hot air is enough to look at."""
    return np.full(p.shape[:-1],9.)
def shell(p):
    """One shell, taller than a door."""
    q=(p-np.array([1.41,-1.14,0]))/.64; x=q[...,0]; y=q[...,1]; r=np.hypot(x,y); a=np.arctan2(x,y+1e-6)
    k=np.abs(np.cos(a*6.5)); R=1.98+.10*k-.22*np.abs(a)**2; d=np.maximum(r-R,np.abs(a)*np.minimum(r,1)-1.12*np.minimum(r,1))
    d=np.maximum(d,np.abs(q[...,2]-.30*np.sin(np.clip(r/2,0,1)*2.6)-.12*k*np.clip(r,0,1))-.06); return np.minimum(d,box(q,(0,-.06,.05),(.42,.10,.1),.05))*.29
def coral(p):
    """A tree of salt: a trunk that forks, and forks again."""
    d=np.full(p.shape[:-1],9.)
    def grow(a,g,l,w,n):
        nonlocal d
        b=(a[0]+l*np.sin(g),a[1]+l*np.cos(g),0); d=sm(d,cap(p,(a[0],a[1],0),b,w,w*.74),.03)
        if n:
            for s in(-1,1): grow(b,g+s*(.46+.05*n),l*.74,w*.72,n-1)
    grow((-.48,-1.5),0,1.15,.24,3); return d*.9
def palms(p):
    """Two hands, open, and nothing in them."""
    q=mir(p); d=sm(cap(q,(.68,-1.6,0),(.70,-.60,.1),.19,.23),ell(q,(.68,-.22,.15),(.36,.44,.17)),.15)
    for i,(x,l,t) in enumerate(((.42,.72,-.02),(.62,.88,.06),(.83,.80,.16),(1.02,.60,.28))): d=sm(d,cap(q,(x,.05,.15),(x+t,.05+l,.22),.105,.085),.03)
    return np.maximum(sm(d,cap(q,(.42,-.35,.25),(.13,.12,.35),.11,.09),.05),-1.28-p[...,1])*.9
def prism(p):
    """One crystal of salt, leaning."""
    x=p[...,0]-.25; y=p[...,1]+.1; z=p[...,2]; c,s=np.cos(.30),np.sin(.30); x,y=x*c-y*s,x*s+y*c; d=np.full(x.shape,-9.)
    for i in range(6): a=i*np.pi/3+.35; n=np.cos(a)*x+np.sin(a)*z; d=np.maximum(d,np.maximum(n-.62,(n+(y-1.65)*.62)*.85))
    return np.maximum(d,-1.95-y)*.9
def husk(p):
    """One skull, wide eyed."""
    q=mir(p-np.array([0,.15,0])); d=sm(ell(q,(0,.35,0),(1.12,1.0,.9)),box(q,(0,-.75,.2),(.42,.30,.35),.12),.35)
    d=smax(d,-ell(q,(.46,.12,.85),(.34,.36,.7)),.03); return smax(d,-ell(q,(0,-.40,.8),(.10,.20,.5)),.03)*.8
def elbow(p):
    """One pipe: out of the wall, and down."""
    x=1.95-p[...,0]; y=p[...,1]; z=p[...,2]; q=np.hypot(x+.30,y-.55)-.62; r=np.where((x>-.30)&(y>.55),np.hypot(q,z),9.)
    r=np.minimum(r,np.where(y<=.55,np.hypot(x-.32,z),9.)); r=np.minimum(r,np.where(x<=-.30,np.hypot(y-1.17,z),9.)); d=r-.36
    for h in(-.95,.42): d=np.minimum(d,np.maximum(r-.47,np.abs(y-h)-.08))
    return np.minimum(d,np.maximum(np.maximum(r-.47,np.abs(x+.36)-.08),.6-y))*.7
def screw(p):
    """The screw of the press, and the plate it drives."""
    p=p-np.array([1.66,0,0]); x=p[...,0]; z=p[...,2]; y=p[...,1]; r=np.hypot(x,z); a=np.arctan2(x,z); t=(y*2.6+a/(2*np.pi))%1; d=np.maximum(r-.30-.18*(1-np.abs(t*2-1)),-.45-y)*.55
    d=np.minimum(d,np.maximum(r-.92,np.abs(y+.76)-.17)); return np.minimum(d,np.maximum(r-.48,np.abs(y+.50)-.10))
def fan(p):
    """Five blades that do not turn."""
    q=(p-np.array([-1.62,.62,0]))/.70; r=np.hypot(q[...,0],q[...,1]); a=np.arctan2(q[...,0],q[...,1]); d=ell(q,(0,0,.1),(.30,.30,.25)); w=2*np.pi/5
    b=(a-.45*r+w/2)%w-w/2; s=b*np.clip(r,.2,9); d=np.minimum(d,np.maximum(np.maximum(np.abs(s)-(.10+.36*np.sin(np.clip((r-.2)/1.25,0,1)*2.6)),r-1.45),np.abs(q[...,2]-s*.55)-.06)*.55); return d*.7
def flask(p):
    """One bottle, blown and left standing."""
    q=p-np.array([-.19,.27,0]); y=q[...,1]; x=np.abs(q[...,0])
    w=np.interp(y,(-1.35,-1.2,-.9,-.5,-.1,.25,.5,.7,1.25,1.35),(.55,.85,1.02,1.03,.86,.52,.28,.22,.22,.36)); d=np.maximum(np.maximum(np.abs(x-w)-.05,np.abs(q[...,2])-.05),np.abs(y)-1.35)*.6
    d=np.minimum(d,np.maximum(np.maximum(x-w,np.abs(y+1.32)-.05),np.abs(q[...,2])-.05)); a=np.hypot(q[...,0],y+.55); return np.minimum(d,np.maximum(np.maximum(np.abs(a-.72)-.045,np.abs(q[...,2])-.04),np.maximum(q[...,0]+.38,-.6-y)))
def oven(p):
    """One mouth of iron, shut."""
    x=p[...,0]-.10; y=p[...,1]-.45; z=np.abs(p[...,2]); r=np.hypot(x,np.maximum(y,0)); d=np.maximum(np.maximum(np.abs(r-.54)-.095,z-.2),-2.2-y)
    g=np.abs((x+.13)%.26-.13)-.05; return np.minimum(d,np.maximum(np.maximum(g,z-.06),np.maximum(r-.5,-2.2-y)))*.8
def cage(p):
    """The ribs of something that swam: a spine and five pairs."""
    x=np.abs(p[...,0]+1.6); y=p[...,1]; z=p[...,2]; d=np.maximum(np.hypot(x,z)-.09-.03*np.cos(y*21),np.maximum(y-1.75,-.45-y))*.7
    for i in range(5):
        w=.94-.055*(i-1.5)**2; t=np.clip(x/w,0,1); h=1.48-.36*i+.16*np.sin(t*np.pi)-.62*t**4; d=np.minimum(d,np.maximum(np.hypot((y-h)*.8,z-.3*np.sin(t*2.6))-.085*(1-.6*t),x-w)*.7)
    return d
def drop(p):
    """One drop of oil, about to fall."""
    y=p[...,1]-.42; r=np.hypot(p[...,0],p[...,2]); w=np.interp(y,(-.98,-.93,-.80,-.55,-.25,.1,.5,.9,1.3,1.7),(.02,.26,.52,.72,.77,.66,.42,.22,.13,.18)); return np.maximum(r-w,-.98-y)*.55
def bloom(p):
    """One flower that opens where no light comes."""
    p=(p-np.array([-1.32,.05,0]))/.86; d=cap(p,(.10,-2.2,0),(-.12,-.9,0),.08,.075); d=sm(d,cap(p,(-.12,-.9,0),(0,.4,0),.075,.10),.05); q=p-np.array([0,.55,0]); r=np.hypot(q[...,0],q[...,1]); a=np.arctan2(q[...,0],q[...,1])
    w=2*np.pi/8; s=((a+w/2)%w-w/2)*r; d=np.minimum(d,np.maximum(np.maximum(np.abs(s)-.29*np.sin(np.clip((r-.25)/.95,0,1)*np.pi)**.8,np.abs(q[...,2]-.25*r)-.05),r-1.2)*.6); return np.minimum(d,ell(q,(0,0,.15),(.24,.24,.2)))*.85
def stair(p):
    """A stair that goes down and ends."""
    d=np.full(p.shape[:-1],9.)
    for i in range(5): d=np.minimum(d,box(p,(-2.42+.37*i,-.13-.20*i,0),(.165,.24-.03*i,.2),.01))
    return d*.9
def gaze(p):
    """One eye, half shut."""
    q=(p-np.array([1.72,-.12,0]))/.52; x=q[...,0]; y=q[...,1]; z=np.abs(q[...,2]); r=np.hypot(x,y); h=1.02*np.clip(1-(x/1.8)**2,0,1); l=np.abs(np.abs(y)-h)-.11
    d=np.maximum(np.maximum(l,np.abs(x)-1.8),z-.12)*.55; m=np.maximum(np.minimum(np.abs(r-.68)-.11,r-.30),np.abs(y)-h+.2); return np.minimum(d,np.maximum(m,z-.12)*.6)*.52
def egg(p):
    """One egg, and what was in it is gone."""
    q=p-np.array([-.55,.12,0]); x=q[...,0]; y=q[...,1]; d=ell(q,(0,0,0),(1.0,1.38,1.0)); c=.38+.24*np.abs((x*2.6)%2-1)+.30*x
    return np.maximum(np.maximum(d,-d-.07),y-c)*.7
def tail(p):
    """The end of something very long, curled up asleep."""
    x=p[...,0]+1.62; y=p[...,1]-.10; z=p[...,2]; r=np.hypot(x,y); a=np.arctan2(y,x); d=np.full(r.shape,9.)
    for k in range(3):
        t=(-np.pi/2-a)%(2*np.pi)+2*np.pi*k; R=.90*np.exp(-.115*t); w=.21*np.exp(-.125*t); d=np.minimum(d,np.where(t<15,np.hypot(r-R,z)-w,9.))
    return np.minimum(d,cap(p,(-1.62,-.80,0),(-2.9,-1.0,0),.21,.25))*.7
def sleeper(p):
    """What the lamp has burned: it lies round the light, one eye closed."""
    x=.28-p[...,0]; y=p[...,1]+1.0; z=p[...,2]; r=np.hypot(x,y); t=np.clip(np.arctan2(y,x)/np.pi,0,1); w=.46*(1-t)**.75+.05
    d=np.where(y>-.4,np.hypot(r-1.50-.10*np.sin(t*np.pi),z)-np.where((y<0)&(x<0),.05,w),9.); q=np.stack([x,p[...,1],z],-1); d=sm(d,ell(q,(1.55,-.62,.15),(.80,.56,.45)),.15); e=np.hypot(x-1.62,p[...,1]+.42)
    return smax(d,-np.maximum(np.maximum(np.abs(e-.27)-.05,p[...,1]+.50),-z),.01)*.6
