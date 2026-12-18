# Bats (Ethan's Hi3D "armored bat" models): the Bat (batA) and the Desmodus (batB). GLB coords: x across (near wing -x),
# y up, z forward (face +z). Joints measured from front/side views and mesh look-ups (2026-12-18).
# Bones: body (root), head; per wing (n = -x, f = +x): arm (turns about the hinge along the side of the body, from the
# shoulder to the ankle, so the wing root stays on the body) and hand (fingers, from the wrist); per leg: leg (hip).
import numpy as np
CFG = {
 'batA': dict(
   neck=(0.0, -0.03, 0.02), head_n=(0, 0.3, 0.95), head_e=(-0.03, 0.03), head_box=(0.16, 0.19), head_top=(0.11, 0.14), head_z=(0.0, 0.01), front_z=(-0.015, -0.003), front_x=(0.10, 0.13),
   S={'n': (-0.072, 0.03, -0.03), 'f': (0.072, 0.03, -0.03)},          # shoulder
   A={'n': (-0.10, -0.15, -0.12), 'f': (0.08, -0.17, -0.13)},          # hinge's lower end (ankle)
   Wr={'n': (-0.19, 0.165, -0.018), 'f': (0.20, 0.165, -0.009)},       # wrist
   T5={'n': (-0.26, -0.065, -0.124), 'f': (0.29, -0.055, -0.120)},     # last finger's tip (the hand's inner edge)
   T2={'n': (-0.49, 0.18, -0.054), 'f': (0.49, 0.19, 0.006)},          # wingtip
   hip={'n': (-0.045, -0.095, -0.07), 'f': (0.045, -0.10, -0.075)}, foot={'n': (-0.12, -0.155, -0.12), 'f': (0.08, -0.195, -0.135)},
   leg_r=0.028, body_w=(0.045, 0.075), center=(0.0, -0.05, -0.02)),
 'batB': dict(name='batB',
   neck=(-0.065, -0.10, 0.14), head_n=(0, 0.0, 1.0), head_e=(-0.02, 0.03), head_box=(0.2, 0.22), head_top=(0.2, 0.22), head_z=(-1, -0.9),
   front_z=(0.07, 0.10), front_x=(0.17, 0.20),
   S={'n': (-0.14, -0.02, 0.0), 'f': (0.01, -0.03, 0.03)},
   A={'n': (-0.155, -0.01, -0.20), 'f': (0.0, -0.02, -0.20)},
   Wr={'n': (-0.21, 0.21, -0.07), 'f': (0.19, 0.19, 0.008)},
   T5={'n': (-0.30, -0.045, -0.25), 'f': (0.344, -0.011, -0.175)},
   T2={'n': (-0.49, 0.295, -0.26), 'f': (0.49, 0.29, 0.066)},
   hip={'n': (-0.13, -0.17, -0.12), 'f': (-0.01, -0.18, -0.10)}, foot={'n': (-0.205, -0.285, -0.13), 'f': (-0.02, -0.32, -0.10)}, lat_x=True,
   leg_r=0.045, body_w=None, wing_lat=(-0.02, 0.015), tube=(-0.065, -0.12, 0.112, 0.115, 0.14, 1.0, 1.15), center=(-0.06, -0.12, 0.0)),
}
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def seg_d(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - (a + t[:, None] * ab), axis=1), t
class Rig:
    def __init__(self, nm):
        c = CFG[nm]; self.c = c; A = lambda v: np.array(v, float)
        self.J = {'body': A(c['center']), 'head': A(c['neck'])}
        for s in 'nf':
            self.J[s + 'arm'] = A(c['S'][s]); self.J[s + 'hand'] = A(c['Wr'][s]); self.J[s + 'leg'] = A(c['hip'][s])
        self.ORDER = ['body', 'head', 'narm', 'nhand', 'farm', 'fhand', 'nleg', 'fleg']
        self.PARENT = {'body': None, 'head': 'body', 'narm': 'body', 'farm': 'body', 'nhand': 'narm', 'fhand': 'farm', 'nleg': 'body', 'fleg': 'body'}
        self.BI = {k: i for i, k in enumerate(self.ORDER)}
        # per wing: hinge axis (shoulder -> ankle), the wing's plane normal, its outward direction
        self.ax = {}; self.nrm = {}; self.out = {}
        for s in 'nf':
            S, Aa, Wr, T2 = A(c['S'][s]), A(c['A'][s]), A(c['Wr'][s]), A(c['T2'][s])
            h = (Aa - S) / np.linalg.norm(Aa - S); self.ax[s] = h
            o = T2 - S if not c.get('lat_x') else np.array([np.sign(T2[0] - S[0]), 0, 0])
            o = o - (o @ h) * h; o /= np.linalg.norm(o); self.out[s] = o
            self.nrm[s] = np.cross(h, o)
    def weights(self, P):
        c = self.c; x, y, z = P.T; n = len(P); B = self.BI; Wt = np.zeros((n, len(self.ORDER)), np.float32)
        hn = np.array(c['head_n'], float); hn /= np.linalg.norm(hn)
        head = ss(*c['head_e'], (P - self.J['head']) @ hn) * (1 - ss(*c['head_box'], np.abs(x))) * (1 - ss(*c['head_top'], y)) * (1 - ss(0.04, 0.06, np.abs(x)) * (1 - ss(*c['head_z'], z)))
        Wt[:, B['body']] = 1 - head; Wt[:, B['head']] = head
        for s in 'nf':
            S = self.J[s + 'arm']; lat = (P - S) @ self.out[s]
            bw = (c['body_w'][0] - abs(S[0]), c['body_w'][1] - abs(S[0])) if c['body_w'] else c['wing_lat']
            wing = ss(bw[0], bw[1], lat) * (1 - head)
            if c.get('tube'):   # outside the body's tube, on this wing's side
                cx, cy, rx, ry, ryt, t0, t1 = c['tube']; rr = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / np.where(y > cy, ryt, ry)) ** 2)
                wing = ss(t0, t1, rr) * ss(0.02, 0.05, (x - cx) * np.sign(S[0] - cx)) * (1 - head)   # never the spine
                wing *= 1 - (1 - ss(1.3, 1.5, rr)) * (1 - ss(cy - 0.04, cy, y))   # below the middle: only well clear of the body
                wing *= ss(-0.22, -0.10, y)   # the lower membrane runs down to the leg: it stretches between the wing and the leg
            wing *= 1 - ss(*c['front_z'], z) * (1 - ss(*c['front_x'], np.abs(x))) * (1 - ss(0.13, 0.16, y))   # the chest and cheeks in front of the wing root
            # hand: beyond the line from the wrist to the last finger's tip, on the wingtip side
            Wr, T5, T2 = np.array(c['Wr'][s]), np.array(c['T5'][s]), np.array(c['T2'][s])
            e = T5 - Wr; e /= np.linalg.norm(e); q = T2 - Wr; q = q - (q @ e) * e; q /= np.linalg.norm(q)
            dh = (P - Wr) @ q; th = (P - Wr) @ e
            hand = ss(-0.03, 0.03, dh) * wing
            Wt *= (1 - wing[:, None]); Wt[:, B[s + 'arm']] += wing - hand; Wt[:, B[s + 'hand']] += hand
        for s in 'nf':
            d, t = seg_d(P, self.J[s + 'leg'], np.array(c['foot'][s], float))
            lg = (1 - ss(c['leg_r'] * 0.7, c['leg_r'] * 1.3, d)) * ss(0.1, 0.35, t) * (1 - head)
            Wt *= (1 - lg[:, None]); Wt[:, B[s + 'leg']] += lg
        o = np.argsort(-Wt, 1)[:, :2]; w2 = np.take_along_axis(Wt, o, 1); s_ = w2.sum(1, keepdims=True); s_[s_ == 0] = 1; w2 /= s_
        return o.astype(np.uint8), w2[:, 0].astype(np.float32)
    def pose(self, R, root=(0, 0, 0)):
        W = {}; T = {}
        for k in self.ORDER:
            p = self.PARENT[k]; Rl = R.get(k, np.eye(3))
            if p is None: W[k] = Rl; T[k] = self.J[k] + np.array(root, float)
            else: W[k] = W[p] @ Rl; T[k] = T[p] + W[p] @ (self.J[k] - self.J[p])
        return W, T
    def skin(self, P, idx, w0, W, T):
        Wm = np.stack([W[k] for k in self.ORDER]); Tm = np.stack([T[k] for k in self.ORDER]); Jm = np.stack([self.J[k] for k in self.ORDER])
        out = np.zeros_like(P)
        for slot, w in ((0, w0), (1, 1 - w0)):
            b = idx[:, slot]
            for k in np.unique(b):
                m = b == k; out[m] += w[m, None] * ((P[m] - Jm[k]) @ Wm[k].T + Tm[k])
        return out
def rot(axis, deg):
    a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
