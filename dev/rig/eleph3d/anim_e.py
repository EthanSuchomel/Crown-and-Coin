# Palaeoloxodon animations, 29 frames: 0 standing | 1-16 walk | 17-22 stomp (impact 20) | 23-28 tusk toss (impact 26).
# v3 walk (Ethan: slower steps, move like a real elephant; from Muybridge's 1887 elephant walk plates, two side-on
# videos and Hutchinson et al. 2006/2008): stride per cycle doubled, so at the game's speed each leg steps half as often;
# planted feet now move back exactly at the body's speed (stance excursion = stride x duty: v1/v2 slid); heel lands first,
# the foot rolls onto its toes at lift-off, and in the swing the foot curls right back (sole facing backward: the front
# 'wrist' fold that elephants are known for) before swinging forward and opening out to land. Feet placed by 2-bone IK in each leg's side plane (rotations about the body's x axis only), a planted foot
# moving back at the body's speed (no sliding); lateral-sequence walk (near hind, near front, far hind, far front) with
# three feet down most of the time; feet kept flat on the ground. Pitch: + = nose up.
import numpy as np
from rig_e import *
STRIDE, RUN_N = 0.34, 16                                # body travel per walk cycle; frames per cycle
DUTY = {'nH': 0.68, 'fH': 0.68, 'nF': 0.72, 'fF': 0.72}  # forelimbs on the ground longer than hindlimbs (Hutchinson 2006)
OFF = {'nH': 0.0, 'nF': 0.25, 'fH': 0.5, 'fF': 0.75}     # lateral sequence: near hind, near front, far hind, far front
LIFT = {'nH': 0.040, 'fH': 0.040, 'nF': 0.050, 'fF': 0.050}
CURL = {'nH': 62.0, 'fH': 62.0, 'nF': 85.0, 'fF': 85.0}  # foot curled back in the swing (deg)
ROLL, HEEL = 28.0, -10.0                                 # toe-off roll; heel-first landing (toes up)
BODY_DY = -0.026                                         # body a little lower: legs reach the longer strides
SOLE = {'nH': 0.057, 'fH': 0.056, 'nF': 0.048, 'fF': 0.048}   # ankle to sole, heel/toe from the ankle (measured)
TOE, HEELZ = 0.075, -0.060
def up(a): return rx(-a)                       # pitch nose-up by a degrees
REST_ANK = {L: J[L + 'ft'] for L in LEGS}
STAND_Z = {'nH': -0.285, 'fH': -0.285, 'nF': 0.071, 'fF': 0.067}   # stand: hind feet straight under the hips
def leg_ik(L, Rb, Tb, target, fold=0.0, pitch=0.0):
    """rotations (up, lo, ft) about x for leg L so its ankle reaches `target` (world), body at (Rb, Tb)"""
    H = Tb + Rb @ (J[L + 'up'] - J['body'])
    t = Rb.T @ (np.asarray(target, float) - H)                     # in the body frame
    v1 = J[L + 'lo'] - J[L + 'up']; v2 = J[L + 'ft'] - J[L + 'lo']
    l1, l2 = np.hypot(v1[1], v1[2]), np.hypot(v2[1], v2[2])
    ty, tz = t[1], t[2]; D = min(np.hypot(ty, tz), l1 + l2 - 1e-6); D = max(D, abs(l1 - l2) + 1e-6)
    a_t = np.arctan2(tz, -ty)                                       # angle of the target from straight down (+ = forward)
    a1 = np.arccos(np.clip((l1 ** 2 + D ** 2 - l2 ** 2) / (2 * l1 * D), -1, 1))
    th1 = a_t + a1                                                  # knee forward of the hip-ankle line
    kn = np.array([-np.cos(th1) * l1, np.sin(th1) * l1])            # knee (y, z) from the hip
    an = np.array([-np.cos(a_t) * D, np.sin(a_t) * D])
    r1 = np.arctan2(v1[2], -v1[1]); r2 = np.arctan2(v2[2], -v2[1])
    th2 = np.arctan2(an[1] - kn[1], -(an[0] - kn[0]))
    A1 = np.degrees(th1 - r1); A2 = np.degrees(th2 - r2) - A1      # forward swing = rotate the foot end +z
    # rx(+a) swings a downward bone backward (toward -z), so a forward swing A is rx(-A); the foot turns back by the
    # leg's total swing plus the body's pitch so it stays level, then by `fold` (+ = heel up, sole turned backward)
    MISS.append(max(0.0, np.hypot(ty, tz) - (l1 + l2)))
    return {L + 'up': rx(-A1), L + 'lo': rx(-A2), L + 'ft': rx(A1 + A2 + pitch) @ rx(fold)}, (A1, A2)
MISS = []
def legset(Rb, Tb, feet, folds=None, pitch=0.0):
    R = {}
    for L in LEGS:
        r, _ = leg_ik(L, Rb, Tb, feet[L], (folds or {}).get(L, 0.0), pitch); R.update(r)
    return R
HIPS = np.array([0.0, 0.0, -0.275])
def body_frame(pitch=0.0, roll=0.0, yaw=0.0, dz=0.0, dy=0.0, about=None):
    Rb = ry(yaw) @ rz(roll) @ up(pitch); c = HIPS if about is None else np.asarray(about, float)
    Tb = c + Rb @ (J['body'] - c) + np.array([0, dy, dz]); return Rb, Tb   # turns about the hips, so the hind legs stay put
def frame(P, idx, w0, pitch=0, roll=0, yaw=0, dz=0, dy=0, feet=None, folds=None, head=0, head_yaw=0, trunk=(0, 0, 0), trunk_side=(0, 0, 0), tail=(0, 0)):
    Rb, Tb = body_frame(pitch, roll, yaw, dz, dy)
    feet = feet or {L: np.array([REST_ANK[L][0], REST_ANK[L][1], STAND_Z[L]]) for L in LEGS}
    R = {'body': Rb}; R.update(legset(Rb, Tb, feet, folds, pitch))
    R['head'] = ry(head_yaw) @ up(head)
    R['trunk1'] = rz(trunk_side[0]) @ up(trunk[0]); R['trunk2'] = rz(trunk_side[1]) @ up(trunk[1]); R['trunk3'] = rz(trunk_side[2]) @ up(trunk[2])
    R['tail'] = ry(tail[1]) @ up(tail[0])
    W, T = pose(R, root=(0, 0, 0))
    # pose() starts the body at J['body']; move it to Tb
    d = Tb - T['body']
    for k in T: T[k] = T[k] + d
    return W, T
# ---------------- the frames ----------------
def ease(t): t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)
def fx(a, v): return rx(a) @ np.asarray(v, float)
def corner(L, which): return np.array([0.0, -SOLE[L], TOE if which == 'toe' else HEELZ])
def walk_foot(L, u):
    """ankle target (world) and foot fold for leg L at walk phase u (0..1); the body is moving along +z"""
    D = DUTY[L]; E = STRIDE * D / 2; p = (u - OFF[L]) % 1.0
    base = np.array([REST_ANK[L][0], REST_ANK[L][1], STAND_Z[L]])
    toe, heel = corner(L, 'toe'), corner(L, 'heel')
    def planted(s):                                  # flat-foot ankle at stance share s (moves back at body speed)
        return base + np.array([0, 0, E - 2 * E * s])
    def stance(s):
        A = planted(s)
        if s < 0.12:                                 # heel strike: toes up, rolling flat about the heel
            f = HEEL * (1 - s / 0.12) ** 1.5; return A + heel - fx(f, heel), f
        if s > 0.78:                                 # heel lifts, the foot rolls onto its toes
            f = ROLL * ((s - 0.78) / 0.22) ** 1.6; return A + toe - fx(f, toe), f
        return A, 0.0
    if p < D: return stance(p / D)
    v = (p - D) / (1 - D)
    a0, f0 = stance(1.0 - 1e-9); a1, f1 = stance(0.0)
    e = ease(min(1.0, v * 1.08))                     # forward: slow out of the toe-off, reaching early
    pos = a0 + (a1 - a0) * e
    # foot fold: keeps curling back after lift-off, opens out in the second half, lands heel first
    k = [(0.0, f0), (0.32, CURL[L]), (0.62, 25.0), (0.84, 0.0), (1.0, f1)]
    f = np.interp(v, [q[0] for q in k], [q[1] for q in k])
    lift = LIFT[L] * np.sin(np.pi * v) ** 0.9
    pos = pos + np.array([0, lift, 0])
    low = max(-fx(f, c)[1] for c in (toe, heel, np.array([0, -0.02, TOE]), np.array([0, -0.02, HEELZ])))
    need = GROUND + low + 0.004
    if 0.05 < v < 0.95: pos[1] = max(pos[1], need)
    return pos, f
def walk(P, idx, w0, u):
    feet, folds = {}, {}
    for L in LEGS: feet[L], folds[L] = walk_foot(L, u)
    w = 2 * np.pi * u
    bob = 0.003 * np.cos(2 * w)                       # highest over the planted legs, lowest as weight changes
    return frame(P, idx, w0, pitch=0.7 * np.sin(2 * w + 0.4), dy=BODY_DY + bob, feet=feet, folds=folds,
                 head=-1.0 + 1.6 * np.sin(2 * w + 1.0), head_yaw=1.5 * np.sin(w),
                 trunk=(4 * np.sin(w - 0.8), 7 * np.sin(w - 1.5), 10 * np.sin(w - 2.2)),
                 trunk_side=(2.5 * np.sin(w - 0.6), 4 * np.sin(w - 1.2), 6 * np.sin(w - 1.8)),
                 tail=(6 * np.sin(w), 12 * np.sin(w + 1.0)))
STAND = dict()
def stand(P, idx, w0): return frame(P, idx, w0, trunk=(0, 0, 0))
def stomp_keys():
    nF0 = np.array([REST_ANK['nF'][0], REST_ANK['nF'][1], STAND_Z['nF']])
    K = [  # pitch, dy, near-front ankle offset (dy, dz), head, trunk(3), tail
        dict(pitch=-2, dy=-0.006, nf=(0, 0), head=-2, trunk=(-4, -6, -8), tail=(0, 0)),             # 13 weight forward, head down
        dict(pitch=6, dy=0.0, nf=(0.05, 0.025), head=6, trunk=(8, 14, 18), tail=(8, 0)),             # 14 rearing, near foot up
        dict(pitch=10, dy=0.004, nf=(0.10, 0.045), head=12, trunk=(14, 26, 34), tail=(14, 0)),        # 15 top: foot high, trunk up
        dict(pitch=-3, dy=-0.008, nf=(0.0, 0.05), head=-3, trunk=(-6, -10, -12), tail=(-4, 0)),       # 16 STOMP: foot slammed down ahead
        dict(pitch=-1, dy=-0.004, nf=(0.0, 0.05), head=-3, trunk=(2, 4, 6), tail=(2, 0)),             # 17 recoil
        dict(pitch=0, dy=-0.001, nf=(0.0, 0.02), head=-1, trunk=(0, 1, 2), tail=(0, 0)),              # 18 settle
    ]
    return K, nF0
def stomp(P, idx, w0):
    K, nF0 = stomp_keys(); out = []
    for k in K:
        feet = {L: np.array([REST_ANK[L][0], REST_ANK[L][1], STAND_Z[L]]) for L in LEGS}
        feet['nF'] = nF0 + np.array([0, k['nf'][0], k['nf'][1]])
        folds = {'nF': -25 if k['nf'][0] > 0.05 else 0}
        out.append(frame(P, idx, w0, pitch=k['pitch'], dy=k['dy'], feet=feet, folds=folds, head=k['head'], trunk=k['trunk'], tail=k['tail']))
    return out
def toss(P, idx, w0):
    # the tusks almost touch the ground as modelled, so the wind-up dips the head only a little: the body sinks onto
    # its front legs and draws back, then the head sweeps the tusks up hard (the drawn Palaeoloxodon's toss)
    K = [dict(pitch=-2, dy=-0.010, dz=-0.010, head=-3, trunk=(-8, -12, -16)),     # 19 sinking, trunk curled back
         dict(pitch=-4, dy=-0.016, dz=-0.018, head=-4, trunk=(-12, -18, -24)),    # 20 coiled low on the front legs
         dict(pitch=-1, dy=-0.008, dz=0.0, head=6, trunk=(-2, 0, 4)),             # 21 lunging, head starting up
         dict(pitch=4, dy=0.0, dz=0.014, head=26, trunk=(14, 24, 32)),            # 22 TOSS: tusks swept up
         dict(pitch=3, dy=0.0, dz=0.010, head=18, trunk=(10, 16, 22)),            # 23 holding up
         dict(pitch=0, dy=-0.002, dz=0.002, head=4, trunk=(2, 3, 4))]             # 24 settling
    return [frame(P, idx, w0, pitch=k['pitch'], dy=k['dy'], dz=k['dz'], head=k['head'], trunk=k['trunk']) for k in K]
def frames(P=None, idx=None, w0=None):
    F = [stand(P, idx, w0)]
    for i in range(RUN_N): F.append(walk(P, idx, w0, i / RUN_N))
    F += stomp(P, idx, w0); F += toss(P, idx, w0)
    return F
