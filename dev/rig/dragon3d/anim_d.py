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
def _rot_to(u, v):
    u = u / np.linalg.norm(u); v = v / np.linalg.norm(v); w = np.cross(u, v); s = np.linalg.norm(w); c = u @ v
    if s < 1e-9: return np.eye(3)
    return rot(w / s, np.degrees(np.arctan2(s, c)))
# the tail held out straight behind (Ethan: "straighten out its tail"), each bone turned to point the same way, back and a little down
TAIL_DIR = np.array([0.0, -0.22, -1.0])
TIP_KEEP = 0.35   # how much of its bend each bone keeps where the tail hooks up at the tip (a bend of over 30 degrees)
def _unit(v): return v / np.linalg.norm(v)
def _straight_tail():
    """Straight back along TAIL_DIR up to where the tip hooks; the hook is eased to TIP_KEEP of its bend, a gentle flick.
    (Unfolding model B's tight hook flat squashed the tip into a thin, ragged spike.)"""
    S = {}; M = np.eye(3); rest_prev = posed_prev = None; hook = False
    for k in TAILS:
        dn = _unit(TAIL[k] - J[k])
        if rest_prev is not None and np.degrees(np.arccos(np.clip(dn @ rest_prev, -1, 1))) > 30: hook = True
        if not hook: target = _unit(TAIL_DIR)
        else:
            w = np.cross(rest_prev, dn); ang = np.degrees(np.arctan2(np.linalg.norm(w), rest_prev @ dn)) * TIP_KEEP
            target = _rot_to(rest_prev, posed_prev) @ rot(_unit(w), ang) @ rest_prev
        Rk = _rot_to(dn, M.T @ target); S[k] = Rk; M = M @ Rk; rest_prev, posed_prev = dn, target
    return S
STRAIGHT = _straight_tail()
STRAIGHTEN = False   # Ethan: "Put the tail back to its original position" (the model's own tail, still wagging as it walks)
def frame(dy=0.0, dz=0.0, pitch=0.0, roll=0.0, yaw=0.0, chest=0.0, neck=0.0, neck_yaw=0.0, head=0.0, jaw=0.0, tail=0.0, tail_yaw=0.0,
          feet=None, footang=None, wings=None, wag=None, abd=None, footrel=None):
    R = {'Hips': rot((0, 1, 0), yaw) @ rot((0, 0, 1), roll) @ rx(pitch), 'Chest': rx(chest), 'Head': rx(head), 'Jaw': rx(jaw)}
    for i, k in enumerate(NECK): R[k] = rot((0, 1, 0), neck_yaw / 3) @ rx(neck / 3)
    for i, k in enumerate(TAILS): R[k] = rot((0, 1, 0), tail_yaw * (0.6 + 0.15 * i) / len(TAILS) * 2) @ rx(tail / len(TAILS))
    for k, M in (wings or {}).items(): R[k] = M
    if wag is not None:   # straight tail, wagging side to side: a wave down the tail, bigger towards the tip
        for i, k in enumerate(TAILS): R[k] = rot((0, 1, 0), WALK['wag'] * (0.4 + 0.15 * i) * np.sin(wag - 0.55 * i)) @ (STRAIGHT[k] if STRAIGHTEN else np.eye(3))
    O = {'Hips': np.array([0, dy, dz])}; W, T = pose(R, O)
    if feet:
        for l, tgt in feet.items(): par = PARENT[LEGS[l][0]]; R.update(leg_ik(l, W[par], T[par], tgt, (footang or {}).get(l)))
        for l, d in (abd or {}).items(): R[LEGS[l][0]] = rot((0, 0, 1), d) @ R[LEGS[l][0]]   # swing the leg sideways at the shoulder
        for l, d in (footrel or {}).items(): R[LEGS[l][2]] = rx(d)   # the foot's angle to its shin
        W, T = pose(R, O)
    return W, T
def stand_feet():
    """Each pair of feet (front, back) side by side, halfway between where the model has them (model B stands with its near
    front foot a step back, which made that leg over-reach in the walk)."""
    f = {l: LEGJ[l]['c'].copy() for l in LEGJ}
    for a_, b_ in (('nf', 'ff'), ('nh', 'fh')):
        z = (f[a_][2] + f[b_][2]) / 2; f[a_][2] = z; f[b_][2] = z
    return f, dict(FOOT_ANG)
def stand(): f, fa = stand_feet(); return frame(feet=f, footang=fa, wag=0.0)
# a heavy four-legged walk: back foot, then the front foot on the same side (as the Griffin), the body rolling and swaying,
# the neck bobbing and the tail swinging
WALK = dict(stride=0.24, duty=0.68, lift=0.05, bob=0.01, roll=2.5, yaw=2.0, neck=4.0, head=-2.0, tail=6.0, toe=25.0, wag=4.5)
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
                 neck=a['neck'] * np.sin(2 * ph), head=a['head'] * np.sin(2 * ph), wag=ph, feet=feet, footang=fa)
def frames(): return [stand()] + [walk(i / 16) for i in range(16)] + [swipe(i / 16) for i in range(16)]

# ---- flight (model C: wings spread and raised in a shallow V, legs tucked) ----
# A wing beat is a roll of the whole arm about the body's long axis at the shoulder (down = towards the ground), the forearm
# and hand following a little behind so the wing bends at the wrist; on the way up the hand folds back a little to slip
# through the air. Legs stay tucked as in the model.
def rz(d): return rot((0, 0, 1), d)
def wings_pose(arm, fore, hand, sweep=0.0, fold=0.0):
    W = {}
    for side, s in (('Near', 1), ('Far', -1)):
        W[f'{side} wing upper arm'] = rot((0, 1, 0), -s * sweep) @ rz(s * arm)
        W[f'{side} wing forearm'] = rz(s * fore)
        W[f'{side} wing hand'] = rot((0, 1, 0), s * fold) @ rz(s * hand)
        for k in (1, 2, 3): W[f'{side} wing finger {k}'] = rot((0, 1, 0), s * fold * (0.5 + 0.2 * k)) @ rz(s * hand * (1 - 0.15 * k))
    return W
HOVER = dict(up=-38.0, down=88.0, lag=0.12, fore=18.0, hand=22.0, fold=14.0, bob=0.03, pitch=4.0, neck=5.0, tail=8.0)
def beat(q):
    """0..1 over one beat: wing position (0 = fully up, 1 = fully down), the downstroke 45% of the beat"""
    return 0.5 - 0.5 * np.cos(np.pi * q / 0.45) if q < 0.45 else 0.5 + 0.5 * np.cos(np.pi * (q - 0.45) / 0.55)
def hover(t):
    h = HOVER; f = beat(t % 1.0); f2 = beat((t - h['lag']) % 1.0); up = 1.0 if (t % 1.0) >= 0.45 else 0.0
    arm = h['up'] + (h['down'] - h['up']) * f
    fore = h['fore'] * (f2 - f) * 2          # the forearm trails the arm
    hand = h['hand'] * (f2 - f) * 2.5        # and the hand more, so the wing bends at the wrist
    fold = h['fold'] * up * np.sin(np.pi * ((t % 1.0) - 0.45) / 0.55) if up else 0.0
    ph = 2 * np.pi * t
    return frame(dy=-h['bob'] * (f - 0.5), pitch=h['pitch'] * (f - 0.5), neck=h['neck'] * (0.5 - f), head=-h['neck'] * 0.5 * (0.5 - f),
                 tail=h['tail'] * (f - 0.5), tail_yaw=3 * np.sin(ph), wings=wings_pose(arm, fore, hand, fold=fold))
SOAR = dict(arm=16.0, swell=6.0, bank=3.0, tail=6.0, neck=3.0)
def soar(t):
    s = SOAR; ph = 2 * np.pi * t
    return frame(dy=0.008 * np.sin(ph), roll=s['bank'] * np.sin(ph), pitch=1.5 * np.sin(ph + 1.0), neck=s['neck'] * np.sin(ph + 0.6),
                 tail_yaw=s['tail'] * np.sin(ph - 0.8), tail=3 * np.sin(ph + 0.4),
                 wings=wings_pose(s['arm'] + s['swell'] * np.sin(ph), 3 * np.sin(ph - 0.6), 4 * np.sin(ph - 1.2)))
def flight_frames(): return [hover(i / 24) for i in range(24)] + [soar(i / 24) for i in range(24)] + [breath(i / 16) for i in range(16)]

def keyed(K, t):
    ts = [k[0] for k in K]; i = max(0, min(len(K) - 2, int(np.searchsorted(ts, t, 'right')) - 1)); a, b = K[i], K[i + 1]
    u = float(np.clip((t - a[0]) / (b[0] - a[0]), 0, 1)); u = u * u * (3 - 2 * u)
    return {k: a[1].get(k, 0.0) + (b[1].get(k, 0.0) - a[1].get(k, 0.0)) * u for k in set(a[1]) | set(b[1])}

# ---- landed claw swipe (model B): it rises on its back legs, cocks the near front foot up in front of its chest with the claws
# spread, then swats it out, down and across the front of the chest, the body twisting into the blow; the head snarls in ----
SWIPE = [(0.0, dict(abd=0.0)),
         # lift: the paw comes off the ground curling under, the body already rocking back
         (0.12, dict(pitch=-3, chest=-2, neck=-3, head=2, jaw=8, dy=0.006, dz=-0.006, roll=-2, yaw=-3, fz=-0.02, fy=0.05, fr=-40, abd=-4, tail=-2)),
         # up and forward in an arc, the wrist turning back, rearing
         (0.26, dict(pitch=-7, chest=-5, neck=-7, head=4, jaw=14, dy=0.014, dz=-0.012, roll=-4, yaw=-7, fz=0.06, fy=0.13, fr=5, abd=-12, tail=-5)),
         # cocked: reared right back and twisted away, the paw high, the wrist bent back so the claws point up, jaws open
         (0.38, dict(pitch=-11, chest=-8, neck=-10, head=7, jaw=24, dy=0.02, dz=-0.02, roll=-7, yaw=-12, fz=0.1, fy=0.18, fr=40, abd=-22, tail=-8)),
         (0.45, dict(pitch=-12, chest=-9, neck=-11, head=8, jaw=28, dy=0.022, dz=-0.022, roll=-8, yaw=-13, fz=0.11, fy=0.19, fr=50, abd=-25, tail=-9)),
         # the strike, fast: lunging forward, the paw thrown far out, the claws leading, the head driving in with a roar
         (0.5, dict(pitch=0, chest=2, neck=6, head=-4, jaw=34, dy=0.008, dz=0.03, roll=0, yaw=0, fz=0.23, fy=0.12, fr=-10, abd=-6, tail=0)),
         # raking hard down and across the front, the claws hooking in
         (0.56, dict(pitch=4, chest=5, neck=9, head=-6, jaw=26, dy=0.0, dz=0.04, roll=5, yaw=10, fz=0.17, fy=0.04, fr=-25, abd=18, tail=6)),
         # follow through low and well across, the paw curled, twisted round
         (0.65, dict(pitch=5, chest=4, neck=7, head=-4, jaw=12, dz=0.034, roll=6, yaw=13, fz=0.07, fy=0.02, fr=-40, abd=30, tail=8)),
         # gather the paw back under and set it down
         (0.8, dict(pitch=2, chest=2, neck=3, head=-2, jaw=4, dz=0.014, roll=2, yaw=6, fz=0.02, fy=0.035, fr=-25, abd=12, tail=3)),
         (0.92, dict(pitch=0.5, chest=0.5, neck=1, yaw=1.5, fz=0.0, fy=0.012, fr=-8, abd=3)),
         (1.0, dict(abd=0.0))]
def swipe(t):
    """fr turns the paw at the wrist, against the leg's own foot angle (+ bends the wrist back, claws up; - curls the claws under)"""
    k = keyed(SWIPE, t); feet, fa = stand_feet(); s = LEGSCALE
    fz, fy, fr, ab = k.pop('fz', 0.0) * s, k.pop('fy', 0.0) * s, float(k.pop('fr', 0.0)), float(k.pop('abd'))
    feet['nf'] = feet['nf'] + np.array([0, fy, fz]); fa['nf'] = fa['nf'] + np.radians(fr)
    return frame(feet=feet, footang=fa, abd={'nf': ab}, wag=0.0, **k)

# ---- fire breath in flight (model C): gliding, the neck stretched forward and down, the jaws wide, the chest heaving as it
# pours out the fire; a loop ----
BREATH = dict(neck=14.0, head=-6.0, jaw=34.0, pump=3.0)
def breath(t):
    b = BREATH; ph = 2 * np.pi * t; pump = np.sin(2 * ph)
    return frame(dy=0.005 * np.sin(ph), pitch=4 + 1.5 * np.sin(ph), roll=1.5 * np.sin(ph), chest=2 * pump,
                 neck=b['neck'] + b['pump'] * pump, head=b['head'] - b['pump'] * 0.5 * pump, jaw=b['jaw'] + 4 * pump,
                 tail_yaw=4 * np.sin(ph - 0.8), tail=2 * np.sin(ph + 0.4),
                 wings=wings_pose(SOAR['arm'] + 3 * np.sin(ph), 2 * np.sin(ph - 0.6), 3 * np.sin(ph - 1.2)))
