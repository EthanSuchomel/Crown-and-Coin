# eleph_rig.npz for blender_eleph.py: per point its two bones (idx) and the first one's weight (w0); per frame each
# bone's W/T (GLB coords); pivots J; probes (ground 0 and one stride ahead; the near tusk tip).
import numpy as np
from rig_e import *
from anim_e import frames, STRIDE, RUN_N
P = np.load('P.npy').astype(np.float64); col = np.load('col.npy')
idx, w0 = weights(P, col); F = frames()
W = np.array([[f[0][k] for k in ORDER] for f in F], np.float32); T = np.array([[f[1][k] for k in ORDER] for f in F], np.float32)
Jm = np.array([J[k] for k in ORDER], np.float32)
probe = np.array([[[0, GROUND, 0], [0, GROUND, STRIDE]] for _ in F], np.float32)
np.savez_compressed('eleph_rig.npz', idx=idx, w0=w0.astype(np.float32), W=W, T=T, J=Jm, names=np.array(ORDER), probe=probe)
print(W.shape, idx.shape)
