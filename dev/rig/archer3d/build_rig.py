# Builds archer_rig.npz for blender_archer.py: each point's part, per frame each part's W/T, and the probes
# (near muzzle, far muzzle, ground at 0, ground one stride on). v6: the hand is the whole cannon (cannon_geo.py).
import numpy as np
from cannon_geo import measure
from anim_a import *
P = np.load('P.npy').astype(np.float64); g = measure(P, np.load('col.npy'))
lab = parts(P, hand={k: g[k]['mask'] for k in 'LR'})
F = frames(P, lab)
names = list(ORDER); li = np.array([names.index(p) for p in lab], np.uint8)
W = np.array([[f[1][p] for p in names] for f in F], np.float32); T = np.array([[f[2][p] for p in names] for f in F], np.float32)
piv = np.array([PIVOT[p] for p in names], np.float32)
mz = muzzles(F); gr = np.array([[-0.08, GROUND, 0.0], [-0.08, GROUND, STRIDE]])
probe = np.array([np.vstack([m, gr]) for m in mz], np.float32)
np.savez_compressed('archer_rig.npz', lab=li, W=W, T=T, piv=piv, names=np.array(names), probe=probe)
np.save('lab_v6.npy', lab.astype('U6'))
print(len(F), 'frames;', {p: int((lab == p).sum()) for p in ('faL', 'haL', 'faR', 'haR')}); print(probe[0])
