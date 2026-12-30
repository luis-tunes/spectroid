# What hangs behind each sculpture. No two are alike.
import numpy as np
from actors import singer,tower
import first
from scipy.ndimage import gaussian_filter
INK={1:(0,0,1),2:(1,0,0),3:(1,0,1),5:(0,1,1)}
ONE=('chair','lantern','chain','landing','cog','wicks','counter','sand','rope','lens',
     'void','shell','coral','palms','prism','husk',
     'elbow','screw','fan','flask','oven','cage','drop',
     'bloom','stair','gaze','egg','tail','sleeper','choir','face')        # scenes of one shape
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
    if back=='lens':                                                                             # cut in rings, finer and finer, with a bead in the middle
        q=np.hypot(xx-127.5,yy-63.5); v=q<9.5
        for a,b in((13,21.5),(24.5,31.5),(34,39.5),(41.5,44),(46,47.6)): v|=(q>a)&(q<b)
        v&=~((q>13)&(q<39.5)&(np.abs((an2:=np.arctan2(yy-63.5,xx-127.5)*4/np.pi)-np.round(an2))*q*np.pi/4<1.1)); v&=~(np.hypot(xx-124,yy-60)<2.6)
        return v[...,None]*np.array(INK[3 if th==4 else 1],float)
    if back=='face': v=xx<0; v[16:128,48:208]=first.face(); return v[...,None]*np.array(INK[1],float)
    if back=='choir':                                                                            # the third is behind the bell: choir.asm shows it
        v=xx<0; v[96:144,24:56]=singer(0); v[64:112,200:232]=singer(1); v[16:72,88:168]=tower()
        r=np.abs(xx-215.5); v|=(yy>=112)&(yy<144)&((r<13)&(yy<115)|(r<9)&(yy>117)&(r%6>2)&(yy<139)|(r<13)&(yy>140))      # a pillar under the second
        return v[...,None]*np.array(INK[1],float)
    if back in ONE: return img                                              # one shape, and the dark
    return img
