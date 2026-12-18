# Minotaur (Ethan's Hi3D minotaur with a war hammer). GLB coords: x across (near side -x), y up (hooves on y -0.5),
# z forward. A hunched biped on bent, hoofed legs (hip, knee forward, hock back, hoof); it holds the hammer across its
# body in both hands, the head on the far side. Bones: body (hips), chest (upper body), head, arms (both arms and the
# hammer as one: the hammer is held in two hands, so arms and hammer swing together about the shoulder line), and per
# leg: up (thigh, hip), lo (shin, knee), ft (hock and hoof).
import numpy as np
GROUND = -0.5
LEGJ = {'n': {'hip': (-0.22, -0.12, -0.14), 'knee': (-0.28, -0.29, -0.08), 'hock': (-0.34, -0.42, -0.28), 'hoof': (-0.34, -0.49, -0.21)},
        'f': {'hip': (0.00, -0.12, -0.10), 'knee': (0.01, -0.29, 0.02), 'hock': (0.01, -0.38, -0.11), 'hoof': (0.04, -0.49, -0.01)}}
ARMJ = {'n': {'sh': (-0.32, 0.17, -0.05), 'el': (-0.46, 0.03, -0.03), 'hand': (-0.32, -0.107, 0.072)},
        'f': {'sh': (0.13, 0.15, 0.0), 'el': (0.12, 0.0, 0.0), 'hand': (-0.025, -0.08, 0.14)}}
HANDLE = (np.array([-0.491, -0.168, 0.046]), np.array([0.257, -0.012, 0.194]))   # fitted to the grey of the shaft (radius about 3 cm)
J = {'body': (-0.10, -0.10, -0.10), 'chest': (-0.10, -0.02, -0.08), 'head': (-0.12, 0.22, 0.04), 'arms': (-0.11, 0.16, -0.045)}
for s in 'nf':
    J[s + 'up'] = LEGJ[s]['hip']; J[s + 'lo'] = LEGJ[s]['knee']; J[s + 'ft'] = LEGJ[s]['hock']
J = {k: np.array(v, float) for k, v in J.items()}
J['fua'] = ARMJ['f']['sh']; J['ffa'] = ARMJ['f']['el']; J['fhd'] = ARMJ['f']['hand']   # the far arm, so its hand can slide down the handle
J['grip'] = ARMJ['n']['hand']   # the hammer and the near fist turn at the near wrist
J = {k: np.array(v, float) for k, v in J.items()}
ORDER = ['body', 'chest', 'head', 'arms', 'nup', 'nlo', 'nft', 'fup', 'flo', 'fft', 'grip', 'fua', 'ffa', 'fhd']
ARMGROUP = ['arms', 'fua', 'ffa', 'fhd', 'grip']
PARENT = {'body': None, 'chest': 'body', 'head': 'chest', 'arms': 'chest', 'nup': 'body', 'nlo': 'nup', 'nft': 'nlo', 'fup': 'body', 'flo': 'fup', 'fft': 'flo', 'fua': 'arms', 'ffa': 'fua', 'fhd': 'grip', 'grip': 'arms'}
BI = {k: i for i, k in enumerate(ORDER)}
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def seg(P, a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t
def weights(P, col=None):
    if col is None: col = np.load('mino_col.npy').astype(int)
    grey = (col.max(1) - col.min(1)) < 28   # the hammer's iron and dark wood are grey; fur and cloth are not
    x, y, z = P.T; n = len(P); Wt = np.zeros((n, len(ORDER)), np.float32)
    up = ss(-0.12, 0.0, y); Wt[:, BI['body']] = 1 - up; Wt[:, BI['chest']] = up
    head = ss(0.20, 0.27, y) * (1 - ss(0.22, 0.28, np.abs(x + 0.12)))
    head = np.maximum(head, ss(0.09, 0.17, y) * ss(0.0, 0.07, z) * (1 - ss(0.12, 0.17, np.abs(x + 0.13))))   # the face and muzzle go with the head
    Wt *= (1 - head[:, None]); Wt[:, BI['head']] += head
    # arms + hammer
    c, d = HANDLE; L = np.linalg.norm(d - c); u = (d - c) / L; t = (P - c) @ u; r = np.linalg.norm(P - c - t[:, None] * u, axis=1)
    tf = ((np.array(ARMJ['f']['hand']) - c) @ u) + 0.09   # beyond the far fist nothing else is near the handle
    shaft = grey & (r < 0.034)                              # the shaft runs on under the fists: it stays with the hammer
    hammer = np.maximum((1 - ss(0.036, 0.042, r)) * (t > -0.03) * (t < L + 0.02) * np.maximum(grey, t > tf), ss(0.235, 0.26, x) * ss(-0.2, -0.18, y) * ss(0.08, 0.1, z))
    arm = np.zeros(n); far = {}
    for s in 'nf':
        A = {k: np.array(v, float) for k, v in ARMJ[s].items()}
        d1, t1 = seg(P, A['sh'], A['el']); d2, _ = seg(P, A['el'], A['hand']); dh = np.linalg.norm(P - A['hand'], axis=1)
        hand = (1 - ss(0.09, 0.095, dh)) * ss(A['hand'][2] - 0.065, A['hand'][2] - 0.06, z)   # the whole fist, but not the belly behind it
        fore = 1 - ss(0.075, 0.08, d2)   # hard edges: the hands are fused to the belly, so a soft blend only smears it
        upper = (1 - ss(0.09, 0.12, d1)) * ss(-0.35, 0.25, t1)   # the upper arm swings whole; the blend sits at the shoulder
        if s == 'n': arm = np.maximum(arm, np.maximum(fore, upper)); nhand = hand
        else:
            hand = hand * (1 - shaft); fore = fore * (1 - hand) * (1 - shaft)
            far = {'fhd': hand, 'ffa': fore, 'fua': upper * (1 - np.maximum(fore, hand))}
    grip = np.maximum(nhand, hammer) * (1 - head); arm = arm * (1 - grip) * (1 - head)
    for k in far: far[k] = far[k] * (1 - head) * (1 - hammer)
    Wt *= (1 - arm[:, None]); Wt[:, BI['arms']] += arm
    Wt *= (1 - grip[:, None]); Wt[:, BI['grip']] += grip
    arm = np.maximum(arm, grip)
    for k in ('fua', 'ffa', 'fhd'):
        w = far[k]; Wt *= (1 - w[:, None]); Wt[:, BI[k]] += w
    arm = np.maximum(arm, np.maximum(np.maximum(far['fua'], far['ffa']), far['fhd']))   # the legs keep clear of all of it
    # legs: nearest leg's three segments
    D = {}
    for s in 'nf':
        Lj = {k: np.array(v, float) for k, v in LEGJ[s].items()}
        d1, t1 = seg(P, Lj['hip'], Lj['knee']); d2, _ = seg(P, Lj['knee'], Lj['hock']); d3, _ = seg(P, Lj['hock'], Lj['hoof'])
        D[s] = (d1, t1, d2, d3)
    # each leg owns its side below the hips (near leg -x, far leg +x, a soft seam between them through the loincloth);
    # the thick thigh muscle all goes with the thigh, fading into the hips only over the top of the leg
    side = {'n': 1 - ss(-0.15, -0.07, x)}; side['f'] = 1 - side['n']
    thigh = ss(-0.06, -0.16, y)
    for s in 'nf':
        d1, t1, d2, d3 = D[s]
        k = np.argmin(np.stack([d1, d2, d3]), 0)
        wl = (k == 1) * (1 - ss(0.08, 0.11, d2)); wf = (k == 2) * (1 - ss(0.08, 0.11, d3))
        wu = thigh * (1 - np.maximum(wl, wf))
        mine = side[s] * (1 - arm)
        for nm, w in (('up', wu), ('lo', wl), ('ft', wf)):
            w = w * mine; Wt *= (1 - w[:, None]); Wt[:, BI[s + nm]] += w
    o = np.argsort(-Wt, 1)[:, :2]; w2 = np.take_along_axis(Wt, o, 1); s_ = w2.sum(1, keepdims=True); s_[s_ == 0] = 1; w2 /= s_
    return o.astype(np.uint8), w2[:, 0].astype(np.float32)
def rot(axis, deg):
    a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def rx(d): return rot((1, 0, 0), d)
def pose(R, root=(0, 0, 0), Rroot=None, pivot=(0, GROUND, 0), O=None):
    W = {}; T = {}; O = O or {}
    for k in ORDER:
        p = PARENT[k]; Rl = R.get(k, np.eye(3))
        if p is None: W[k] = Rl; T[k] = J[k] + np.array(root, float)
        else: W[k] = W[p] @ Rl; T[k] = T[p] + W[p] @ (J[k] - J[p] + O.get(k, 0))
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

def armw(idx, w0):
    """per point: weight on the arm bones (arms and the far arm) and its dominant bone"""
    g = np.isin(idx[:, 0], [BI[k] for k in ARMGROUP]) * w0 + np.isin(idx[:, 1], [BI[k] for k in ARMGROUP]) * (1 - w0)
    return g, np.where(w0 >= 0.5, idx[:, 0], idx[:, 1])
def torn(L, L0, I, wa, dom):
    """triangles to hide: badly stretched anywhere; and, where they join the fists, arms or shaft to anything else
    (fused in the model), even a little stretched"""
    wt = wa[I]; dm = dom[I]; arm = np.isin(dm, [BI[k] for k in ARMGROUP])
    mixed = ((dm[:, 0] != dm[:, 1]) | (dm[:, 1] != dm[:, 2])) & arm.any(1)
    bridge = ((wt.max(1) - wt.min(1)) > 0.5) | mixed; army = (wt.max(1) > 0.05) & ((wt.max(1) - wt.min(1)) > 0.1)
    return ((L > 1.8 * L0) & (L - L0 > 0.02)).any(1) | (bridge & ((L > 1.3 * L0) & (L - L0 > 0.008)).any(1)) | (army & ((L > 1.35 * L0) & (L - L0 > 0.006)).any(1))

def armw(idx, w0):
    """per point: weight on the arm bones (arms, grip and the far arm) and its dominant bone"""
    g = np.isin(idx[:, 0], [BI[k] for k in ARMGROUP]) * w0 + np.isin(idx[:, 1], [BI[k] for k in ARMGROUP]) * (1 - w0)
    return g, np.where(w0 >= 0.5, idx[:, 0], idx[:, 1])
def torn(L, L0, I, wa, dom):
    """triangles to hide: badly stretched anywhere; and, where the fists or hammer meet anything else (fused in the
    model), even a little stretched"""
    wt = wa[I]; dm = dom[I]; fist = np.isin(dm, [BI['grip'], BI['fhd']])
    mixed = ((dm[:, 0] != dm[:, 1]) | (dm[:, 1] != dm[:, 2])) & fist.any(1)
    bridge = ((wt.max(1) - wt.min(1)) > 0.5) | mixed; army = (wt.max(1) > 0.05) & ((wt.max(1) - wt.min(1)) > 0.1)
    return ((L > 1.8 * L0) & (L - L0 > 0.02)).any(1) | (bridge & ((L > 1.3 * L0) & (L - L0 > 0.008)).any(1)) | (army & ((L > 1.35 * L0) & (L - L0 > 0.006)).any(1))
