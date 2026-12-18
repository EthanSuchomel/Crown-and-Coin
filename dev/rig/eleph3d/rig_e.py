# Palaeoloxodon (Ethan's Hi3D "armored battle mammoth"), GLB coords: x across (near side -x), y up (ground -0.357),
# z forward (tusk tips +0.5). Joints measured from slices of the model (2026-12-17). Linear-blend skin with at most two
# bones per point: each leg is solid from foot to the bottom of the body and turns at its knee/ankle with a short blend
# (pillar legs), its top fading into the body under the armour skirt; the head (with tusks, horn, ears) turns at the
# neck; the trunk bends in TN = 8 short pieces with overlapping blends, so a curl is a smooth arc (Ethan: the War Trumpet
# trunk looked blocky with three pieces); the tail swings at the rump.
import numpy as np
GROUND = -0.357
J = {   # pivots
    'body': (0.0, 0.0, -0.10), 'chest': (0.0, 0.05, -0.10), 'head': (0.0, 0.10, 0.17), 'tail': (0.0, 0.03, -0.44),
    'tuskN': (-0.095, -0.06, 0.295), 'tuskF': (0.093, -0.06, 0.295),   # where each tusk leaves its cuff
    'nHup': (-0.070, 0.0, -0.27), 'nHlo': (-0.108, -0.175, -0.307), 'nHft': (-0.125, -0.300, -0.330),
    'fHup': (0.070, 0.0, -0.28), 'fHlo': (0.107, -0.175, -0.297), 'fHft': (0.119, -0.300, -0.285),
    'nFup': (-0.088, 0.03, 0.05), 'nFlo': (-0.104, -0.175, 0.062), 'nFft': (-0.118, -0.300, 0.071),
    'fFup': (0.087, 0.03, 0.05), 'fFlo': (0.108, -0.175, 0.063), 'fFft': (0.118, -0.300, 0.067),
}
# trunk pivots: TN joints evenly down the hanging trunk from its base (y -0.045), on its measured centreline
TN, T_Y0, T_SP = 8, -0.045, 0.034
_cy = [-0.335, -0.305, -0.275, -0.245, -0.215, -0.185, -0.155, -0.125, -0.095, -0.065, -0.035]
_cz = [0.337, 0.331, 0.309, 0.301, 0.304, 0.309, 0.312, 0.317, 0.319, 0.325, 0.321]
TRUNK = ['trunk%d' % (i + 1) for i in range(TN)]
for i, k in enumerate(TRUNK):
    _y = T_Y0 - i * T_SP; J[k] = (0.0, _y, float(np.interp(_y, _cy, _cz)))
J = {k: np.array(v, float) for k, v in J.items()}
PARENT = {'body': None, 'chest': 'body', 'head': 'chest', 'tail': 'body', 'tuskN': 'head', 'tuskF': 'head'}   # chest: the front half of the body (bends the back)
for i, k in enumerate(TRUNK): PARENT[k] = 'head' if i == 0 else TRUNK[i - 1]
for L in ('nH', 'fH', 'nF', 'fF'): PARENT.update({L + 'up': 'chest' if L[1] == 'F' else 'body', L + 'lo': L + 'up', L + 'ft': L + 'lo'})
ORDER = ['body', 'chest', 'head', 'tuskN', 'tuskF'] + TRUNK + ['tail'] + [L + p for L in ('nH', 'fH', 'nF', 'fF') for p in ('up', 'lo', 'ft')]
BI = {k: i for i, k in enumerate(ORDER)}
LEGS = ('nH', 'fH', 'nF', 'fF')
THIGH = {   # side-view ellipse of each thigh / upper front leg (z, y centre, radii) and where it fades into the body (y)
    'nH': (-0.315, -0.06, 0.125, 0.13, 0.02, 0.08), 'fH': (-0.305, -0.06, 0.125, 0.13, 0.02, 0.08),
    'nF': (0.068, -0.07, 0.085, 0.11, 0.0, 0.06), 'fF': (0.065, -0.07, 0.085, 0.11, 0.0, 0.06)}
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def seg_d(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - (a + t[:, None] * ab), axis=1), t
def weights(P, col):
    """returns (idx (n,2) uint8, w0 (n,) float32): point = w0 * bone idx[0] + (1 - w0) * bone idx[1]"""
    x, y, z = P.T; n = len(P); Wt = np.zeros((n, len(ORDER)), np.float32)
    tusk = (col.sum(1) > 600) & (z > 0.15) & (y < 0) & (np.abs(x) > 0.035)   # (the trunk's pale tip is not tusk)
    # head: everything in front of the neck (blend z 0.15..0.19), but not the front legs
    head = ss(0.15, 0.19, z)
    Wt[:, BI['body']] = 1 - head; Wt[:, BI['head']] = head
    # chest: the front half of the body, blending in over the middle of the back (z -0.24 .. 0.02), so turning it bends
    # the spine smoothly (Ethan: the back looked curved and the head low next to the drawn one)
    ch = ss(-0.24, 0.02, z) * (1 - head); Wt[:, BI['chest']] = ch; Wt[:, BI['body']] -= ch
    # tusks (Ethan: "lengthen the tusks so they reach a little closer to the ground"): everything below the tusk cuffs,
    # outside the trunk, by position (the texture's dark outline strokes defeat a colour mask); blends in over the 4 cm
    # below the cuffs so scaling them up from there never tears at the cuff
    tw = ss(-0.06, -0.10, y) * ss(0.06, 0.08, np.abs(x)) * ss(0.25, 0.27, z)
    for k, sg in (('tuskN', -1), ('tuskF', 1)):
        w = tw * (np.sign(x) == sg) * Wt[:, BI['head']]; Wt[:, BI[k]] = w; Wt[:, BI['head']] -= w
    # trunk: the hanging tube under the head (between the tusks), TN pieces; each point shares its two nearest pieces,
    # blending over a whole piece's length centred on each joint (smooth curls)
    trunk = (np.abs(x) < 0.042) & (z > 0.25) & (y < -0.02) & ~tusk
    sj = (T_Y0 - y) / T_SP                                   # 0 at the first joint, 1 at the next, ...
    Wt[trunk] = 0
    Wt[trunk, BI['head']] = (1 - ss(-0.5, 0.5, sj))[trunk]
    for b, k in enumerate(TRUNK):
        w = ss(b - 0.5, b + 0.5, sj) * (1 - ss(b + 0.5, b + 1.5, sj) if b < TN - 1 else 1.0)
        Wt[trunk, BI[k]] = w[trunk]
    # tail
    tail = (1 - ss(0.04, 0.055, np.abs(x))) * (1 - ss(0.05, 0.07, y))
    tw = ss(-0.425, -0.455, z) * tail
    Wt *= (1 - tw[:, None]); Wt[:, BI['tail']] += tw
    # legs: inside the leg's column (distance to its hip-knee-ankle-ground line), solid from the foot to the belly, fading
    # into the body from y -0.12 to -0.03 under the skirt; knee and ankle blend over 0.012
    for L in LEGS:
        a, b_, c_ = J[L + 'up'], J[L + 'lo'], J[L + 'ft']; g = c_ + (c_ - b_) * 0.6; g[1] = GROUND
        d1, _ = seg_d(P, a, b_); d2, _ = seg_d(P, b_, c_); d3, _ = seg_d(P, c_, g); d = np.minimum(np.minimum(d1, d2), d3)
        r = np.interp(y, [-0.30, -0.25, -0.15, -0.10], [0.115, 0.10, 0.085, 0.062])   # the feet flare; the leg top is slimmer
        side = ss(0.0, 0.02, x * np.sign(a[0]))
        inleg = side * (1 - ss(r - 0.015, r + 0.005, d)) * (y < 0.02) * ~tusk * ~trunk   # soft edge: no torn triangles
        share = inleg * (1 - ss(-0.12, -0.03, y))
        # v2 (Ethan: "none of the thighs are moving and instead its a weird leg cut"): the whole fleshy thigh / upper
        # front leg (an ellipse in the side view, measured on the model) goes with the leg's top bone, up to the hip,
        # fading into the body only at its rim and above the hip; before, only a 6 cm core of it moved
        cz, cy, rz_, ry_, top0, top1 = THIGH[L]
        e = np.sqrt(((z - cz) / rz_) ** 2 + ((y - cy) / ry_) ** 2)
        th = (1 - ss(0.75, 1.1, e)) * (1 - ss(top0, top1, y)) * ss(0.02, 0.05, x * np.sign(a[0])) * ~tusk * ~trunk
        share = np.maximum(share, th)
        # along the leg: knee at J[lo], ankle at J[ft] (by height)
        wk = ss(b_[1] + 0.012, b_[1] - 0.012, y); wa = ss(c_[1] + 0.010, c_[1] - 0.010, y)
        wup = 1 - wk; wlo = wk * (1 - wa); wft = wa
        Wt *= (1 - share[:, None])
        for nm, w in (('up', wup), ('lo', wlo), ('ft', wft)): Wt[:, BI[L + nm]] += share * w
    # keep the two largest
    o = np.argsort(-Wt, 1)[:, :2]; w2 = np.take_along_axis(Wt, o, 1); s = w2.sum(1, keepdims=True); s[s == 0] = 1; w2 /= s
    return o.astype(np.uint8), w2[:, 0].astype(np.float32)
# ---- posing ----
def rx(a): a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def pose(R, root=(0, 0, 0)):
    """R: local rotations (about each bone's pivot, in its parent's frame); returns world W (3x3) and T per bone so that
    a point p of bone k goes to (p - J[k]) @ W[k].T + T[k]"""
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
