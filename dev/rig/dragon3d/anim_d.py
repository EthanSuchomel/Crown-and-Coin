# Dragon (model A) animations on Ethan's rig. frame() poses the body, neck, head, jaw, tail and wings, and puts the feet
# where asked with a two-bone leg solver (in the leg's side plane), as for the Griffin.
import numpy as np
from rig_d import *
LEGS = {'nh': ('Near back thigh', 'Near back shin', 'Near back foot'), 'fh': ('Far back thigh', 'Far back shin', 'Far back foot'),
        'nf': ('Near front upper leg', 'Near front lower leg', 'Near front foot'), 'ff': ('Far front upper leg', 'Far front lower leg', 'Far front foot')}
LEGJ = {l: {'a': J[b[0]], 'b': J[b[1]], 'c': J[b[2]], 'd': TAIL[b[2]]} for l, b in LEGS.items()}
GROUND = min(LEGJ[l]['d'][1] for l in LEGJ)
def ang(v): return np.arctan2(v[2], -v[1])
LL = {l: (np.hypot(*(LEGJ[l]['b'] - LEGJ[l]['a'])[1:]), np.hypot(*(LEGJ[l]['c'] - LEGJ[l]['b'])[1:])) for l in LEGJ}
FOOT_ANG = {l: ang(LEGJ[l]['d'] - LEGJ[l]['c']) for l in LEGJ}
def leg_ik(l, Wp, Tp, target, foot=None):
    A, B, C, D = (LEGJ[l][k] for k in 'abcd'); l1, l2 = LL[l]; par = PARENT[LEGS[l][0]]
    Aw = Tp + Wp @ (A - J[par]); t = Wp.T @ (np.asarray(target, float) - Aw)
    Dd = np.clip(np.hypot(t[1], t[2]), abs(l1 - l2) + 1e-6, l1 + l2 - 1e-6); a_t = np.arctan2(t[2], -t[1])
    a1 = np.arccos(np.clip((l1 * l1 + Dd * Dd - l2 * l2) / (2 * l1 * Dd), -1, 1))
    r1, r2 = ang(B - A), ang(C - B); restbend = np.sign(((B - A)[2] * (C - B)[1] - (B - A)[1] * (C - B)[2]) or 1)
    th1 = a_t - restbend * a1
    kn = np.array([-np.cos(th1) * l1, np.sin(th1) * l1]); an = np.array([-np.cos(a_t) * Dd, np.sin(a_t) * Dd])
    th2 = np.arctan2(an[1] - kn[1], -(an[0] - kn[0]))
    d1 = np.degrees(th1 - r1); d2 = np.degrees(th2 - r2)
    R1 = rx(-d1); R2 = rx(-(d2 - d1))
    R3 = np.eye(3) if foot is None else (Wp @ R1 @ R2).T @ rx(-(np.degrees(foot) - np.degrees(ang(D - C))))
    return {LEGS[l][0]: R1, LEGS[l][1]: R2, LEGS[l][2]: R3}
NECK = ['Neck 1', 'Neck 2', 'Neck 3']; TAILS = [k for k in ORDER if k.startswith('Tail')]
def frame(dy=0.0, dz=0.0, pitch=0.0, roll=0.0, yaw=0.0, chest=0.0, neck=0.0, neck_yaw=0.0, head=0.0, jaw=0.0, tail=0.0, tail_yaw=0.0,
          feet=None, footang=None, wings=None):
    R = {'Hips': rot((0, 1, 0), yaw) @ rot((0, 0, 1), roll) @ rx(pitch), 'Chest': rx(chest), 'Head': rx(head), 'Jaw': rx(jaw)}
    for i, k in enumerate(NECK): R[k] = rot((0, 1, 0), neck_yaw / 3) @ rx(neck / 3)
    for i, k in enumerate(TAILS): R[k] = rot((0, 1, 0), tail_yaw * (0.6 + 0.15 * i) / len(TAILS) * 2) @ rx(tail / len(TAILS))
    for k, M in (wings or {}).items(): R[k] = M
    O = {'Hips': np.array([0, dy, dz])}; W, T = pose(R, O)
    if feet:
        for l, tgt in feet.items(): par = PARENT[LEGS[l][0]]; R.update(leg_ik(l, W[par], T[par], tgt, (footang or {}).get(l)))
        W, T = pose(R, O)
    return W, T
def stand_feet():
    """Each pair of feet (front, back) side by side, halfway between where the model has them (model B stands with its near
    front foot a step back, which made that leg over-reach in the walk)."""
    f = {l: LEGJ[l]['c'].copy() for l in LEGJ}
    for a_, b_ in (('nf', 'ff'), ('nh', 'fh')):
        z = (f[a_][2] + f[b_][2]) / 2; f[a_][2] = z; f[b_][2] = z
    return f, dict(FOOT_ANG)
def stand(): f, fa = stand_feet(); return frame(feet=f, footang=fa)
# a heavy four-legged walk: back foot, then the front foot on the same side (as the Griffin), the body rolling and swaying,
# the neck bobbing and the tail swinging
WALK = dict(stride=0.24, duty=0.68, lift=0.05, bob=0.01, roll=2.5, yaw=2.0, neck=4.0, head=-2.0, tail=6.0, toe=25.0)
# the step scales with the legs: model B's legs are about 0.77 of model A's (A's legs average 0.2065 hip to ankle)
LEGSCALE = float(np.mean([sum(v) for v in LL.values()]) / 0.2065)
for _k in ('stride', 'lift', 'bob'): WALK[_k] *= LEGSCALE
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
    return frame(dy=-a['bob'] * (0.5 + 0.5 * np.cos(2 * ph)), roll=a['roll'] * np.sin(ph), yaw=a['yaw'] * np.cos(ph),
                 neck=a['neck'] * np.sin(2 * ph), head=a['head'] * np.sin(2 * ph), tail_yaw=a['tail'] * np.sin(ph), feet=feet, footang=fa)
def frames(): return [stand()] + [walk(i / 16) for i in range(16)]
