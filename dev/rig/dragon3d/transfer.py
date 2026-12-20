# Carry Ethan's model-A part painting to another model, bone by bone: each point of the new model is placed relative to its
# nearest bone (along it, and its offset from it), moved onto the same bone of model A, and takes A's paint there.
# Bones the new model has but A hasn't (extra tail bones) map onto A's tail by how far along the tail they are.
import numpy as np, json, sys
from scipy.spatial import cKDTree
X = sys.argv[1]
g = lambda b: np.array([b[0], b[2], -b[1]], float)
JA = json.load(open('dragonA_joints.json')); JX = json.load(open(f'dragon{X}_joints.json'))
A = np.load('A_P.npy').astype(float); PX = np.load(f'{X}_P.npy').astype(float)
D = np.load('dragonA_paint.npz'); REG = sorted(D.files); RA = np.stack([D[r] for r in REG], 1).astype(np.float32) / 255
labA = np.where(RA.max(1) > 0.5, RA.argmax(1), len(REG))          # len(REG) = body
def seg(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t
def chainpts(J, names): return [g(J[names[0]]['head'])] + [g(J[n]['tail']) for n in names]
def along(pts, f):   # point at fraction f of the way along a polyline
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; c = f * L[-1]
    i = min(np.searchsorted(L, c, 'right') - 1, len(pts) - 2); u = (c - L[i]) / max(L[i + 1] - L[i], 1e-9); return pts[i] + u * (pts[i + 1] - pts[i]), pts[i + 1] - pts[i]
tailA = [k for k in JA if k.startswith('Tail')]; tailX = [k for k in JX if k.startswith('Tail')]
TA, TX = np.array(chainpts(JA, tailA)), np.array(chainpts(JX, tailX))
LX = np.r_[0, np.cumsum(np.linalg.norm(np.diff(TX, axis=0), axis=1))]
def rot_to(u, v):
    u = u / np.linalg.norm(u); v = v / np.linalg.norm(v); c = u @ v; w = np.cross(u, v); s = np.linalg.norm(w)
    if s < 1e-9: return np.eye(3)
    K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]]) / s; a = np.arctan2(s, c)
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
names = list(JX); dist = np.stack([seg(PX, g(JX[k]['head']), g(JX[k]['tail']))[0] for k in names], 1); near = dist.argmin(1)
# size of model X against A: how thick the body is, from the hips-to-chest length
sz = np.linalg.norm(g(JX['Chest']['tail']) - g(JX['Hips']['head'])) / np.linalg.norm(g(JA['Chest']['tail']) - g(JA['Hips']['head']))
print('size ratio', round(sz, 3))
Q = np.zeros_like(PX)
for i, k in enumerate(names):
    m = near == i
    if not m.any(): continue
    a, b = g(JX[k]['head']), g(JX[k]['tail']); _, t = seg(PX[m], a, b); base = a + t[:, None] * (b - a); off = PX[m] - base
    if k.startswith('Tail'):
        j = tailX.index(k); f = (LX[j] + t * (LX[j + 1] - LX[j])) / LX[-1]
        for n, (ff, o) in enumerate(zip(f, off)):
            p, d = along(TA, ff); Q[np.nonzero(m)[0][n]] = p + rot_to(b - a, d) @ o / sz
        continue
    a2, b2 = g(JA[k]['head']), g(JA[k]['tail']); Rm = rot_to(b - a, b2 - a2)
    Q[m] = a2 + t[:, None] * (b2 - a2) + (off @ Rm.T) / sz
_, nn = cKDTree(A).query(Q, k=5)
votes = np.stack([(labA[nn] == r).sum(1) for r in range(len(REG) + 1)], 1); lab = votes.argmax(1)
for r, nm in enumerate(REG + ['Body']): print(nm, int((lab == r).sum()))
np.save(f'{X}_regions.npy', lab.astype(np.uint8)); json.dump(REG, open('regions_sorted.json', 'w'))
