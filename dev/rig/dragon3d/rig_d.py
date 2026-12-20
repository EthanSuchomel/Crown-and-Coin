# The Dragon: Ethan's joints (dragon<X>_joints.json, placed in Blender) and his painted parts (dragon<X>_paint.npz) for model X
# (env DRAGON: A standing, B folded wings, C soaring; default A).
# GLB coords: x across (near side -x), y up, z forward (head +z). Each bone pivots at its head joint.
import numpy as np, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get('DRAGON', 'A')
_J = json.load(open(os.path.join(HERE, f'dragon{MODEL}_joints.json')))
g = lambda b: np.array([b[0], b[2], -b[1]], float)          # Blender -> glTF
J = {k: g(v['head']) for k, v in _J.items()}; TAIL = {k: g(v['tail']) for k, v in _J.items()}
PARENT = {k: v['parent'] for k, v in _J.items()}
ORDER = []
def _add(k):
    if k in ORDER: return
    if PARENT[k]: _add(PARENT[k])
    ORDER.append(k)
for k in _J: _add(k)
BI = {k: i for i, k in enumerate(ORDER)}
def region_of(k):
    if k in ('Hips', 'Chest'): return None
    if k.startswith('Tail'): return 'Tail'
    if k == 'Jaw': return 'Jaw'
    if k.startswith('Neck') or k == 'Head': return 'Head and neck'
    for s in ('Near', 'Far'):
        for a, b in ((' wing', ' wing'), (' back', ' back leg'), (' front', ' front leg')):
            if k.startswith(s + a): return s + b
REGION = {k: region_of(k) for k in ORDER}
def seg(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t
def weights(P):
    """Each painted part is shared among its own bones (nearest bone, blended across each joint); unpainted = Hips/Chest."""
    D = np.load(os.path.join(HERE, f'dragon{MODEL}_paint.npz')); n = len(P)
    regs = sorted(set(r for r in REGION.values() if r)); RW = np.stack([D[r].astype(np.float32) / 255 for r in regs], 1)
    rbest = RW.argmax(1); rw = RW.max(1)
    Wt = np.zeros((n, len(ORDER)), np.float32)
    def share(mask, bones, amount):
        ids = np.nonzero(mask)[0]
        if not len(ids): return
        Q = P[ids]; dist = np.stack([seg(Q, J[k], TAIL[k])[0] for k in bones], 1); ts = np.stack([seg(Q, J[k], TAIL[k])[1] for k in bones], 1)
        near = dist.argmin(1); t = ts[np.arange(len(ids)), near]; a = amount[ids]
        for i, k in enumerate(bones):
            m = near == i
            if not m.any(): continue
            par = PARENT[k]; kids = [c for c in bones if PARENT[c] == k]
            wp = np.clip((0.2 - t[m]) / 0.4, 0, 0.5) if par in bones or (par and REGION.get(par) is None and k in bones) else np.zeros(m.sum())
            wc = np.clip((t[m] - 0.8) / 0.4, 0, 0.5) if len(kids) == 1 else np.zeros(m.sum())
            Wt[ids[m], BI[k]] += a[m] * (1 - wp - wc)
            if par is not None: Wt[ids[m], BI[par]] += a[m] * wp
            if len(kids) == 1: Wt[ids[m], BI[kids[0]]] += a[m] * wc
    body = ['Hips', 'Chest']
    for ri, r in enumerate(regs):
        share((rbest == ri) & (rw > 0.02), [k for k in ORDER if REGION[k] == r], rw)
    share(np.ones(n, bool), body, 1 - rw)
    o = np.argsort(-Wt, 1)[:, :2]; w2 = np.take_along_axis(Wt, o, 1); s = w2.sum(1, keepdims=True); s[s == 0] = 1; w2 /= s
    return o.astype(np.uint8), w2[:, 0].astype(np.float32)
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
    Wm = np.stack([W[k] for k in ORDER]); Tm = np.stack([T[k] for k in ORDER]); Jm = np.stack([J[k] for k in ORDER]); out = np.zeros_like(P)
    for slot, w in ((0, w0), (1, 1 - w0)):
        b = idx[:, slot]
        for k in np.unique(b):
            m = b == k; out[m] += w[m, None] * ((P[m] - Jm[k]) @ Wm[k].T + Tm[k])
    return out
