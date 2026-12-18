# ape_rig.npz for blender_ape.py: per point its two bones (idx) and the first one's weight (w0); per frame each
# bone's W/T (GLB coords); pivots J; probes per frame: ground under the body, one walk stride and one charge stride
# ahead (twice), and the near fist's knuckles (where the smash lands).
import numpy as np
from rig_a import *
from anim_a import frames, WALK
P = np.load('P.npy').astype(np.float64)
idx, w0 = weights(P); F = frames(P, idx, w0)
W = np.array([[f[0][k] for k in ORDER] for f in F], np.float32); T = np.array([[f[1][k] for k in ORDER] for f in F], np.float32)
Jm = np.array([J[k] for k in ORDER], np.float32)
tip = int(np.argmin(np.where((P[:, 0] < -0.15) & (P[:, 2] > 0.05), P[:, 1], 9))); probe = []
for Wf, Tf in F:
    q = skin(P[tip:tip + 1], idx[tip:tip + 1], w0[tip:tip + 1], Wf, Tf)[0]
    probe.append([[0, GROUND, 0], [0, GROUND, WALK['stride']], [0, GROUND, WALK['stride']], list(q)])
np.savez_compressed('ape_rig.npz', idx=idx.astype(np.uint8), w0=w0.astype(np.float32), W=W, T=T, J=Jm, names=np.array(ORDER), probe=np.array(probe, np.float32))
print(W.shape, idx.shape, 'horn tip', P[tip].round(3))
