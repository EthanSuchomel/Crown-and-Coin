# griffinfold_rig.npz for blender_unit.py: the landed Griffin (stand + 16 walk frames)
import numpy as np, json
from rig_f import *
P = np.load('fold_P.npy').astype(np.float64); I = np.load('fold_I.npy').reshape(-1, 3)
idx, w0 = weights(P); F = frames()
W = np.array([[f[0][k] for k in ORDER] for f in F], np.float32); T = np.array([[f[1][k] for k in ORDER] for f in F], np.float32)
Jm = np.array([J[k] for k in ORDER], np.float32); beak = int(np.argmax(P[:, 2]))
_, first = np.unique(np.sort(I, 1), axis=0, return_index=True); keep = np.zeros(len(I), bool); keep[first] = True; I = I[keep]
def elen(X): return np.stack([np.linalg.norm(X[I[:, a]] - X[I[:, b]], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], 1)
L0 = elen(P); hide = []; probe = []
for Wf, Tf in F:
    X = skin(P, idx, w0, Wf, Tf); L = elen(X)
    hide.append(np.packbits(((L > 1.8 * L0) & (L - L0 > 0.02)).any(1)))
    probe.append([[0, GROUND, 0], [0, GROUND, WALK['stride']], [0, GROUND, WALK['stride']], list(X[beak])])
print('torn faces per frame', [int(np.unpackbits(h)[:len(I)].sum()) for h in hide])
np.savez_compressed('griffinfold_rig.npz', hide=np.array(hide), nface=len(I), tri_check=I[:2000].astype(np.int32), idx=idx.astype(np.uint8), w0=w0.astype(np.float32),
                    W=W, T=T, J=Jm, names=np.array(ORDER), probe=np.array(probe, np.float32))
