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
def table(p):
    """A table laid for six, one chair pushed back."""
    p=(p-np.array([-1.5,.0,0]))/.60
    d=box(p,(0,-.62,0),(2.05,.055,.62)); d=np.minimum(d,box(p,(0,-.82,.45),(1.85,.10,.03))); q=mir(p)
    d=np.minimum(d,cap(q,(1.75,-.7,.4),(1.68,-2.4,.45),.10,.05)); d=np.minimum(d,ell(q,(1.73,-1.1,.42),(.15,.12,.15)))
    for i in range(6):
        x=-1.75+.7*i; gone=i==4; z=-.95; y=.18 if gone else 0; x+=.12*gone; t=.16*gone       # chairs, a ring let into each back
        c=p-np.array([x,y,z]); c=np.stack([c[...,0]+t*c[...,1],c[...,1],c[...,2]],-1)
        d=np.minimum(d,np.minimum(tor(c,(0,.62,0),.235,.05),tor(c,(0,.62,0),.09,.035)))
        for s in(-1,1): d=np.minimum(d,cap(c,(s*.24,.55,0),(s*.24,-2.2,0),.045,.045))
        d=np.minimum(d,box(c,(0,.12,0),(.24,.03,.02)))
        x=-1.7+.68*i; d=np.minimum(d,ell(p,(x,-.53,.25),(.23,.035,.2))); d=np.minimum(d,cap(p,(x+.27,-.55,.05),(x+.27,-.36,.05),.05,.075))
    d=np.minimum(d,cap(p,(0,-.55,-.1),(0,.05,-.1),.055,.045)); d=np.minimum(d,ell(p,(0,-.53,-.1),(.2,.06,.2)))
    return d*.5
def lantern(p):
    """The great lamp, out: ribs of glass round a bull's eye, under a cap."""
    p=(p-np.array([-.94,.14,0]))/.70; y=p[...,1]-.1; r=np.hypot(p[...,0],p[...,2]); w=.62+.50*np.cos(np.clip(y/1.15,-1,1)*1.35); d=np.maximum(r-w-.05*np.abs(np.cos(y*13)),np.abs(y)-1.02)*.7
    q=np.hypot(p[...,0],y); f=p[...,2]; d=smax(d,-np.maximum(q-.60,.35-f),.03); d=np.minimum(d,ell(p,(0,.1,.72),(.27,.27,.2)))
    for a in(.36,.50): d=np.minimum(d,tor(p,(0,.1,.92),a,.045))
    for h,a,b in((1.12,.82,.09),(-1.0,.86,.09),(-1.22,1.05,.12)): d=np.minimum(d,np.maximum(r-a,np.abs(y-h)-b))
    d=np.minimum(d,np.maximum(r-np.interp(y,(1.2,1.75,1.95),(.95,.22,.05)),np.maximum(1.2-y,y-1.95))*.6); d=np.minimum(d,ell(p,(0,2.12,0),(.13,.13,.13)))
    for i in range(6):
        a=i*np.pi/3; c,s=np.cos(a)*1.22,np.sin(a)*1.22; d=np.minimum(d,cap(p,(c,-1.3,s),(c,1.25,s),.045,.045))
    d=np.minimum(d,np.hypot(r-1.22,y-1.25)-.06); d=np.minimum(d,np.maximum(r-.34-.12*np.cos(y*4)**2,np.maximum(y+1.3,-2.2-y)))
    return d*.62
def chain(p):
    """The chain that turned the light, over its wheel."""
    a=np.arctan2(p[...,1]-1.15,p[...,0]+1.2); q=np.hypot(p[...,0]+1.2,p[...,1]-1.15); z=np.abs(p[...,2]+.35)
    d=np.hypot(np.maximum(np.abs(q-.88)-.07,0),z)-.10; d=np.minimum(d,ell(p,(-1.2,1.15,-.3),(.2,.2,.2)))
    d=np.minimum(d,np.maximum(np.maximum(np.abs(np.sin(a*3))*q-.075,z-.05),q-.85)*.7)
    for i in range(8):
        y=1.45-.46*i; k=p-np.array([0,y,.3]); u,v=(0,2) if i%2 else (2,0); m=np.maximum(np.abs(k[...,1])-.13,0)
        d=np.minimum(d,np.hypot(np.hypot(k[...,v],m)-.23,k[...,u])-.095)
    return d*.85
