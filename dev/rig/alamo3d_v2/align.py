# Lines up each pair of legs front to back: the near and far hind legs (and the near and far front legs) are moved
# along the body (z) onto their pair's mean position, so the hips (and shoulders) sit level with each other. Each leg
# moves as one piece (feet stay flat on the ground); the move fades out over the thigh/shoulder into the body, near
# the leg only, and toward the body's midline so the belly does not shear.
import numpy as np, sys
P = np.load(sys.argv[1]).astype(np.float64); Q = P.copy()
h = P[:, 1] - P[:, 1].min(); HB = 0.1056
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
side = {'near': P[:, 0] < 0, 'far': P[:, 0] > 0}
def zc(zr, sd):
    v = []
    for t in np.linspace(0.05, 0.9, 18):
        q = P[side[sd] & (np.abs(h - t * HB) < 0.0025) & (P[:, 2] > zr[0]) & (P[:, 2] < zr[1])]
        v.append((q[:, 2].min() + q[:, 2].max()) / 2)
    return float(np.mean(v))
LEGS = {'hind': dict(zr=(-0.06, 0.19), R=(0.06, 0.11), H=(0.13, 0.25)),
        'front': dict(zr=(0.19, 0.45), R=(0.05, 0.095), H=(0.13, 0.26))}
rep = {}
for nm, L in LEGS.items():
    c = {sd: zc(L['zr'], sd) for sd in side}; mid = (c['near'] + c['far']) / 2
    for sd in side:
        dz = mid - c[sd]
        w = (1 - ss(*L['H'], h)) * (1 - ss(*L['R'], np.abs(P[:, 2] - c[sd]))) * side[sd]
        w = w * np.where(h < HB * 0.94, 1, ss(0.0, 0.035, np.abs(P[:, 0])))   # above the belly: fade toward the midline
        Q[:, 2] += w * dz
        rep[(nm, sd)] = (round(c[sd], 4), round(dz, 4), int((w > 0.01).sum()))
for k, v in rep.items(): print(k, 'centre', v[0], 'moved by', v[1], 'verts', v[2])
np.save(sys.argv[2], Q.astype(np.float32))
