# Porcupine (Ethan's Hi3D "armored porcupine": a crested porcupine), GLB coords: x across (near side -x), y up (ground
# -0.375), z forward (nose +0.47, quill fan back to -0.50). Joints measured from slices of the model (2026-12-17); the
# model stands mid-stride (near hind back, near front forward; far hind forward, far front back). Short plantigrade legs.
# Bones: body; chest (mid-back, carries the front legs and the head); head (with its crest); quills (the whole fan on the
# back, pivoting low on the back so it can bristle up and flick); four legs (hip/shoulder, knee/elbow, ankle/wrist).
import numpy as np
GROUND = -0.375
J = {
    'body': (0.0, -0.19, 0.0), 'chest': (0.0, -0.17, 0.10), 'head': (0.0, -0.24, 0.33), 'quills': (0.0, -0.13, -0.02), 'tips': (0.0, -1.20, -0.55),
    'nHup': (-0.100, -0.225, -0.080), 'nHlo': (-0.110, -0.300, -0.105), 'nHft': (-0.115, -0.345, -0.110),
    'fHup': (0.100, -0.225, -0.060), 'fHlo': (0.110, -0.300, -0.050), 'fHft': (0.115, -0.345, -0.030),
    'nFup': (-0.085, -0.205, 0.220), 'nFlo': (-0.085, -0.290, 0.240), 'nFft': (-0.085, -0.345, 0.255),
    'fFup': (0.085, -0.205, 0.200), 'fFlo': (0.085, -0.290, 0.195), 'fFft': (0.090, -0.345, 0.195),
}
J = {k: np.array(v, float) for k, v in J.items()}
PARENT = {'body': None, 'chest': 'body', 'head': 'chest', 'quills': 'body', 'tips': 'quills'}
# tips: the outer part of each quill on the fan. Its pivot sits far below and behind, so a small turn shifts the tips forward (higher
# ones a little more): on the shot every quill tip jerks forward and the quills flex like a whip
for L in ('nH', 'fH', 'nF', 'fF'): PARENT.update({L + 'up': 'chest' if L[1] == 'F' else 'body', L + 'lo': L + 'up', L + 'ft': L + 'lo'})
ORDER = ['body', 'chest', 'head', 'quills', 'tips'] + [L + p for L in ('nH', 'fH', 'nF', 'fF') for p in ('up', 'lo', 'ft')]
BI = {k: i for i, k in enumerate(ORDER)}
LEGS = ('nH', 'fH', 'nF', 'fF')
THIGH = {   # side-view ellipse of each haunch / upper arm (z, y centre, radii) and where it fades into the body (y)
    'nH': (-0.09, -0.245, 0.06, 0.05, -0.22, -0.19), 'fH': (-0.06, -0.245, 0.06, 0.05, -0.22, -0.19),
    'nF': (0.225, -0.240, 0.05, 0.05, -0.22, -0.19), 'fF': (0.205, -0.240, 0.05, 0.05, -0.22, -0.19)}
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def seg_d(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - (a + t[:, None] * ab), axis=1), t
def core(P):   # the body core (an ellipsoid); outside it on the back and behind is the quill fan
    x, y, z = P.T; return np.sqrt((x / 0.20) ** 2 + ((y + 0.19) / 0.115) ** 2 + ((z - 0.06) / 0.27) ** 2)
def weights(P, col=None):
    """returns (idx (n,2) uint8, w0 (n,) float32): point = w0 * bone idx[0] + (1 - w0) * bone idx[1]"""
    x, y, z = P.T; n = len(P); Wt = np.zeros((n, len(ORDER)), np.float32)
    head = ss(0.29, 0.35, z) * ss(-0.355, -0.335, y)
    Wt[:, BI['body']] = 1 - head; Wt[:, BI['head']] = head
    ch = ss(-0.10, 0.20, z) * (1 - head); Wt[:, BI['chest']] = ch; Wt[:, BI['body']] -= ch
    low = np.maximum(ss(-0.31, -0.27, y), 1 - ss(-0.24, -0.19, z))   # not the belly; but behind the rump, low quills too
    q = ss(0.97, 1.30, core(P)) * (1 - head) * low   # the fan (incl. the low quills trailing behind the rump)
    qf = q * ss(0.04, 0.28, z)          # the shoulder quills, toward the neck, ride the chest: the fan's motion fades out
    q = q - qf
    tp = q * ss(1.15, 2.0, core(P))     # how far out along its quill a point is: the tips flex, the roots stay with the fan
    Wt *= (1 - (q + qf)[:, None]); Wt[:, BI['quills']] += q - tp; Wt[:, BI['tips']] += tp; Wt[:, BI['chest']] += qf
    def leg_d(L):
        a, b_, c_ = J[L + 'up'], J[L + 'lo'], J[L + 'ft']; g = c_.copy(); g[1] = GROUND
        d1, _ = seg_d(P, a, b_); d2, _ = seg_d(P, b_, c_); d3, _ = seg_d(P, c_, g)
        h0 = g + np.array([0, 0.012, -0.05]); t0 = g + np.array([0, 0.012, 0.11])   # the long paw, heel to toes
        P2 = P.copy(); P2[:, 0] = g[0] + 0.5 * (P[:, 0] - g[0]); d4, _ = seg_d(P2, h0, t0)   # the paw is broad: x counts half
        return np.minimum(np.minimum(np.minimum(d1, d2), d3), d4 + 0.02 * (y > -0.33)), d4
    DL = {L: leg_d(L) for L in LEGS}
    for L in LEGS:
        a, b_, c_ = J[L + 'up'], J[L + 'lo'], J[L + 'ft']
        d, d4 = DL[L]
        other = np.min(np.stack([DL[M][0] for M in LEGS if M != L]), 0)
        mine = ss(0.012, -0.012, d - other)          # a point near two legs (the far paws nearly touch) goes to the nearer
        r = np.interp(y, [-0.375, -0.35, -0.33, -0.30, -0.26], [0.090, 0.085, 0.060, 0.050, 0.045])   # long paws
        side = ss(0.0, 0.025, x * np.sign(a[0]))
        inleg = side * mine * (1 - ss(r - 0.012, r + 0.010, d)) * (y < -0.18)
        share = inleg * (1 - ss(-0.27, -0.215, y))
        cz, cy, rz_, ry_, top0, top1 = THIGH[L]
        e = np.sqrt(((z - cz) / rz_) ** 2 + ((y - cy) / ry_) ** 2)
        th = (1 - ss(0.75, 1.15, e)) * (1 - ss(top0, top1, y)) * ss(0.02, 0.05, x * np.sign(a[0]))
        share = np.maximum(share, th * (1 - head) * (1 - q))
        wk = ss(b_[1] + 0.012, b_[1] - 0.012, y); wa = ss(c_[1] + 0.008, c_[1] - 0.008, y)
        wa = np.maximum(wa, (1 - ss(0.04, 0.055, d4)) * ss(0.012, 0.03, z - c_[2]))   # the paw ahead of the ankle: all foot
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
