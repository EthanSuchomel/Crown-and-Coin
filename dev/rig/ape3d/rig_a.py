# Gorilla (Ethan's Hi3D "armored gorilla"), GLB coords: x across (near side -x), y up (ground -0.417), z forward (face
# +0.43, raised far fist +0.5, near heel -0.5). A knuckle-walker posed mid-stride: near arm planted on its knuckles, far
# arm swinging forward with the fist off the ground, near leg back, far leg under the body. Joints measured from slices
# and side views (2026-12-17). Long straight arms (planted on the fists), short bent legs with long feet.
# Bones: body (hips/rump); chest (mid-back: carries the arms and the head); head; four limbs (hip/shoulder, knee/elbow,
# ankle/wrist; the 'ft' bone is the foot or the fist).
import numpy as np
GROUND = -0.417
J = {
    'body': (0.0, -0.03, -0.17), 'chest': (0.0, 0.08, -0.02), 'head': (0.0, 0.17, 0.20),
    'nHup': (-0.160, -0.030, -0.220), 'nHlo': (-0.230, -0.200, -0.310), 'nHft': (-0.250, -0.330, -0.400),
    'fHup': (0.170, -0.020, -0.190), 'fHlo': (0.220, -0.170, -0.150), 'fHft': (0.230, -0.320, -0.090),
    'nFsh': (-0.200, 0.150, 0.060), 'fFsh': (0.200, 0.140, 0.070),   # shoulder (takes part of a big arm lift)
    'nFup': (-0.260, 0.160, 0.080), 'nFlo': (-0.310, -0.080, 0.030), 'nFft': (-0.270, -0.280, 0.130),
    'fFup': (0.260, 0.140, 0.100), 'fFlo': (0.330, -0.100, 0.220), 'fFft': (0.290, -0.220, 0.380),
}
J = {k: np.array(v, float) for k, v in J.items()}
PARENT = {'body': None, 'chest': 'body', 'head': 'chest', 'nFsh': 'chest', 'fFsh': 'chest'}
for L in ('nH', 'fH', 'nF', 'fF'): PARENT.update({L + 'up': L + 'sh' if L[1] == 'F' else 'body', L + 'lo': L + 'up', L + 'ft': L + 'lo'})
ORDER = ['body', 'chest', 'head', 'nFsh', 'fFsh'] + [L + p for L in ('nH', 'fH', 'nF', 'fF') for p in ('up', 'lo', 'ft')]
BI = {k: i for i, k in enumerate(ORDER)}
LEGS = ('nH', 'fH', 'nF', 'fF')
# each limb's radius along its upper part, lower part and foot/fist; where the hand/foot reaches (from the ankle/wrist)
RAD = {'H': (0.11, 0.10, 0.105), 'F': (0.13, 0.125, 0.11)}
FOOT = {'nH': ((0, -0.03, -0.10), (0, -0.045, 0.18)), 'fH': ((0, -0.03, -0.07), (0, -0.045, 0.23)),
        'nF': ((0, -0.03, -0.04), (0, -0.09, 0.05)), 'fF': ((0, -0.03, 0.02), (0, -0.05, 0.11))}
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def seg_d(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - (a + t[:, None] * ab), axis=1), t
def weights(P, col=None):
    """returns (idx (n,2) uint8, w0 (n,) float32): point = w0 * bone idx[0] + (1 - w0) * bone idx[1]"""
    x, y, z = P.T; n = len(P); Wt = np.zeros((n, len(ORDER)), np.float32)
    head = ss(0.19, 0.25, z) * ss(-0.03, 0.03, y) * (1 - ss(0.16, 0.20, np.abs(x)))
    Wt[:, BI['body']] = 1 - head; Wt[:, BI['head']] = head
    ch = ss(-0.15, 0.08, z) * (1 - head); Wt[:, BI['chest']] = ch; Wt[:, BI['body']] -= ch
    for L in ('nF', 'fF'):   # the shoulder: deltoid and the armour over it, rolling with a raised arm
        sgn = np.sign(J[L + 'up'][0]); dsh = np.linalg.norm(P - J[L + 'up'], axis=1)
        sz = (1 - ss(0.16, 0.30, dsh)) * ss(0.04, 0.12, x * sgn) * (1 - head)
        Wt *= (1 - sz[:, None]); Wt[:, BI[L + 'sh']] += sz
    DL = {}
    for L in LEGS:
        a, b_, c_ = J[L + 'up'], J[L + 'lo'], J[L + 'ft']
        f0, f1 = c_ + np.array(FOOT[L][0]), c_ + np.array(FOOT[L][1])
        P2 = P.copy(); P2[:, 0] = f0[0] + 0.5 * (P[:, 0] - f0[0])   # feet and fists are broad: across counts half
        d1, t1 = seg_d(P, a, b_); d2, t2 = seg_d(P, b_, c_); d3, t3 = seg_d(P2, f0, f1)
        if L[1] == 'H': d3 = d3 + 0.3 * ss(-0.31, -0.27, y)   # a foot is down at the ground (its toes reached up into the
        # hair hanging under the far elbow)
        l1, l2 = np.linalg.norm(b_ - a), np.linalg.norm(c_ - b_)
        k = np.argmin(np.stack([d1, d2, d3]), 0); d = np.min(np.stack([d1, d2, d3]), 0)
        s = np.where(k == 0, t1 * l1, np.where(k == 1, l1 + t2 * l2, l1 + l2 + 0.05))   # where along the limb
        r = np.where(k == 0, RAD[L[1]][0], np.where(k == 1, RAD[L[1]][1], RAD[L[1]][2])) - (0.015 * (k == 1) if L == 'fF' else 0)
        if L == 'nF':     # the long hair hanging off the back of the forearm goes with the arm (the far arm is posed
            # reaching forward: behind its forearm is the belly, not hair)
            axz = b_[2] + t2 * (c_[2] - b_[2]); r = r + 0.05 * (k == 1) * ss(0.0, 0.03, axz - z)
        DL[L] = (d, s, r, l1, l2, t1)
    for L in LEGS:
        d, s, r, l1, l2, t1 = DL[L]; a = J[L + 'up']
        other = np.min(np.stack([DL[M][0] for M in LEGS if M != L]), 0)
        mine = ss(0.012, -0.012, d - other)
        side = ss(0.02, 0.07, x * np.sign(a[0]))
        root = ss(0.05, 0.35, s / l1) if L[1] == 'H' else ss(0.0, 0.25, s / l1)   # the top of the thigh / upper arm fades into the body
        e0, e1 = {'fF': (0.035, 0.06), 'nF': (0.012, 0.012), 'nH': (0.03, 0.07), 'fH': (0.03, 0.07)}[L]
        # soft edges where the limb moves far from its pose (the far arm) and where body hair hangs between the legs
        share = side * mine * (1 - ss(r - e0, r + e1, d)) * root * (1 - head)
        if L[1] == 'F':   # outside the torso's width, beside the arm and below the shoulder, it is all arm (the thick elbow fur)
            out = ss(0.29, 0.33, x * np.sign(a[0])) * (1 - ss(0.16, 0.22, d)) * (1 - ss(0.0, 0.08, y)) * mine
            share = np.maximum(share, out)
        wk = ss(l1 - 0.025, l1 + 0.025, s); wa = ss(l1 + l2 - 0.02, l1 + l2 + 0.02, s)
        wup = 1 - wk; wlo = wk * (1 - wa); wft = wa
        Wt *= (1 - share[:, None])
        for nm, w in (('up', wup), ('lo', wlo), ('ft', wft)): Wt[:, BI[L + nm]] += share * w
    o = np.argsort(-Wt, 1)[:, :2]; w2 = np.take_along_axis(Wt, o, 1); s_ = w2.sum(1, keepdims=True); s_[s_ == 0] = 1; w2 /= s_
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
