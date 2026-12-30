# Runs rock.asm on a simulated Z80 and checks it, byte for byte, against rock.py. Then draws it by the painted rooms.
import subprocess,sys,numpy as np
from skoolkit.simulator import Simulator
from PIL import Image
import rock,world
from paint import show
open('wear.inc','w').write(rock.tables())
open('/tmp/r.asm','w').write(' device zxspectrum48\n org $8000\n include "rock.asm"\n savebin "/tmp/r.bin",$8000,$-$8000\n')
subprocess.run(['sjasmplus','--nologo','--msg=war','-I.','/tmp/r.asm'],check=True)
code=open('/tmp/r.bin','rb').read(); z=np.load('rooms.npz'); print('code',len(code))
def spectrum(bits,at,art,k,n):
    m=[0]*65536; m[0x8000:0x8000+len(code)]=code; t=rock.pack(k); m[0xA000:0xA000+len(t)]=t
    cell=lambda c:{' ':0,'#':1,'=':2}.get(c,5)
    m[0x6000:0x7600]=np.packbits(bits,axis=1).T.tobytes(); m[0x7600:0x78C0]=at.astype('uint8').tobytes(); m[0x7900:0x7BC0]=[cell(c) for c in art.ravel()]
    m[0xFEFE:0xFF00]=[0,0]; s=Simulator(m,{'PC':0x8000,'SP':0xFEFE,'A':n}); r=s.registers
    while r[24]!=0: s.run()
    p=np.array(m[0x6000:0x7600],'uint8').reshape(32,176).T
    return np.unpackbits(p,axis=1)>0,np.array(m[0x7600:0x78C0]).reshape(22,32),r[25]
ZONES=[(1,'vigia'),(4,'pendulo'),(8,'sal'),(12,'lagar'),(6,'breu'),(15,'nadir')]
if __name__=='__main__':
    worst=0; im=Image.new('RGB',(520,1080),(60,60,60))
    for n in range(16):
        art=np.array([list(r) for r in world.rooms[n][2]]); b,a=z[f'b{n}'],z[f'a{n}'].astype(int); blank=b&~(np.kron(np.isin(art,('#','=')),np.ones((8,8)))>0)
        for i,(k,(m,kk)) in enumerate(zip(rock.KINDS,ZONES)):
            B,A,t=spectrum(blank,a,art,k,n); P,Q=rock.build(art,k,n,blank,a); assert (B==P).all() and (A==Q).all(),(n,k,(B!=P).sum(),(A!=Q).sum()); worst=max(worst,t)
        for i,(m,k) in enumerate(ZONES):
            if m==n: B,A,t=spectrum(blank,a,art,k,n); im.paste(show(b,a),(0,i*180)); im.paste(show(B,A),(260,i*180)); print(n,k,t,'T')
    print('same in all rooms and stones; slowest',worst,'T,',round(worst/70908,2),'frames'); im.save('rock.png')
