import numpy as np, anim_a as A, collections, sys
from rig_a import *
P=np.load('P.npy').astype(np.float64); I=np.load('I.npy').reshape(-1,3)
idx,w0=weights(P); np.save('idx.npy',idx); np.save('w0.npy',w0)
F=A.frames(P,idx,w0)
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); L0=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1); tot=0
for f in range(len(F)):
    Q=skin(P,idx,w0,*F[f]); d=np.linalg.norm(Q[E[:,0]]-Q[E[:,1]],axis=1)-L0; bad=d>0.025; tot+=int(bad.sum())
    if f in (0,4,8,12,17,18,19,20,21):
        v=np.unique(E[bad].ravel()); key=np.round(P[v]/0.06).astype(int); u,inv,cnt=np.unique(key,axis=0,return_inverse=True,return_counts=True)
        top=[]
        for kk in np.argsort(-cnt)[:2]:
            vv=v[inv.ravel()==kk]; c=collections.Counter((ORDER[a],ORDER[b]) for a,b in idx[vv]).most_common(1)[0][0]
            top.append('%d@(%.2f,%.2f,%.2f)%s'%(len(vv),*P[vv].mean(0),c))
        print(f,int(bad.sum()),'max %.0f'%(1000*d.max()),'low %.1f'%(1000*(Q[:,1].min()-GROUND)),top)
print('TOTAL',tot)
