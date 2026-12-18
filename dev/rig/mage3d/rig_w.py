# Mage (Ethan's Hi3D wizard with a staff). GLB coords: x across (near side -x), y up (robe hem on y -0.5), z forward.
# The staff stands in the near hand, in front of the body. Bones: body (root), torso (the upper body), head (with the
# hood), the staff arm (shoulder; the sleeve and the hand), the staff with its orb (turns in the hand), the far arm, and the
# skirt (the lower robe, weighted more toward the hem, so it swings).
import numpy as np
GROUND = -0.5
STAFF_B, STAFF_H, STAFF_T = np.array([-0.203, -0.5, 0.172]), np.array([-0.276, 0.09, 0.177]), np.array([-0.32, 0.43, 0.15])
ORB = np.array([-0.315, 0.37, 0.16])
J = {'body': (0.0, -0.5, 0.0), 'torso': (0.0, -0.12, 0.02), 'head': (0.02, 0.24, 0.08),
     'sarm': (-0.2, 0.24, 0.06), 'staff': (-0.276, 0.09, 0.177), 'farm': (0.2, 0.24, 0.05), 'skirt': (0.0, -0.1, 0.02)}
J = {k: np.array(v, float) for k, v in J.items()}
ORDER = ['body', 'torso', 'head', 'sarm', 'staff', 'farm', 'skirt']
PARENT = {'body': None, 'torso': 'body', 'head': 'torso', 'sarm': 'torso', 'staff': 'sarm', 'farm': 'torso', 'skirt': 'body'}
BI = {k: i for i, k in enumerate(ORDER)}
HAND = {'sarm': STAFF_H, 'farm': np.array([0.2, -0.14, 0.17])}
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def seg(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t
def weights(P):
    x, y, z = P.T; n = len(P); Wt = np.zeros((n, len(ORDER)), np.float32)
    up = ss(-0.22, -0.02, y); sk = (1 - up) * ss(-0.12, -0.45, y)
    Wt[:, BI['body']] = (1 - up) * (1 - sk); Wt[:, BI['skirt']] = (1 - up) * sk; Wt[:, BI['torso']] = up
    head = ss(0.21, 0.29, y) * (1 - ss(0.16, 0.2, np.abs(x)))
    Wt *= (1 - head[:, None]); Wt[:, BI['head']] += head
    # the pole: its axis fitted to the wood below the hand (radius about 0.4-1 cm; the robe is close behind it)
    c, u = np.array([-0.236, -0.189, 0.169]), np.array([0.144, -0.989, 0.016]); u = u / np.linalg.norm(u)
    rp = np.linalg.norm(np.cross(P - c, u), axis=1); yp = y < STAFF_H[1] + 0.02
    d2, _ = seg(P, STAFF_H + np.array([0, 0.03, 0]), STAFF_T)
    staff = np.maximum((1 - ss(0.0115, 0.0135, rp)) * yp, 1 - ss(0.05, 0.065, d2))
    for k, s in (('sarm', -1), ('farm', 1)):
        S, Hn = J[k], HAND[k]; ab = Hn - S; t = np.clip(((P - S) @ ab) / (ab @ ab), 0, 1.5)
        reg = ss(0.15, 0.18, x * s) * ss(-0.22, -0.16, y) * (1 - ss(0.25, 0.29, y)) * ss(-0.02, 0.02, z)
        w = reg * ss(0.15, 0.65, t)
        if k == 'sarm': w = np.maximum(w, staff)
        Wt *= (1 - w[:, None]); Wt[:, BI[k]] += w
        if k == 'sarm':   # the staff (its own bone at the hand) inside the arm's share
            Wt[:, BI['staff']] = Wt[:, BI['sarm']] * staff; Wt[:, BI['sarm']] *= (1 - staff)
    o = np.argsort(-Wt, 1)[:, :2]; w2 = np.take_along_axis(Wt, o, 1); s_ = w2.sum(1, keepdims=True); s_[s_ == 0] = 1; w2 /= s_
    return o.astype(np.uint8), w2[:, 0].astype(np.float32)
def rot(axis, deg):
    a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def pose(R, root=(0, 0, 0), Rroot=None, pivot=(0, GROUND, 0)):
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
