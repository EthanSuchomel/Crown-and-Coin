# per frame: triangles whose edges stretch most (ratio deformed/rest), and where they sit (bones, position)
import numpy as np, sys, anim_r as A
from rig_r import *
P = np.load('P.npy').astype(np.float64); I = np.load('I.npy').reshape(-1, 3); idx = np.load('idx.npy'); w0 = np.load('w0.npy')
F = A.frames(P, idx, w0)
E = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); L0 = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); ok = L0 > 1e-5
sel = [int(a) for a in sys.argv[1].split(',')] if len(sys.argv) > 1 else range(len(F))
for f in sel:
    W, T = F[f]; Q = skin(P, idx, w0, W, T); L = np.linalg.norm(Q[E[:, 0]] - Q[E[:, 1]], axis=1)
    r = np.where(ok, L / np.maximum(L0, 1e-9), 1); bad = (r > 2.0) & (L > 0.004)
    v = np.unique(E[bad].ravel())
    if len(v) == 0: print(f, 'ok'); continue
    hb = [ORDER[k] for k in np.unique(idx[v, 0])]
    print(f, 'edges', bad.sum(), 'max', round(r[ok].max(), 1), 'len mm', round(1000 * L[bad].max(), 1), 'z %.3f..%.3f y %.3f..%.3f x %.3f..%.3f' % (P[v, 2].min(), P[v, 2].max(), P[v, 1].min(), P[v, 1].max(), P[v, 0].min(), P[v, 0].max()), hb)
