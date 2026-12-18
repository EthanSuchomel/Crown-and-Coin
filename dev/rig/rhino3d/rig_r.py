# Rhino (Ethan's Hi3D "armored rhino" — a woolly rhino), GLB coords: x across (near side -x), y up (ground -0.256),
# z forward (horn tip +0.47, tail -0.50). Joints measured from slices of the model (2026-12-17); the model stands
# mid-stride (near legs back, far legs forward). Linear-blend skin with at most two bones per point, as the
# Palaeoloxodon: pillar legs solid from the foot to the belly with short knee/ankle blends and whole thighs going with
# the leg; the head (horns, ears) turns at the neck; a mid-back 'chest' joint can lift the front half; the tail swings.
import numpy as np
GROUND = -0.256
J = {
    'body': (0.0, 0.0, -0.05), 'chest': (0.0, 0.04, -0.05), 'head': (0.0, 0.02, 0.25), 'tail': (0.0, 0.06, -0.40),
    'nHup': (-0.095, -0.01, -0.28), 'nHlo': (-0.100, -0.14, -0.322), 'nHft': (-0.105, -0.215, -0.344),
    'fHup': (0.095, -0.01, -0.26), 'fHlo': (0.100, -0.15, -0.205), 'fHft': (0.105, -0.215, -0.178),
    'nFup': (-0.095, -0.02, 0.14), 'nFlo': (-0.100, -0.14, 0.134), 'nFft': (-0.105, -0.215, 0.149),
    'fFup': (0.095, -0.03, 0.17), 'fFlo': (0.100, -0.15, 0.182), 'fFft': (0.105, -0.215, 0.240),
}
J = {k: np.array(v, float) for k, v in J.items()}
PARENT = {'body': None, 'chest': 'body', 'head': 'chest', 'tail': 'body'}
for L in ('nH', 'fH', 'nF', 'fF'): PARENT.update({L + 'up': 'chest' if L[1] == 'F' else 'body', L + 'lo': L + 'up', L + 'ft': L + 'lo'})
ORDER = ['body', 'chest', 'head', 'tail'] + [L + p for L in ('nH', 'fH', 'nF', 'fF') for p in ('up', 'lo', 'ft')]
BI = {k: i for i, k in enumerate(ORDER)}
LEGS = ('nH', 'fH', 'nF', 'fF')
THIGH = {   # side-view ellipse of each thigh / upper front leg (z, y centre, radii) and where it fades into the body (y)
    'nH': (-0.31, -0.08, 0.085, 0.10, 0.0, 0.05), 'fH': (-0.23, -0.08, 0.085, 0.10, 0.0, 0.05),
    'nF': (0.14, -0.08, 0.08, 0.09, -0.02, 0.04), 'fF': (0.17, -0.08, 0.08, 0.09, -0.02, 0.04)}
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def seg_d(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - (a + t[:, None] * ab), axis=1), t
def weights(P, col=None):
    """returns (idx (n,2) uint8, w0 (n,) float32): point = w0 * bone idx[0] + (1 - w0) * bone idx[1]"""
    x, y, z = P.T; n = len(P); Wt = np.zeros((n, len(ORDER)), np.float32)
    head = ss(0.22, 0.29, z) * ss(-0.20, -0.165, y)            # the head and horns in front of the neck (not the front feet,
    # which the model has posed reaching forward under the chin)
    Wt[:, BI['body']] = 1 - head; Wt[:, BI['head']] = head
    ch = ss(-0.22, 0.06, z) * (1 - head); Wt[:, BI['chest']] = ch; Wt[:, BI['body']] -= ch
    tail = (1 - ss(0.045, 0.06, np.abs(x))) * ss(-0.39, -0.42, z) * (1 - ss(0.09, 0.11, y))
    Wt *= (1 - tail[:, None]); Wt[:, BI['tail']] += tail
    for L in LEGS:
        a, b_, c_ = J[L + 'up'], J[L + 'lo'], J[L + 'ft']; g = c_.copy(); g[1] = GROUND
        d1, t1 = seg_d(P, a, b_); d2, t2 = seg_d(P, b_, c_); d3, _ = seg_d(P, c_, g); d = np.minimum(np.minimum(d1, d2), d3)
        r = np.interp(y, [-0.256, -0.225, -0.19, -0.15, -0.12], [0.105, 0.095, 0.075, 0.065, 0.06])   # the toed feet are broad
        axz = np.where(d1 <= d2, a[2] + t1 * (b_[2] - a[2]), b_[2] + t2 * (c_[2] - b_[2]))   # the leg's line at this height
        if L[1] == 'H':   # the fur tufts on the back of the hind knee hang out behind the leg: they go with the leg
            r = r + 0.04 * ss(0.0, 0.02, axz - z) * ss(-0.215, -0.19, y) * (1 - ss(-0.09, -0.07, y))
        else:             # the fringe behind the front knee (hanging from the elbow) goes with the leg too
            r = r + 0.03 * ss(0.0, 0.02, axz - z) * ss(-0.20, -0.18, y) * (1 - ss(-0.12, -0.10, y))
        side = ss(0.0, 0.03, x * np.sign(a[0]))
        fade = np.full(len(P), 0.008)
        if L[1] == 'H':   # in front of the hind knee the belly fringe meets the leg: blend over ~5 cm so it gives with the leg
            fade = fade + 0.045 * ss(0.0, 0.02, z - axz) * ss(-0.19, -0.16, y) * (1 - ss(-0.08, -0.06, y))
        inleg = side * (1 - ss(r - 0.015, r + fade, d)) * (y < 0.02)
        share = inleg * (1 - ss(-0.13, -0.05, y))
        cz, cy, rz_, ry_, top0, top1 = THIGH[L]
        e = np.sqrt(((z - cz) / rz_) ** 2 + ((y - cy) / ry_) ** 2)
        th = (1 - ss(0.75, 1.15, e)) * (1 - ss(top0, top1, y)) * ss(0.02, 0.06, x * np.sign(a[0]))
        share = np.maximum(share, th * (1 - head))   # inside the leg itself the leg wins over the head (the far front leg is posed under the chin)
        kb = 0.014   # the front knees straighten a lot (the far one is posed reaching forward): wide blend
        wk = ss(b_[1] + kb, b_[1] - kb, y); wa = ss(c_[1] + 0.010, c_[1] - 0.010, y)
        wup = 1 - wk; wlo = wk * (1 - wa); wft = wa
        Wt *= (1 - share[:, None])
        for nm, w in (('up', wup), ('lo', wlo), ('ft', wft)): Wt[:, BI[L + nm]] += share * w
    o = np.argsort(-Wt, 1)[:, :2]; w2 = np.take_along_axis(Wt, o, 1); s = w2.sum(1, keepdims=True); s[s == 0] = 1; w2 /= s
    return o.astype(np.uint8), w2[:, 0].astype(np.float32)
def rx(a): a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def pose(R, root=(0, 0, 0)):
    W = {}; T = {}
    for k in ORDER:
        p = PARENT[k]; Rl = R.get(k, np.eye(3))
        if p is None: W[k] = Rl; T[k] = J[k] + np.array(root, float)
        else: W[k] = W[p] @ Rl; T[k] = T[p] + W[p] @ (J[k] - J[p])
    return W, T
def skin(P, idx, w0, W, T):
    Wm = np.stack([W[k] for k in ORDER]); Tm = np.stack([T[k] for k in ORDER]); Jm = np.stack([J[k] for k in ORDER])
    out = np.zeros_like(P)
    for slot, w in ((0, w0), (1, 1 - w0)):
        b = idx[:, slot]
        for k in np.unique(b):
            m = b == k; out[m] += w[m, None] * ((P[m] - Jm[k]) @ Wm[k].T + Tm[k])
    return out
