# The landed Griffin: Ethan's second Hi3D model (wings folded along the back, tail fanned up). GLB coords: x across (near
# side -x), y up (talons about y -0.28), z forward (beak +z). Bones: body, chest, head, tail (two pieces), each leg in three.
# The folded wings ride on the chest and body; nothing flaps here.
import numpy as np
GROUND = -0.28
LEGJ = {  # Ethan's joints, placed in Blender (griffin_legs.blend): hind hip, knee, ankle, toes; front shoulder, elbow, wrist, toes
    'nh': {'a': (-0.0677, -0.0372, -0.0019), 'b': (-0.1105, -0.1437, -0.1038), 'c': (-0.1409, -0.2223, -0.0903), 'd': (-0.16, -0.255, -0.05)},
    'fh': {'a': (0.0751, -0.0214, -0.0131), 'b': (0.1243, -0.1551, -0.1004), 'c': (0.143, -0.2155, -0.0867), 'd': (0.15, -0.255, -0.045)},
    'nf': {'a': (-0.0898, -0.0087, 0.2964), 'b': (-0.1108, -0.0967, 0.2262), 'c': (-0.1284, -0.2105, 0.2914), 'd': (-0.14, -0.255, 0.335)},
    'ff': {'a': (0.0814, -0.0124, 0.2882), 'b': (0.0967, -0.0961, 0.2225), 'c': (0.113, -0.2122, 0.2945), 'd': (0.125, -0.255, 0.34)}}
J = {'body': (0.0, -0.02, 0.0), 'chest': (0.0, 0.0, 0.18), 'head': (0.0, 0.08, 0.31), 'jaw': (0.0, 0.128, 0.425), 'tail': (0.0, 0.0, -0.17), 'tail2': (0.0, 0.0, -0.3)}
PARENT = {'body': None, 'chest': 'body', 'head': 'chest', 'jaw': 'head', 'tail': 'body', 'tail2': 'tail'}
for l in LEGJ:
    for i, k in enumerate('abc'):
        J[l + str(i + 1)] = LEGJ[l][k]; PARENT[l + str(i + 1)] = ('body' if l[1] == 'h' else 'chest') if i == 0 else l + str(i)
ORDER = ['body', 'chest', 'head', 'jaw', 'tail', 'tail2'] + [l + str(i) for l in LEGJ for i in (1, 2, 3)]
BI = {k: i for i, k in enumerate(ORDER)}
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def seg(P, a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t
LEGR = {'h': (0.075, 0.045, 0.06), 'f': (0.06, 0.045, 0.06)}   # radius around each leg piece
def weights(P):
    x, y, z = P.T; n = len(P); Wt = np.zeros((n, len(ORDER)), np.float32)
    up = ss(0.06, 0.2, z); Wt[:, BI['body']] = 1 - up; Wt[:, BI['chest']] = up
    def put(k, w): Wt[:] *= (1 - w[:, None]); Wt[:, BI[k]] += w
    put('head', ss(0.27, 0.33, z) * ss(-0.02, 0.06, y))
    put('tail', ss(-0.12, -0.2, z)); put('tail2', ss(-0.25, -0.34, z))
    put('jaw', ((z > 0.418) & (z < 0.475) & (y < 0.131 - (z - 0.43) * 0.27) & (y > 0.098) & (np.abs(x) < 0.05)).astype(float))   # the lower beak
    for l in LEGJ:
        A = [np.array(LEGJ[l][k]) for k in 'abcd']; hind = l[1] == 'h'; r = LEGR[l[1]]
        d1, t1 = seg(P, A[0], A[1]); d2, _ = seg(P, A[1], A[2]); d3, _ = seg(P, A[2], A[3])
        side = (1 - ss(-0.03, 0.0, x)) if l[0] == 'n' else ss(0.0, 0.03, x)
        w1 = (1 - ss(r[0], r[0] + 0.02, d1)) * ss(0.0, 0.4, t1) * (1 - ss(-0.06, -0.01, y))
        w2 = 1 - ss(r[1], r[1] + 0.015, d2); w3 = 1 - ss(r[2], r[2] + 0.015, d3)
        k = np.argmin(np.stack([d1, d2, d3]), 0)
        gate = (1 - ss(-0.18, -0.12, z)) if hind else 1.0   # (not the tail feathers behind the hind legs)
        gate = gate * (ss(-0.16, -0.2, z) * 0 + 1) * (1 - ss(-0.02, 0.03, y)) if True else gate
        for nm, w in (('1', w1 * (k == 0)), ('2', w2 * (k == 1)), ('3', w3 * (k == 2))):
            put(l + nm, w * side * (1 - ss(-0.02, 0.03, y)) * (ss(-0.2, -0.15, z) if hind else 1))
        # the whole foot, talons and back toe included, moves with the foot bone: everything below the ankle near this foot
        # (talon tips past the foot piece's radius were left on the shin and stretched when the foot turned)
        m = (A[2] + A[3]) / 2; near = np.hypot(x - m[0], z - m[2]) < 0.1
        put(l + '3', (near & (y < A[2][1] + 0.01) & ((x < 0) if l[0] == 'n' else (x > 0))).astype(float))
    import os
    pp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'legpaint', 'legs_painted.npz')
    if os.path.exists(pp) and len(P) == 1014884:   # Ethan's painting in Blender, bone by bone (thigh, then shin, then foot)
        Wt[:] = 0; Wt[:, BI['body']] = 1 - up; Wt[:, BI['chest']] = up
        put('head', ss(0.27, 0.33, z) * ss(-0.02, 0.06, y)); put('tail', ss(-0.12, -0.2, z)); put('tail2', ss(-0.25, -0.34, z))
        put('jaw', ((z > 0.418) & (z < 0.475) & (y < 0.131 - (z - 0.43) * 0.27) & (y > 0.098) & (np.abs(x) < 0.05)).astype(float))
        D = np.load(pp); nm = {'nf': 'Near front', 'ff': 'Far front', 'nh': 'Near back', 'fh': 'Far back'}
        pt = {'f': ('upper leg', 'lower leg', 'foot'), 'h': ('thigh', 'shin', 'foot')}
        for l in LEGJ:
            for s_, part in zip('123', pt[l[1]]): put(l + s_, D[f'{nm[l]} {part}'].astype(np.float32) / 255)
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
        if p is None: W[k] = Rl; T[k] = np.array(J[k], float) + O.get(k, 0)
        else: W[k] = W[p] @ Rl; T[k] = T[p] + W[p] @ (np.array(J[k]) - np.array(J[p]) + O.get(k, 0))
    return W, T
def skin(P, idx, w0, W, T):
    Wm = np.stack([W[k] for k in ORDER]); Tm = np.stack([T[k] for k in ORDER]); Jm = np.stack([np.array(J[k], float) for k in ORDER])
    out = np.zeros_like(P)
    for slot, w in ((0, w0), (1, 1 - w0)):
        b = idx[:, slot]
        for k in np.unique(b):
            m = b == k; out[m] += w[m, None] * ((P[m] - Jm[k]) @ Wm[k].T + Tm[k])
    return out
# ---- animation (the same walk as the flying model's landed frames)
LL = {l: (np.hypot(*(np.subtract(LEGJ[l]['b'], LEGJ[l]['a']))[1:]), np.hypot(*(np.subtract(LEGJ[l]['c'], LEGJ[l]['b']))[1:])) for l in LEGJ}
def ang(v): return np.arctan2(v[2], -v[1])
def leg_ik(l, Wp, Tp, target, foot=None):
    A, B, C, D = (np.array(LEGJ[l][k], float) for k in 'abcd'); l1, l2 = LL[l]; par = PARENT[l + '1']
    Aw = Tp + Wp @ (A - np.array(J[par])); t = Wp.T @ (np.asarray(target, float) - Aw)
    Dd = np.clip(np.hypot(t[1], t[2]), abs(l1 - l2) + 1e-6, l1 + l2 - 1e-6); a_t = np.arctan2(t[2], -t[1])
    a1 = np.arccos(np.clip((l1 * l1 + Dd * Dd - l2 * l2) / (2 * l1 * Dd), -1, 1))
    r1, r2 = ang(B - A), ang(C - B); restbend = np.sign(((B - A)[2] * (C - B)[1] - (B - A)[1] * (C - B)[2]) or 1)
    th1 = a_t - restbend * a1
    kn = np.array([-np.cos(th1) * l1, np.sin(th1) * l1]); an = np.array([-np.cos(a_t) * Dd, np.sin(a_t) * Dd])
    th2 = np.arctan2(an[1] - kn[1], -(an[0] - kn[0]))
    d1 = np.degrees(th1 - r1); d2 = np.degrees(th2 - r2)
    R1 = rx(-d1); R2 = rx(-(d2 - d1))
    R3 = np.eye(3) if foot is None else (Wp @ R1 @ R2).T @ rx(-(np.degrees(foot) - np.degrees(ang(D - C))))
    return {l + '1': R1, l + '2': R2, l + '3': R3}
FOOT_ANG = {l: ang(np.array(LEGJ[l]['d'], float) - np.array(LEGJ[l]['c'], float)) for l in LEGJ}
def frame(dy=0.0, pitch=0.0, roll=0.0, yaw=0.0, head=0.0, tail=0.0, tail_yaw=0.0, feet=None, footang=None, chest=0.0, jaw=0.0, dz=0.0, tail2=0.0, abd=None, footrel=None):
    Rb = rot((0, 1, 0), yaw) @ rot((0, 0, 1), roll) @ rx(pitch)
    R = {'body': Rb, 'chest': rx(chest), 'head': rx(head), 'jaw': rx(jaw), 'tail': rx(tail) @ rot((0, 1, 0), tail_yaw), 'tail2': rot((0, 1, 0), tail_yaw * 0.6) @ rx(tail2)}
    O = {'body': np.array([0, dy, dz])}; W, T = pose(R, O)
    if feet:
        for l, tgt in feet.items(): par = PARENT[l + '1']; R.update(leg_ik(l, W[par], T[par], tgt, (footang or {}).get(l)))
        for l, a in (abd or {}).items(): R[l + '1'] = rot((0, 0, 1), a) @ R[l + '1']   # swing the leg sideways at the shoulder
        for l, a in (footrel or {}).items(): R[l + '3'] = rx(a)   # the foot's angle to its shin (not to the ground)
        W, T = pose(R, O)
    return W, T
def stand_feet():
    return {l: np.array(LEGJ[l]['c'], float) for l in LEGJ}, dict(FOOT_ANG)
def stand(): f, fa = stand_feet(); return frame(feet=f, footang=fa)
WALK = dict(stride=0.26, duty=0.66, lift=0.05, bob=0.008, roll=2.0, yaw=2.0, head=3.0, tail=4.0, toe=25.0)
PHASE = {'nh': 0.0, 'nf': 0.25, 'fh': 0.5, 'ff': 0.75}
def walk(t):
    a = WALK; feet, fa = stand_feet(); E = a['stride'] * a['duty'] / 2
    for l, off in PHASE.items():
        p = (t - off) % 1.0
        if p < a['duty']: u = p / a['duty']; zf = E - 2 * E * u; lift = 0.0; pc = np.radians(a['toe']) * max(0, (u - 0.8) / 0.2)
        else:
            u = (p - a['duty']) / (1 - a['duty']); e = u * u * (3 - 2 * u); zf = -E + 2 * E * e; lift = a['lift'] * np.sin(np.pi * u); pc = np.radians(a['toe']) * (1 - u) * 0.6
        feet[l] = feet[l] + np.array([0, lift, zf]); fa[l] = fa[l] + pc
    ph = 2 * np.pi * t
    return frame(dy=-a['bob'] * (0.5 + 0.5 * np.cos(2 * ph)), roll=a['roll'] * np.sin(ph), yaw=a['yaw'] * np.cos(ph), head=a['head'] * np.sin(2 * ph), tail_yaw=a['tail'] * np.sin(ph), feet=feet, footang=fa)
# ---- attacks (16 frames each): keyed poses, eased between
def keyed(K, t):
    ts = [k[0] for k in K]; i = max(0, min(len(K) - 2, np.searchsorted(ts, t, 'right') - 1)); a, b = K[i], K[i + 1]
    u = np.clip((t - a[0]) / (b[0] - a[0]), 0, 1); u = u * u * (3 - 2 * u)
    return {k: a[1].get(k, 0.0) + (b[1].get(k, 0.0) - a[1].get(k, 0.0)) * u for k in set(a[1]) | set(b[1])}
# the bite: a head dip and snap only; the body stays planted (Ethan: "more of just a head dip and bite not a full body pullback")
BITE = [(0.0, {}), (0.25, dict(head=-7, chest=-2, jaw=10)),
        (0.45, dict(head=16, chest=5, jaw=38, pitch=1.5)),
        (0.55, dict(head=19, chest=6, jaw=0, pitch=1.5)),
        (0.75, dict(head=10, chest=3, jaw=0, pitch=0.5)), (1.0, {})]
def bite(t):
    k = keyed(BITE, t); feet, fa = stand_feet()
    return frame(feet=feet, footang=fa, **k)
# the claw swipe: a big cat-like swat across the front of the chest. The near eagle foot cocks up high beside the head and
# out to the side, talons spread, then sweeps forward, down and in across the front of the chest to the far side, the body
# twisting into it, then pulls back. fz/fy: foot offset forward/up; fa: foot angle; abd: sideways swing at the shoulder
# (- = out to the near side, + = across to the far side); yaw/roll: the body twists into the swing
CLAW = [(0.0, dict(abd=0.0)),
        (0.28, dict(pitch=-6, chest=-6, head=-4, dy=0.014, dz=-0.008, roll=-4, yaw=-6, fz=0.12, fy=0.30, fr=-25, abd=-20, tail=-5)),
        (0.42, dict(pitch=-7, chest=-7, head=-5, dy=0.016, dz=-0.01, roll=-5, yaw=-8, fz=0.13, fy=0.33, fr=-30, abd=-22, tail=-6)),
        (0.50, dict(pitch=-3, chest=-2, head=-6, dy=0.012, dz=0.015, roll=-1, yaw=-2, fz=0.27, fy=0.24, fr=-5, abd=-8, tail=-2)),
        (0.58, dict(pitch=1, chest=3, head=-7, dy=0.004, dz=0.028, roll=3, yaw=6, fz=0.20, fy=0.10, fr=0, abd=15, tail=3)),
        (0.66, dict(pitch=3, chest=4, head=-7, dy=0.0, dz=0.028, roll=5, yaw=10, fz=0.08, fy=0.03, fr=0, abd=26, tail=5)),
        (0.78, dict(pitch=2, chest=3, head=-5, dy=0.0, dz=0.02, roll=3, yaw=7, fz=0.03, fy=0.01, fr=10, abd=18, tail=3)),
        (1.0, dict(abd=0.0))]
# the claw swipe: talons held out straight along the leg (fr: the foot's angle to the shin) for the whole swat; at the end
# the foot eases back to the ground. The body hardly pitches, so the planted feet don't have to twist (that pulled them)
def claw(t):
    k = keyed(CLAW, t); feet, fa = stand_feet(); fz, fy = k.pop('fz', 0.0), k.pop('fy', 0.0); fr = float(k.pop('fr', 0.0)); ab = float(k.pop('abd'))
    feet['nf'] = feet['nf'] + np.array([0, fy, fz]); u = min(1.0, max(0.0, (t - 0.0) / 0.12), max(0.0, (1.0 - t) / 0.2))
    rel = None
    if u >= 1.0: fa.pop('nf'); rel = {'nf': fr}
    return frame(feet=feet, footang=fa, abd={'nf': ab}, footrel=rel, **k)
def frames(): return [stand()] + [walk(i / 16) for i in range(16)] + [bite(i / 16) for i in range(16)] + [claw(i / 16) for i in range(16)]
