import numpy as np, sys
from anim_b import *
nm = sys.argv[1]; P = np.load(nm + '_P.npy').astype(np.float64); I = np.load(nm + '_I.npy').reshape(-1, 3)
idx = np.load(nm + '_idx.npy'); w0 = np.load(nm + '_w0.npy')
A = Anim(nm); F = getattr(A, sys.argv[2] if len(sys.argv) > 2 else 'frames')()
def elen(X): return np.stack([np.linalg.norm(X[I[:, a]] - X[I[:, b]], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], 1)
L0 = elen(P)
for f, (W, T) in enumerate(F):
    L = elen(A.r.skin(P, idx, w0, W, T)); r = (L / np.maximum(L0, 1e-6)).max(1); dl = (L - L0).max(1); bad = (r > 1.6) & (dl > 0.01)
    c = P[I[bad]].mean(1); top = np.argsort(-dl * bad)[:3]
    print(f, 'bad', bad.sum(), 'max ratio %.2f' % r.max(), 'squash min %.2f' % (L / np.maximum(L0, 1e-6)).min(), ('where ' + str(np.round(np.percentile(c, [10, 50, 90], 0), 3).tolist())) if bad.sum() else '', 'worst', [(np.round(P[I[t]].mean(0), 3).tolist(), round(float(dl[t]), 3)) for t in top] if bad.sum() else '')
