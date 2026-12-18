# crop-pixel (ov2.png) -> the near-side 3D body point under it (stand pose, wings hidden)
import numpy as np, anim_g
from cam import camrot
from rig_g import wing_w
P = np.load('grif_P.npy').astype(np.float64); idx = np.load('idx.npy'); w0 = np.load('w0.npy')
hmin, vmax, S, PAD, ox, oy, s = np.load('/tmp/ov_map.npy')
W, T, mw = anim_g.stand(); Q = anim_g.skin(P, idx, w0, W, T); R = camrot(30, 10); A = Q @ R.T
body = (wing_w(P, 'n') < 0.5) & (wing_w(P, 'f') < 0.5)
def to_cam(cx, cy):
    rx, ry = cx + 100 - PAD, cy + 150 - PAD; return (rx - 20) / S + hmin, vmax - (ry - 20) / S
def pick(cx, cy, r=3):
    h, v = to_cam(cx, cy); d2 = ((A[:, 2] - h) ** 2 + (A[:, 1] - v) ** 2) * S * S; m = body & (d2 < r * r)
    if not m.any(): return None, (h, v)
    i = np.nonzero(m)[0][A[m, 0].argmin()]; return Q[i], (h, v)
if __name__ == '__main__':
    import sys
    for a in sys.argv[1:]:
        cx, cy = map(float, a.split(',')); q, hv = pick(cx, cy); print(a, None if q is None else q.round(3), np.round(hv, 3))
