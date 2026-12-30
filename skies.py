# What hangs behind each sculpture. No two are alike.
import numpy as np
from scipy.ndimage import gaussian_filter
INK={1:(0,0,1),2:(1,0,0),3:(1,0,1),5:(0,1,1)}
def sky(back,th,xx,yy,R,an,img):
    ink=np.array(INK[1 if th==1 else 2 if th==2 else 3],float); f=lambda a:np.clip(a,0,1)[...,None]*ink
    ring=lambda r,w:np.exp(-((R-r)/w)**2)
    low=np.clip((yy-70)/90,0,1); fade=np.clip(1-R/118,0,1)
    if back=='moon':
        n=np.random.default_rng(2).standard_normal(xx.shape); n=gaussian_filter(n,5,mode='wrap'); n/=n.std()
        q=np.hypot(xx-176,yy-52); sh=np.clip(.35+(176-xx)/60+(52-yy)/90,0,1)*(1+.18*n)
        img=np.where(q<37,sh,np.exp(-(q-37)/16)*.35)[...,None]*np.array((1,.15,1)); st=np.random.default_rng(4).random(xx.shape)>.9975
        img[st&(q>45)&(yy<130)]=1; return img
    if back=='gate': return f(fade**1.1*(.12+.88*(np.cos(an*24)>.1))*.55+.5*ring(74,1.6)+.4*ring(80,1))
    if back=='spire':                                                    # aurora
        c=np.sin(xx*.075+1.3*np.sin(yy*.035)+.6); return f((np.clip(c,0,1)**2*.75+.25*np.clip(-c,0,1)**6)*np.clip(1-np.abs(yy-52)/62,0,1))
    if back=='hands': return f(sum(ring(r,3.2)*(1.0-r/150) for r in range(10,120,17))+.9*np.exp(-(R/8)**2))
    if back=='idol': return f(fade**1.1*(.12+.88*(np.cos(an*24)*.5+.5>.55))*.95+ring(74,1.6)+.8*ring(80,1))
    if back=='bell': return f(.55*np.clip(1-np.abs((xx-128)/(20+yy*.55)),0,1)*(1-yy/220))        # a shaft of light
    if back=='garden': return f(.6*low**1.5*(.6+.4*np.sin(yy*.5)))                               # water
    if back=='skull': return f(.55*ring(86,14)*(yy<130))
    if back=='tree':                                                                             # a far cave mouth
        q=np.hypot((xx-190)/62,(yy-66)/48); return f(.62*np.clip(1.15-q,0,1)**.7)
    if back=='eye': return f(.55*np.exp(-((yy-64)/34)**2)*(.35+.65*(np.sin(yy*.8)>.2)))
    if back=='glass': return f(.6*np.clip(1-np.hypot(xx-128,yy-150)/110,0,1))
    if back=='heart': return f(.55*low*(.5+.5*np.cos(xx*.12)))
    if back=='table':                                                                            # a cross of night through a window
        u,v=(xx-64)/22,(yy-44)/22; w=(np.abs(u)<1)&(v<1)&(np.hypot(u,np.minimum(v,0))<1)&(np.abs(u)>.07)&(np.abs(v-.1)>.07); return f(w*(.62-.18*v))
    if back=='lantern':                                                                          # panes round the lamp room, night outside
        g=np.abs((xx-128)/19.%1-.5)<.44; h=np.abs((yy-20)/30.%1-.5)<.46; return f((.05+.30*np.exp(-((yy-128)/50)**2-((xx-88)/110)**2))*g*h*(yy<128))
    if back=='chain':                                                                            # looking down a square shaft
        q=np.maximum(np.abs(xx-128)*.8,np.abs(yy-78)); return f(.42*((np.log(q+6)*5.2)%1>.5)*np.clip(q/85-.25,0,1))
    return img
