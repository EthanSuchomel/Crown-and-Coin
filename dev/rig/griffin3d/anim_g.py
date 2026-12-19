# Griffin animations: 0-23 hover (a full wing beat, as the game's hover sheet), 24-47 soar (glide), 48 stand, 49-64 walk
import numpy as np
from rig_g import *
def vrot(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); s = np.linalg.norm(v); c = a @ b
    if s < 1e-9: return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]) / s; t = np.arctan2(s, c)
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
SPAN = {s: (np.array(WINGJ[s]['tip']) - SH[s]) / np.linalg.norm(np.array(WINGJ[s]['tip']) - SH[s]) for s in 'nf'}
from scipy.spatial.transform import Rotation as _Rot, Slerp as _Slerp
DOWN_D = np.array((-0.3, -0.85, -0.3))
def _down(s):
    sg = -1 if s == 'n' else 1; d = DOWN_D.copy(); d[0] *= -sg if s == 'f' else 1
    return vrot(SPAN[s], d)
_SL = {s: _Slerp([0, 1], _Rot.from_matrix([np.eye(3), _down(s)])) for s in 'nf'}
def wing(s, flap=0.0, sweep=0.0, twist=0.0, hand=0.0, fold=None, beat=None):
    """flap + = down (about the body's fore-aft axis), sweep + = back (about up), twist about the span, hand + = primaries
    bent down; fold = (direction for the span, twist) lays the arm along the body"""
    sg = -1 if s == 'n' else 1
    if beat is not None:   # a wing beat: 0 = up as modelled, 1 = hanging down beside the body (its face to the camera)
        Ra = _SL[s]([np.clip(beat, 0, 1)]).as_matrix()[0] @ rot((0, 1, 0), sg * sweep)
    elif fold is not None:
        d, tw = fold; d = np.array(d, float); d[0] *= -sg   # d given for the near wing (x + = in toward the body); mirrored for the far one
        Ra = rot(d, -sg * tw) @ vrot(SPAN[s], d)
    else:
        Ra = rot((0, 0, 1), -sg * flap) @ rot((0, 1, 0), sg * sweep) @ rot(SPAN[s], twist)
    Rh = rot(WV[s], sg * hand) if hand else np.eye(3)   # bends across the wing at the wrist line, out of the wing's plane
    return {s + 'wa': Ra, s + 'wh': Rh}
LL = {}
for l in LEGJ:
    A, B, C, D = (np.array(LEGJ[l][k], float) for k in 'abcd')
    LL[l] = (np.hypot(*(B - A)[1:]), np.hypot(*(C - B)[1:]))
def ang(v): return np.arctan2(v[2], -v[1])   # direction in the side plane: 0 straight down, + forward
def leg_ik(l, Wp, Tp, target, foot=None):
    """leg l's 2-bone chain a-b-c puts c at `target` (world), bending the middle joint the way it bends at rest; the third
    piece (c-d) keeps its rest angle to the parent, or turns to `foot` (side-plane angle, world) if given.
    Wp, Tp: the parent bone's world rotation and position (rest J of the parent)."""
    A, B, C, D = (np.array(LEGJ[l][k], float) for k in 'abcd'); l1, l2 = LL[l]; par = PARENT[l + '1']
    Aw = Tp + Wp @ (A - J[par]); t = Wp.T @ (np.asarray(target, float) - Aw)   # in the parent's rest frame
    Dd = np.clip(np.hypot(t[1], t[2]), abs(l1 - l2) + 1e-6, l1 + l2 - 1e-6); a_t = np.arctan2(t[2], -t[1])
    a1 = np.arccos(np.clip((l1 * l1 + Dd * Dd - l2 * l2) / (2 * l1 * Dd), -1, 1))
    r1, r2 = ang(B - A), ang(C - B); restbend = np.sign(((B - A)[2] * (C - B)[1] - (B - A)[1] * (C - B)[2]) or 1)
    th1 = a_t - restbend * a1
    kn = np.array([-np.cos(th1) * l1, np.sin(th1) * l1]); an = np.array([-np.cos(a_t) * Dd, np.sin(a_t) * Dd])
    th2 = np.arctan2(an[1] - kn[1], -(an[0] - kn[0]))
    d1 = np.degrees(th1 - r1); d2 = np.degrees(th2 - r2)
    R1 = rx(-d1); R2 = rx(-(d2 - d1))
    if foot is None: R3 = np.eye(3)
    else: R3 = (Wp @ R1 @ R2).T @ rx(-(np.degrees(foot) - np.degrees(ang(D - C))))
    return {l + '1': R1, l + '2': R2, l + '3': R3}

REST_FOOT = {l: np.array(LEGJ[l]['c'], float) for l in LEGJ}
FOOT_ANG = {l: ang(np.array(LEGJ[l]['d'], float) - np.array(LEGJ[l]['c'], float)) for l in LEGJ}
def frame(dy=0.0, dz=0.0, pitch=0.0, roll=0.0, yaw=0.0, chest=0.0, head=0.0, tail=0.0, tail2=0.0, tail_yaw=0.0,
          wings=None, legs=None, feet=None, footang=None, fold=0.0):
    """pitch + = nose down. wings: {'n': dict(wing kw), 'f': ...}. legs: {leg: (r1, r2, r3) side-plane turns in degrees,
    + = swung back} for legs not placed by IK. feet: {leg: world target for its ankle} placed by IK (footang: side-plane
    angle of the foot piece, radians)"""
    Rb = rot((0, 1, 0), yaw) @ rot((0, 0, 1), roll) @ rx(pitch)
    R = {'body': Rb, 'chest': rx(chest), 'head': rx(head), 'tail': rx(tail) @ rot((0, 1, 0), tail_yaw), 'tail2': rx(tail2)}
    for s in 'nf': R.update(wing(s, **((wings or {}).get(s, {}))))
    for l, (a, b, c) in (legs or {}).items(): R.update({l + '1': rx(a), l + '2': rx(b), l + '3': rx(c)})
    O = {'body': np.array([0, dy, dz])}
    W, T = pose(R, O)
    if feet:
        for l, tgt in feet.items():
            par = PARENT[l + '1']; R.update(leg_ik(l, W[par], T[par], tgt, (footang or {}).get(l)))
        W, T = pose(R, O)
    return W, T, fold
FOLD = {}   # landed: the wing bones stay put and the fold morph folds the wings
STAND_Y = {'h': -0.395, 'f': -0.39}
def stand_feet():
    feet = {l: np.array([LEGJ[l]['c'][0], STAND_Y[l[1]], LEGJ[l]['c'][2] - (0.06 if l[1] == 'f' else 0)]) for l in LEGJ}
    fa = {l: (np.radians(80) if l[1] == 'f' else FOOT_ANG[l]) for l in LEGJ}
    return feet, fa
def stand():
    feet, fa = stand_feet(); return frame(wings=FOLD, feet=feet, footang=fa, fold=1.0)
WALK = dict(stride=0.24, duty=0.66, lift=0.055, bob=0.01, roll=2.0, yaw=2.0, head=3.0, tail=4.0, toe=25.0)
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
    return frame(dy=-a['bob'] * (0.5 + 0.5 * np.cos(2 * ph)), roll=a['roll'] * np.sin(ph), yaw=a['yaw'] * np.cos(ph), head=a['head'] * np.sin(2 * ph),
                 tail_yaw=a['tail'] * np.sin(ph), wings=FOLD, feet=feet, footang=fa, fold=1.0)
HOVER = dict(down=110, pitch=-6, bob=0.03, hand=22, legs=4)
def hover(t):
    """one wing beat: the downstroke in the first 45%, the upstroke after (the primaries trail behind each stroke)"""
    h = HOVER; q = t % 1.0
    f = 0.5 - 0.5 * np.cos(np.pi * q / 0.45) if q < 0.45 else 0.5 + 0.5 * np.cos(np.pi * (q - 0.45) / 0.55)
    v = np.sin(np.pi * q / 0.45) if q < 0.45 else -np.sin(np.pi * (q - 0.45) / 0.55)   # stroke speed: + down, - up
    wk = dict(flap=h['down'] * f, hand=-h['hand'] * v)
    sw = h['legs'] * np.sin(2 * np.pi * (q - 0.2))
    return frame(dy=h['bob'] * (f - 0.5), pitch=h['pitch'] + 4 * (f - 0.5), head=-2 * (f - 0.5), tail=6 * (f - 0.5),
                 wings={'n': wk, 'f': wk}, legs={'nf': (sw, 0, 0), 'ff': (sw * 0.8, 0, 0), 'nh': (-sw * 0.6, 0, 0), 'fh': (-sw * 0.5, 0, 0)})
SOAR = dict(flap=22, amp=6, sweep=-15, pitch=6, far=12)
def soar(t):
    s = SOAR; q = 2 * np.pi * t; f = s['flap'] + s['amp'] * np.sin(q)
    wk = dict(flap=f, sweep=s['sweep'], hand=-4 * np.cos(q)); wf = dict(wk, flap=f + s['far'])   # the far wing is modelled more upright
    return frame(dy=0.006 * np.sin(q), pitch=s['pitch'], head=-s['pitch'], tail=-3 + 2 * np.sin(q),
                 wings={'n': wk, 'f': wf}, legs={'nf': (70, -30, 35), 'ff': (70, -30, 35), 'nh': (22, 15, 15), 'fh': (22, 15, 15)})
def keyed(K, t):
    ts = [k[0] for k in K]; i = max(0, min(len(K) - 2, int(np.searchsorted(ts, t, 'right')) - 1)); a, b = K[i], K[i + 1]
    u = float(np.clip((t - a[0]) / (b[0] - a[0]), 0, 1)); u = u * u * (3 - 2 * u)
    return {k: np.add(a[1].get(k, 0.0), np.multiply(np.subtract(b[1].get(k, 0.0), a[1].get(k, 0.0)), u)) for k in set(a[1]) | set(b[1])}
# the air claw: over one wing beat the forelegs reach forward and up, talons open, then rake down and back, talons closed
AIRCLAW = [(0.0, dict(l=(0, 0, 0), p=0.0, hd=0.0)), (0.3, dict(l=(-45, 15, -30), p=-12.0, hd=6.0)), (0.45, dict(l=(-55, 20, -40), p=-14.0, hd=8.0)),
           (0.62, dict(l=(45, -10, 40), p=6.0, hd=-6.0)), (0.75, dict(l=(50, -10, 45), p=6.0, hd=-6.0)), (1.0, dict(l=(0, 0, 0), p=0.0, hd=0.0))]
def airclaw(t):
    h = HOVER; q = t % 1.0
    f = 0.5 - 0.5 * np.cos(np.pi * q / 0.45) if q < 0.45 else 0.5 + 0.5 * np.cos(np.pi * (q - 0.45) / 0.55)
    v = np.sin(np.pi * q / 0.45) if q < 0.45 else -np.sin(np.pi * (q - 0.45) / 0.55)
    wk = dict(flap=h['down'] * f, hand=-h['hand'] * v)
    kn, kf = keyed(AIRCLAW, t), keyed(AIRCLAW, max(0.0, t - 0.06))
    return frame(dy=h['bob'] * (f - 0.5), pitch=h['pitch'] + 4 * (f - 0.5) + kn['p'], head=-2 * (f - 0.5) + kn['hd'], tail=6 * (f - 0.5),
                 wings={'n': wk, 'f': wk}, legs={'nf': tuple(kn['l']), 'ff': tuple(np.multiply(kf['l'], 0.9)), 'nh': (0, 0, 0), 'fh': (0, 0, 0)})
def frames():
    return [hover(i / 24) for i in range(24)] + [soar(i / 24) for i in range(24)] + [stand()] + [walk(i / 16) for i in range(16)] + [airclaw(i / 16) for i in range(16)]
