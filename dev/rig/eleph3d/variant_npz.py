# standing-frame trials for the back bend (frame i of the npz = variant i); python3 variant_npz.py c0 c1 ...
import sys, numpy as np, anim_e as A
from rig_e import *
P = np.load('P.npy').astype(np.float64); col = np.load('col.npy'); idx, w0 = weights(P, col); np.save('idx.npy', idx); np.save('w0.npy', w0)
C = [float(c) for c in sys.argv[1:]] or [0, 8, 12, 16]; F = []
for c in C:
    A.set_chest(c); F.append(A.stand(None, None, None))
Wm = np.array([[f[0][k] for k in ORDER] for f in F], np.float32); Tm = np.array([[f[1][k] for k in ORDER] for f in F], np.float32)
np.savez_compressed('eleph_trial.npz', idx=idx, w0=w0.astype(np.float32), W=Wm, T=Tm, J=np.array([J[k] for k in ORDER], np.float32),
                    names=np.array(ORDER), probe=np.zeros((len(F), 2, 3), np.float32))
print(Wm.shape, C)
