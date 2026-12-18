# Griffin (Ethan's Hi3D griffin). GLB coords: x across (near side -x), y up (feet about y -0.43), z forward (beak +z).
# Modelled mid-flight: both wings raised (the far one more upright and forward), eagle forelegs reaching forward with the
# talons open, lion hind legs hanging, the tail fanned out behind.
# Bones: body (hips and belly), chest, head (neck, head and ruff), tail (two pieces), each wing in two pieces (arm: the
# shoulder out to the wrist with the coverts and secondaries; hand: the primaries), each leg in three pieces.
import numpy as np
GROUND = -0.435
LEGJ = {  # hind (lion): hip, knee, ankle, paw; front (eagle): shoulder, knee, ankle, foot
    'nh': {'a': (-0.10, -0.16, 0.03), 'b': (-0.10, -0.29, -0.05), 'c': (-0.10, -0.38, -0.045), 'd': (-0.11, -0.42, -0.03)},
    'fh': {'a': (0.12, -0.17, 0.07), 'b': (0.13, -0.31, 0.0), 'c': (0.14, -0.385, 0.02), 'd': (0.155, -0.42, 0.05)},
    'nf': {'a': (-0.08, -0.12, 0.23), 'b': (-0.09, -0.28, 0.30), 'c': (-0.08, -0.34, 0.40), 'd': (-0.08, -0.38, 0.46)},
    'ff': {'a': (0.10, -0.12, 0.24), 'b': (0.11, -0.28, 0.30), 'c': (0.11, -0.325, 0.41), 'd': (0.11, -0.37, 0.47)}}
WINGJ = {'n': {'sh': (-0.10, 0.0, 0.17), 'tip': (-0.279, 0.323, -0.179)},
         'f': {'sh': (0.10, 0.0, 0.20), 'tip': (0.267, 0.436, -0.016)}}
HANDF = 0.30   # the wrist (where the wing bends in flight) sits this far out along shoulder -> tip
J = {'body': (0.0, -0.12, 0.02), 'chest': (0.0, -0.06, 0.16), 'head': (0.0, 0.02, 0.29), 'tail': (0.0, -0.2, -0.17), 'tail2': (0.0, -0.22, -0.3)}
for s in 'nf':
    S = np.array(WINGJ[s]['sh']); T_ = np.array(WINGJ[s]['tip']); J[s + 'wa'] = tuple(S); J[s + 'wh'] = tuple(S + HANDF * (T_ - S))
for l in LEGJ:
    J[l + '1'] = LEGJ[l]['a']; J[l + '2'] = LEGJ[l]['b']; J[l + '3'] = LEGJ[l]['c']
J = {k: np.array(v, float) for k, v in J.items()}
# each wing's plane: u along the span (shoulder -> tip), n out of the wing's upper face (outward), v = n x u across it
WU, WN, WV = {}, {}, {}
for s, n_ in (('n', (-0.941, -0.114, 0.319)), ('f', (0.956, -0.294, 0.004))):   # (PCA of the wing points)
    u = np.array(WINGJ[s]['tip']) - J[s + 'wa']; u /= np.linalg.norm(u); n_ = np.array(n_); n_ = n_ - (n_ @ u) * u; n_ /= np.linalg.norm(n_)
    WU[s], WN[s], WV[s] = u, n_, np.cross(n_, u)
ORDER = ['body', 'chest', 'head', 'tail', 'tail2', 'nwa', 'nwh', 'fwa', 'fwh'] + [l + k for l in ('nh', 'fh', 'nf', 'ff') for k in '123']
PARENT = {'body': None, 'chest': 'body', 'head': 'chest', 'tail': 'body', 'tail2': 'tail', 'nwa': 'chest', 'nwh': 'nwa', 'fwa': 'chest', 'fwh': 'fwa'}
for l in ('nh', 'fh'): PARENT.update({l + '1': 'body', l + '2': l + '1', l + '3': l + '2'})
for l in ('nf', 'ff'): PARENT.update({l + '1': 'chest', l + '2': l + '1', l + '3': l + '2'})
BI = {k: i for i, k in enumerate(ORDER)}
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def seg(P, a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t
def weights(P):
    x, y, z = P.T; n = len(P); Wt = np.zeros((n, len(ORDER)), np.float32)
    up = ss(0.06, 0.2, z); Wt[:, BI['body']] = 1 - up; Wt[:, BI['chest']] = up
    def put(k, w): Wt[:] *= (1 - w[:, None]); Wt[:, BI[k]] += w
    put('head', ss(0.24, 0.31, z) * ss(-0.12, -0.04, y) * (1 - ss(0.085, 0.11, np.abs(x))))
    put('tail', ss(-0.11, -0.19, z)); put('tail2', ss(-0.24, -0.33, z))
    for s, sg in (('n', -1), ('f', 1)):
        S = J[s + 'wa']; T_ = np.array(WINGJ[s]['tip']); d = T_ - S; L = np.linalg.norm(d); u = d / L
        t = ((P - S) @ u) / L
        wing = ss(0.085, 0.11, sg * x) * ss(-0.07, -0.03, y)
        put(s + 'wa', wing); put(s + 'wh', wing * ss(HANDF - 0.04, HANDF + 0.04, t))   # a narrow band, so it bends at one line
    for l in LEGJ:
        A = [np.array(LEGJ[l][k]) for k in 'abcd']; front = l[1] == 'f'
        d1, t1 = seg(P, A[0], A[1]); d2, t2 = seg(P, A[1], A[2]); d3, _ = seg(P, A[2], A[3])
        side = ss(-0.01, 0.03, x) if l[0] == 'f' else 1 - ss(-0.03, 0.01, x)
        r1 = 0.075 if front else 0.1
        w1 = (1 - ss(r1, r1 + 0.03, d1)) * ss(0.0, 0.45, t1) * ss(-0.08, -0.16, y)
        w2 = (1 - ss(0.05, 0.07, d2)); w3 = (1 - ss(0.075, 0.095, d3)) if not front else (1 - ss(0.085, 0.1, d3))
        k = np.argmin(np.stack([d1, d2, d3]), 0)
        for nm, w in (('1', w1 * (k == 0)), ('2', w2 * (k == 1)), ('3', w3 * (k == 2))):
            put(l + nm, w * side * ss(-0.04, -0.1, y) * (ss(-0.15, -0.1, z) if not front else 1))   # the tail feathers stay off the hind legs
    o = np.argsort(-Wt, 1)[:, :2]; w2_ = np.take_along_axis(Wt, o, 1); s_ = w2_.sum(1, keepdims=True); s_[s_ == 0] = 1; w2_ /= s_
    return o.astype(np.uint8), w2_[:, 0].astype(np.float32)
def rot(axis, deg):
    a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def rx(d): return rot((1, 0, 0), d)
def pose(R, O=None):
    W = {}; T = {}; O = O or {}
    for k in ORDER:
        p = PARENT[k]; Rl = R.get(k, np.eye(3))
        if p is None: W[k] = Rl; T[k] = J[k] + O.get(k, 0)
        else: W[k] = W[p] @ Rl; T[k] = T[p] + W[p] @ (J[k] - J[p] + O.get(k, 0))
    return W, T
def skin(P, idx, w0, W, T):
    Wm = np.stack([W[k] for k in ORDER]); Tm = np.stack([T[k] for k in ORDER]); Jm = np.stack([J[k] for k in ORDER])
    out = np.zeros_like(P)
    for slot, w in ((0, w0), (1, 1 - w0)):
        b = idx[:, slot]
        for k in np.unique(b):
            m = b == k; out[m] += w[m, None] * ((P[m] - Jm[k]) @ Wm[k].T + Tm[k])
    return out

def wing_w(P, s):
    x, y, z = P.T; sg = -1 if s == 'n' else 1
    return ss(0.085, 0.11, sg * x) * ss(-0.07, -0.03, y)
FOLD_K = 0.22                                  # how far the feather fan closes (1 = open)
FOLD_DIR = np.array((0.04, -0.28, -1.0))       # the folded wing lies back along the body, sloping with the back (near side; x mirrored)
def fold_morph(P):
    """the folded wings, as a change of the rest shape (a morph): each wing's feather fan closes about the shoulder towards
    its span (the long feathers stack over each other, the outer face stays out), and the closed wing is laid back along
    the side of the body. Returns the points it moves and how far."""
    idx, dis = [], []
    for s in 'nf':
        sg = -1 if s == 'n' else 1; w = wing_w(P, s); m = np.nonzero(w > 0.001)[0]; S = J[s + 'wa']; d = P[m] - S
        a, b, c = d @ WU[s], d @ WV[s], d @ WN[s]; r = np.hypot(a, b); ph = np.arctan2(b, a)
        # the fan closes in feather-wide strips, each turned whole (so a feather keeps its width and slides over the next one
        # instead of being squeezed); the strips further round the fan lie on top
        BW = 0.11; ctr = (np.floor(ph / BW) + 0.5) * BW; ph2 = ph + (FOLD_K - 1) * ctr
        a2, b2 = r * np.cos(ph2), r * np.sin(ph2); c2 = c + 0.006 * np.abs(ctr) / BW
        uf = FOLD_DIR.copy(); uf[0] *= -sg; uf /= np.linalg.norm(uf); nf = np.array([sg, 0.0, 0.0]); nf -= (nf @ uf) * uf; nf /= np.linalg.norm(nf)
        vf = np.cross(nf, uf); Q = S + a2[:, None] * uf + b2[:, None] * vf + c2[:, None] * nf
        idx.append(m); dis.append((Q - P[m]) * w[m, None])
    return np.concatenate(idx), np.concatenate(dis).astype(np.float32)
