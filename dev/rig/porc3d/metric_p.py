import numpy as np, anim_p as A, collections, sys
from rig_p import *
P=np.load('P.npy').astype(np.float64); I=np.load('I.npy').reshape(-1,3)
idx,w0=weights(P); np.save('idx.npy',idx); np.save('w0.npy',w0)
F=A.frames(P,idx,w0)
E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); L0=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1); tot=0
for f in range(len(F)):
    Q=skin(P,idx,w0,*F[f]); d=np.linalg.norm(Q[E[:,0]]-Q[E[:,1]],axis=1)-L0; bad=d>0.015; tot+=int(bad.sum())
    low=1000*(Q[:,1].min()-GROUND)
    if bad.sum()>30:
        v=np.unique(E[bad].ravel()); c=collections.Counter((ORDER[a],ORDER[b]) for a,b in idx[v]).most_common(2)
        print(f,int(bad.sum()),'max %.0f'%(1000*d.max()),'low %.1f'%low,'z %.2f..%.2f y %.2f..%.2f'%(P[v,2].min(),P[v,2].max(),P[v,1].min(),P[v,1].max()),c)
    else: print(f,'ok low %.1f'%low)
print('TOTAL',tot)
