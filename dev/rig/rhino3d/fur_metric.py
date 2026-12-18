import numpy as np, sys
sys.path.insert(0, sys.argv[1]); sys.path.insert(1,'/home/claude/rhino')
from rig_r import weights, skin, GROUND
import anim_r as A
P=np.load('/home/claude/rhino/P.npy').astype(np.float64); I=np.load('/home/claude/rhino/I.npy').reshape(-1,3); idx,w0=weights(P)
if len(sys.argv)>2: np.save('/home/claude/rhino/idx.npy',idx); np.save('/home/claude/rhino/w0.npy',w0)
F=A.frames(P,idx,w0)
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); L0=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)
fr=(P[E[:,0],2]>0.05)&(P[E[:,0],1]<0.0); hk=(P[E[:,0],2]<-0.12)&(P[E[:,0],1]<-0.05); tf=0; th=0
for f in range(len(F)):
    W,T=F[f]; Q=skin(P,idx,w0,W,T); d=np.linalg.norm(Q[E[:,0]]-Q[E[:,1]],axis=1)-L0
    a=int(((d>0.02)&fr).sum()); b=int(((d>0.02)&hk).sum()); tf+=a; th+=b
    if f in (0,4,12,17,18,19,20,21,24,28): print(f,'F',a,'H',b,'low %.1f'%(1000*(Q[:,1].min()-GROUND)), end=' | ')
print('\nTOTAL front',tf,'hind',th)
