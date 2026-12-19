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
SKIN_X0 = 0.05
HANDF = 0.0    # where the wing bends in flight, along shoulder -> tip: 0 = right where the wing meets the body (Ethan, v4)
J = {'body': (0.0, -0.12, 0.02), 'chest': (0.0, -0.06, 0.16), 'head': (0.0, 0.02, 0.29), 'tail': (0.0, -0.2, -0.17), 'tail2': (0.0, -0.22, -0.3)}
for s in 'nf':
    S = np.array(WINGJ[s]['sh']); T_ = np.array(WINGJ[s]['tip']); J[s + 'wa'] = tuple(S); J[s + 'wh'] = tuple(S + HANDF * (T_ - S))
# where the wing bends in flight: the pivot Ethan marked in Blender (2026-12-18), at the front base of the wing where it
# meets the body. The wing's own frame (span, plane, fold) still measures from the modelled shoulder SH.
SH = {s: np.array(WINGJ[s]['sh'], float) for s in 'nf'}
PIVOT = {'n': (-0.086, -0.07, 0.27), 'f': (0.086, -0.07, 0.30)}
for s in 'nf': J[s + 'wa'] = PIVOT[s]; J[s + 'wh'] = PIVOT[s]
# the hinge runs along the line where the wing joins the body: from the marked point back to the wing's trailing root on
# the flank, so the whole join stays put while the wing swings (mostly about the body's fore-aft line)
HINGE = {}
for s, sg in (('n', -1), ('f', 1)):
    a = np.array(PIVOT[s]); b = np.array((0.155 * sg, -0.05, 0.04)); h = a - b; HINGE[s] = h / np.linalg.norm(h)
for l in LEGJ:
    J[l + '1'] = LEGJ[l]['a']; J[l + '2'] = LEGJ[l]['b']; J[l + '3'] = LEGJ[l]['c']
J = {k: np.array(v, float) for k, v in J.items()}
# each wing's plane: u along the span (shoulder -> tip), n out of the wing's upper face (outward), v = n x u across it
WU, WN, WV = {}, {}, {}
for s, n_ in (('n', (-0.941, -0.114, 0.319)), ('f', (0.956, -0.294, 0.004))):   # (PCA of the wing points)
    u = np.array(WINGJ[s]['tip']) - SH[s]; u /= np.linalg.norm(u); n_ = np.array(n_); n_ = n_ - (n_ @ u) * u; n_ /= np.linalg.norm(n_)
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
        S = SH[s]; T_ = np.array(WINGJ[s]['tip']); d = T_ - S; L = np.linalg.norm(d); u = d / L
        t = ((P - S) @ u) / L
        # the wing is whole mesh pieces (each feather is its own piece): a piece flaps with the wing if most of it lies in the
        # wing's region, and then all of it does; any other piece (the ruff, the neck, the back) stays with the body
        lab = np.load('grif_comp.npy'); cnt = np.bincount(lab); wr = wing_w(P, s)
        wing = ((np.bincount(lab, weights=wr, minlength=len(cnt)) / np.maximum(cnt, 1)) >= 0.5).astype(float)[lab]
        # the wing area Ethan painted in Blender (wing_paint.npz), when there is one: exactly that flaps
        import os
        if os.path.exists('wing_paint.npz'): wing = (np.load('wing_paint.npz')['near' if s == 'n' else 'far'] >= 0.5).astype(float)
        put(s + 'wa', wing); put(s + 'wh', wing * (ss(HANDF - 0.04, HANDF + 0.04, t) if HANDF > 0 else 1.0))   # a narrow band, so it bends at one line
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
FAR_DROP = 0.035
FOLD_GATE = 0.05
LAYC = 0.015
FOLD_LEN = 1.0   # u = r / (the wing's reach * this)
def fold_morph(P):
    """the folded wings, as a change of the rest shape (a morph), laid 1:1 where the drawn Griffin's folded wing lies
    (fold_target.py -> fold_grid.npz: the drawn wing's outline on the body's near side). Each wing point goes by how far
    out it is (shoulder -> tip of the fold) and where it is across the fan at that reach (leading edge -> top of the fold,
    trailing edge -> bottom), so the coverts sit at the front, the primaries close to a point at the back, and the upper
    face stays outward. The far wing is the near one mirrored. Returns the points it moves and how far."""
    from scipy import ndimage
    FG = np.load('fold_grid.npz'); G, OUT = FG['G'], FG['out']; NU, NT = G.shape[:2]
    idx, dis = [], []
    for s in 'nf':
        sg = -1 if s == 'n' else 1; w = wing_w(P, s); m = np.nonzero(w > 0.001)[0]; S = SH[s]; d = P[m] - S
        a, b, c = d @ WU[s], d @ WV[s], d @ WN[s]; r = np.hypot(a, b); ph = np.arctan2(b, a)
        core = w[m] > 0.5
        # the fan angle is measured from the emptiest direction, so no feather straddles the wrap-around
        hist, _ = np.histogram(ph[core], 72, (-np.pi, np.pi)); hist = ndimage.uniform_filter1d(hist.astype(float), 5, mode='wrap')
        cut = -np.pi + (np.argmin(hist) + 0.5) * 2 * np.pi / 72; ph = np.mod(ph - cut, 2 * np.pi)
        Rr = np.percentile(r[core], 98) * FOLD_LEN; u = np.clip(r / Rr, 0, 1)
        # across the fan: at each reach, from the leading edge (t 0) to the trailing edge (t 1)
        bands = np.linspace(0, Rr, 25); lo = np.zeros(24); hi = np.zeros(24)
        for k in range(24):
            q = core & (r >= bands[k]) & (r < bands[k + 1]) if k < 23 else core & (r >= bands[k])
            lo[k], hi[k] = (np.percentile(ph[q], [1, 99]) if q.sum() > 50 else (np.nan, np.nan))
        ok = ~np.isnan(lo); kk = np.arange(24); lo = np.interp(kk, kk[ok], lo[ok]); hi = np.interp(kk, kk[ok], hi[ok])
        lo = ndimage.uniform_filter1d(lo, 3, mode='nearest'); hi = ndimage.uniform_filter1d(hi, 3, mode='nearest')
        rc = (bands[:-1] + bands[1:]) / 2; L = np.interp(r, rc, lo); H = np.interp(r, rc, hi)
        t = np.clip((ph - L) / np.maximum(H - L, 1e-3), -0.03, 1.03)
        # the wing's own thickness (each feather over the next), less its overall curve
        # (the local middle of the wing's thickness, from a smoothed map over the wing's plane)
        CB = 0.01; ia = np.floor((a - a.min()) / CB).astype(int); ib = np.floor((b - b.min()) / CB).astype(int)
        sm = np.zeros((ia.max() + 1, ib.max() + 1)); cn = np.zeros_like(sm); np.add.at(sm, (ia, ib), c); np.add.at(cn, (ia, ib), 1)
        sm = ndimage.gaussian_filter(sm, 2.5); cn = ndimage.gaussian_filter(cn, 2.5); mid = sm / np.maximum(cn, 1e-9)
        cm = ndimage.map_coordinates(mid, [(a - a.min()) / CB - 0.5, (b - b.min()) / CB - 0.5], order=1, mode='nearest')
        lay = np.clip(c - cm, -LAYC, LAYC)
        t = 0.5 + (t - 0.5) * (0.3 + 0.7 * ss(0.0, 0.3, u))   # the wing's root is gathered in, so the front of the fold is rounded, not stretched
        gi = u * (NU - 1); gj = np.clip(t, 0, 1) * (NT - 1)
        Q = np.stack([ndimage.map_coordinates(G[..., k], [gi, gj], order=1, mode='nearest') for k in range(3)], 1)
        o = OUT.copy()
        if s == 'f': Q[:, 0] *= -1; o[0] *= -1; Q[:, 1] -= FAR_DROP   # (the far one a little lower, so it does not show over the back)
        tuck = ss(0.06, 0.09, b) * (1 - ss(0.15, 0.22, a))   # the inner trailing feathers' tips tuck under the coverts
        Q = Q + (0.014 + 0.7 * (lay[:, None] + LAYC) - 0.03 * tuck[:, None]) * o
        z_, y_ = P[m, 2], P[m, 1]
        wm = ss(0.0, FOLD_GATE, w[m]) * (1 - ss(0.22, 0.27, z_) * (1 - ss(-0.02, 0.03, y_)))   # not the neck ruff beside the wing root   # the wing's root feathers (part-weighted to the wing for flight) fold fully too
        idx.append(m); dis.append((Q - P[m]) * wm[:, None])
        # the wing's base stands up above the back at the shoulder; with the wing folded it settles down onto the back
        x_, y_, z_ = P[:, 0] * sg, P[:, 1], P[:, 2]
        g = ss(0.045, 0.07, x_) * ss(0.11, 0.14, z_) * (1 - ss(0.24, 0.28, z_)) * ss(-0.05, -0.04, y_)
        wmf = np.zeros(len(P)); wmf[m] = wm; g = g * (1 - wmf); k = np.nonzero(g > 0.001)[0]
        dd = np.zeros((len(k), 3)); dd[:, 1] = -0.75 * (y_[k] + 0.05) * g[k]
        idx.append(k); dis.append(dd)
    full = np.zeros((len(P), 3)); np.add.at(full, np.concatenate(idx), np.concatenate(dis))   # (one entry per point)
    k = np.nonzero(np.abs(full).sum(1) > 0)[0]; return k, full[k].astype(np.float32)

# ---- the folded wing by Ethan's joints (marked in Blender 2026-12-18): each wing folds at its shoulder (FOLD 1) and at
# its wrist on the leading edge (FOLD 2), like a bird's. The arm (shoulder to wrist, with the coverts and secondaries)
# turns down and forward from the shoulder so its feathers trail back along the side; the hand (the primaries) folds back
# from the wrist along the lower side towards the tail, its feather fan closed. The upper (dorsal) face ends up outward.
FOLD1 = {'n': (-0.061, -0.070, 0.263), 'f': (0.121, -0.064, 0.276)}
WRIST = {'n': (-0.143, 0.120, 0.237), 'f': (0.202, 0.137, 0.280)}
JF = dict(s=0.8782, arm_rot=11.096, hand_rot=-15.68, K=0.4285, out=0.014, arm_out=0.010, dy=0.0113, dz=0.0006, hand_s=0.8761)   # fitted to Ethan's dots (fit_fold.py)
def _side_depth(P):
    """near-side body surface depth over the side plane: x(z, y) of the body's nearest side, smoothed"""
    from scipy import ndimage
    m = (wing_w(P, 'n') < 0.02) & (wing_w(P, 'f') < 0.02) & (P[:, 0] < 0.0) & (P[:, 1] > -0.30) & (P[:, 1] < 0.06)
    B = 0.005; zz = np.arange(-0.45, 0.50, B); yy = np.arange(-0.32, 0.08, B); D = np.full((len(yy), len(zz)), np.nan)
    iz = ((P[m, 2] - zz[0]) / B).astype(int); iy = ((P[m, 1] - yy[0]) / B).astype(int); x = P[m, 0]
    ok = (iz >= 0) & (iz < len(zz)) & (iy >= 0) & (iy < len(yy))
    np.fmin.at(D, (iy[ok], iz[ok]), x[ok]) if False else None
    for a, b, v in zip(iy[ok], iz[ok], x[ok]):
        if not v >= D[a, b]: D[a, b] = v
    known = ~np.isnan(D); _, (ia, ib) = ndimage.distance_transform_edt(~known, return_indices=True); D = D[ia, ib]
    D = ndimage.gaussian_filter(ndimage.median_filter(D, 7), 3)
    return lambda z, y: ndimage.map_coordinates(D, [(y - yy[0]) / B, (z - zz[0]) / B], order=1, mode='nearest')
def fold_morph_joints(P):
    D = _side_depth(P); lab = np.load('grif_comp.npy'); cnt = np.bincount(lab); idx, dis = [], []
    def r2(v, deg): t = np.radians(deg); c, s_ = np.cos(t), np.sin(t); return np.stack([c * v[..., 0] - s_ * v[..., 1], s_ * v[..., 0] + c * v[..., 1]], -1)
    def ang(v): return np.degrees(np.arctan2(v[1], v[0]))
    for s in 'nf':
        sg = -1 if s == 'n' else 1; w = wing_w(P, s); S = SH[s]
        # a wing point belongs to the fold if its mesh piece is a wing piece (as for the flap)
        piece = (np.bincount(lab, weights=w, minlength=len(cnt)) / np.maximum(cnt, 1)) >= 0.5
        m = np.nonzero(piece[lab])[0]; d = P[m] - S; a, b, c = d @ WU[s], d @ WV[s], d @ WN[s]
        # q: the wing's plane seen from its upper (inner, dorsal) face: q = (-a, b), so laid on the side it reads right way round
        q = np.stack([-a, b], 1)
        f1 = np.array([-(np.array(FOLD1[s]) - S) @ WU[s], (np.array(FOLD1[s]) - S) @ WV[s]])
        wr = np.array([-(np.array(WRIST[s]) - S) @ WU[s], (np.array(WRIST[s]) - S) @ WV[s]])
        tip = np.array([-(np.array(WINGJ[s]['tip']) - S) @ WU[s], (np.array(WINGJ[s]['tip']) - S) @ WV[s]])
        # hand = the pieces beyond the wrist (across the line through the wrist, square to the arm)
        armd = wr - f1; na = armd / np.linalg.norm(armd)
        beyond = (q - wr) @ na
        hp = (np.bincount(lab[m], weights=beyond, minlength=len(cnt)) / np.maximum(np.bincount(lab[m], minlength=len(cnt)), 1)) > 0
        hand = hp[lab[m]]
        # laid on the side plane (z, y): seen from its upper face the open wing already reads as a folded one (shoulder at
        # the front, leading edge below, the primaries trailing back), so the arm keeps its place about the shoulder (turned
        # by arm_rot), and the hand closes its feather fan about the wrist (turned by hand_rot); all scaled by s
        F1t = np.array([FOLD1['n'][2] + JF.get('dz', 0.0), FOLD1['n'][1] + JF['dy']]); sc_ = JF['s']
        out = np.zeros((len(m), 2)); lay = np.zeros(len(m))
        A = ~hand; out[A] = F1t + sc_ * r2(q[A] - f1, JF['arm_rot']); lay[A] = JF['arm_out']
        Wt = F1t + sc_ * r2((wr - f1)[None], JF['arm_rot'])[0]
        H = hand; hd = tip - wr; v = q[H] - wr; rr = np.hypot(v[:, 0], v[:, 1]); h0 = np.arctan2(hd[1], hd[0])
        ph = (np.arctan2(v[:, 1], v[:, 0]) - h0 + np.pi) % (2 * np.pi) - np.pi
        BW = 0.11; ctr = (np.floor(ph / BW) + 0.5) * BW; ph2 = ph + (JF['K'] - 1) * ctr
        th = h0 + np.radians(JF['arm_rot'] + JF['hand_rot']) + ph2
        out[H] = Wt + sc_ * JF.get('hand_s', 1.0) * rr[:, None] * np.stack([np.cos(th), np.sin(th)], 1)
        lay[H] = 0.004 * np.abs(ctr) / BW
        # onto the side of the body: x from the body's surface there, out by a little, the arm over the hand,
        # each point keeping its own small offset through the wing's thickness (the upper face outward)
        z, y = out[:, 0], out[:, 1]
        x = D(z, y) - JF['out'] - lay + 0.6 * np.clip(-(c - np.median(c)), -0.01, 0.01) * 0  # (thickness kept below)
        x = x - 0.5 * np.clip(-(c - np.median(c)), -0.012, 0.012)
        Q = np.stack([x, y, z], 1)
        if s == 'f': Q[:, 0] *= -1; Q[:, 1] -= FAR_DROP
        idx.append(m); dis.append(Q - P[m])
    full = np.zeros((len(P), 3)); np.add.at(full, np.concatenate(idx), np.concatenate(dis))
    k = np.nonzero(np.abs(full).sum(1) > 0)[0]; return k, full[k].astype(np.float32)
FOLD_MODE = 'joints'
_fold_traced = fold_morph
def fold_morph(P): return fold_morph_joints(P) if FOLD_MODE == 'joints' else _fold_traced(P)
