# Minion (Ethan's Hi3D penguin chick). GLB coords: x across (near side -x), y up (feet on y -0.5), z forward (beak +z).
# Bones: body (root), head (neck), the two flippers (shoulder pivots; the weight grows toward the tip so the flipper
# bends away from the body without tearing), the two feet (merged into the base: the front of the base on each side).
import numpy as np
GROUND = -0.5
J = {'body': (0.0, -0.5, 0.02), 'head': (0.0, 0.04, 0.05),
     'nfl': (-0.27, -0.02, 0.14), 'ffl': (0.27, -0.02, 0.14),
     'nft': (-0.14, -0.47, 0.06), 'fft': (0.14, -0.47, 0.06)}
J = {k: np.array(v, float) for k, v in J.items()}
ORDER = ['body', 'head', 'nfl', 'ffl', 'nft', 'fft']
PARENT = {'body': None, 'head': 'body', 'nfl': 'body', 'ffl': 'body', 'nft': 'body', 'fft': 'body'}
BI = {k: i for i, k in enumerate(ORDER)}
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def weights(P):
    x, y, z = P.T; n = len(P); Wt = np.zeros((n, len(ORDER)), np.float32)
    head = ss(0.0, 0.11, y)
    Wt[:, BI['body']] = 1 - head; Wt[:, BI['head']] = head
    for s, k in ((-1, 'nfl'), (1, 'ffl')):
        fl = ss(0.26, 0.30, x * s) * ss(0.0, -0.20, y) * ss(-0.40, -0.34, y) * ss(0.03, 0.07, z) * (1 - ss(0.28, 0.31, z))
        Wt *= (1 - fl[:, None]); Wt[:, BI[k]] += fl
    for s, k in ((-1, 'nft'), (1, 'fft')):
        ft = ss(-0.40, -0.445, y) * ss(0.02, 0.08, z) * ss(0.02, 0.06, x * s)
        Wt *= (1 - ft[:, None]); Wt[:, BI[k]] += ft
    o = np.argsort(-Wt, 1)[:, :2]; w2 = np.take_along_axis(Wt, o, 1); s_ = w2.sum(1, keepdims=True); s_[s_ == 0] = 1; w2 /= s_
    return o.astype(np.uint8), w2[:, 0].astype(np.float32)
def rot(axis, deg):
    a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def pose(R, root=(0, 0, 0), Rroot=None, pivot=None):
    """Rroot turns the whole penguin about the point `pivot` (a planted foot's edge)"""
    W = {}; T = {}
    for k in ORDER:
        p = PARENT[k]; Rl = R.get(k, np.eye(3))
        if p is None: W[k] = Rl; T[k] = J[k] + np.array(root, float)
        else: W[k] = W[p] @ Rl; T[k] = T[p] + W[p] @ (J[k] - J[p])
    if Rroot is not None:
        pv = np.array(pivot, float)
        for k in ORDER: W[k] = Rroot @ W[k]; T[k] = pv + Rroot @ (T[k] - pv)
    return W, T
def skin(P, idx, w0, W, T):
    Wm = np.stack([W[k] for k in ORDER]); Tm = np.stack([T[k] for k in ORDER]); Jm = np.stack([J[k] for k in ORDER])
    out = np.zeros_like(P)
    for slot, w in ((0, w0), (1, 1 - w0)):
        b = idx[:, slot]
        for k in np.unique(b):
            m = b == k; out[m] += w[m, None] * ((P[m] - Jm[k]) @ Wm[k].T + Tm[k])
    return out
