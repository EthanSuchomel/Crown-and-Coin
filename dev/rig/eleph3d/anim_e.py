# Palaeoloxodon animations, 34 frames: 0 standing | 1-16 walk | 17-22 stomp (impact 20) | 23-28 tusk toss (impact 26) |
# 29-33 War Trumpet (31 = the trumpet).
# v4 (Ethan: legs straight when the feet are down, and "I like the straight leg walk that the 2d version has": swinging
# legs stay near-straight pillars too; all four legs the same stride, landing and lifting at the same
# places around their hip/shoulder). v3 walk (Ethan: slower steps, move like a real elephant; from Muybridge's 1887 elephant walk plates, two side-on
# videos and Hutchinson et al. 2006/2008): stride per cycle doubled, so at the game's speed each leg steps half as often;
# planted feet now move back exactly at the body's speed (stance excursion = stride x duty: v1/v2 slid); heel lands first,
# the foot rolls onto its toes at lift-off, and in the swing the foot curls right back (sole facing backward: the front
# 'wrist' fold that elephants are known for) before swinging forward and opening out to land. Feet placed by 2-bone IK in each leg's side plane (rotations about the body's x axis only), a planted foot
# moving back at the body's speed (no sliding); lateral-sequence walk (near hind, near front, far hind, far front) with
# three feet down most of the time; feet kept flat on the ground. Pitch: + = nose up.
import numpy as np
from rig_e import *
STRIDE, RUN_N = 0.34, 16                                # body travel per walk cycle; frames per cycle
DUTY = {L: 0.5 for L in ('nH', 'fH', 'nF', 'fF')}        # v9: half on the ground, half swinging: a lifted foot moves forward
# exactly as fast as a planted one moves back (Ethan: "make sure all the legs are moving the same speed"; at 0.72 the
# swing was 5x faster and the back leg 'skipped' forward)
OFF = {'nH': 0.0, 'nF': 0.25, 'fH': 0.5, 'fF': 0.75}     # lateral sequence: near hind, near front, far hind, far front
LIFT = {'nH': 0.040, 'fH': 0.040, 'nF': 0.050, 'fF': 0.050}
CURL = {'nH': 8.0, 'fH': 8.0, 'nF': 10.0, 'fF': 10.0}  # v4: only a small foot tip in the swing (the drawn one's pillar legs)
ROLL, HEEL = 14.0, -6.0                                  # toe-off roll; heel-first landing (toes up)
KICK, BEND, HIPUP = 0.0, 0.008, 0.008                    # swing: no kick back (v9), leg shortening, hip lift (mid-swing)
# v4: planted legs are kept straight (as modelled); the body rises and dips over them (solved per frame, then smoothed)
# and what is left is taken up by the hip/shoulder sliding a little (an elephant's shoulder blade does this)
SOLE = {'nH': 0.057, 'fH': 0.056, 'nF': 0.048, 'fF': 0.048}   # ankle to sole, heel/toe from the ankle (measured)
TOE, HEELZ = 0.075, -0.060
def up(a): return rx(-a)                       # pitch nose-up by a degrees
REST_ANK = {L: J[L + 'ft'] for L in LEGS}
# Stance (Ethan: "adjust the elephants back and head so its more in line with the 2d version. The 3d looks hunched over and
# not tall and intimidating"): the body tilts nose-up ST_PITCH about the hips and stands ST_DY higher on longer legs (each
# leg stretched along its length by LEG_S, the feet kept their size), so the back rises to high shoulders like the
# drawn one; the head is carried HEAD_UP higher, the trunk still hanging straight down. Applies to every frame.
# v8 (Ethan: "The head orientation was fine but ... it looks hunched with the head moved slightly down and the back
# curved"): no whole-body tilt; instead the back bends at the 'chest' joint (mid-back): the front half turns up CHEST
# degrees, straightening the dome into a back that climbs to the shoulders and lifting the head (its angle kept as
# modelled); the front legs are stretched just enough to stay straight and planted.
ST_PITCH, HEAD_UP, ST_DY, CHEST = 0.0, 0.0, 0.0, 12.0
LEG_S = {'nH': 1.0, 'fH': 1.0, 'nF': 1.0, 'fF': 1.0}
TUSK_S = np.diag([1.06, 1.16, 1.12])        # tusk scale from the cuff (across, down, forward)
def set_chest(c):
    global CHEST
    CHEST = c
    for L in ('nF', 'fF'):
        sh = J[L + 'up'] - J['chest']; a = np.radians(c); rise = sh[2] * np.sin(a) + sh[1] * (np.cos(a) - 1)
        v = J[L + 'ft'] - J[L + 'up']; LEG_S[L] = 1 + rise / np.hypot(v[1], v[2])
set_chest(CHEST)
def leg_parent(L, Rb, Tb):
    """frame the leg hangs from: the chest for the front legs, the body for the hind legs"""
    if L[1] == 'F': return Rb @ up(CHEST), Tb + Rb @ (J['chest'] - J['body']), J['chest'], CHEST
    return Rb, Tb, J['body'], 0.0
def SC(L): return np.diag([1.0, LEG_S[L], 1.0])
STAND_Z = {'nH': -0.285, 'fH': -0.285, 'nF': 0.071, 'fF': 0.067}   # stand: hind feet straight under the hips
def leg_len(L):
    v1 = SC(L) @ (J[L + 'lo'] - J[L + 'up']); v2 = SC(L) @ (J[L + 'ft'] - J[L + 'lo']); return np.hypot(v1[1], v1[2]) + np.hypot(v2[1], v2[2])
def straight_slide(L, Rb, Tb, target):
    """hip slide (body up axis) that makes leg L exactly straight with its ankle at `target`"""
    Rp, Tp, Jp, _ = leg_parent(L, Rb, Tb)
    H = Tp + Rp @ (J[L + 'up'] - Jp); t = Rp.T @ (np.asarray(target, float) - H); r = leg_len(L) - 2e-5
    return t[1] + np.sqrt(max(r * r - t[2] * t[2], 0.0))
def leg_ik(L, Rb, Tb, target, fold=0.0, pitch=0.0, slide=0.0, straight=False):
    """rotations (up, lo, ft) about x for leg L so its ankle reaches `target` (world), body at (Rb, Tb).
    v9: the hip no longer slides against the body (that sheared the thigh armour by up to 2 cm, Ethan: "weird stretch on
    the back leg with the armor"); instead the leg is a touch longer or shorter (`slide` = how much shorter; `straight`
    = exactly as long as the hip-ankle distance), the change spread along the leg"""
    Rp, Tp, Jp, pc = leg_parent(L, Rb, Tb); pitch = pitch + pc
    H = Tp + Rp @ (J[L + 'up'] - Jp)
    t = Rp.T @ (np.asarray(target, float) - H)                     # in the frame the leg hangs from
    r0 = leg_len(L); m = (np.hypot(t[1], t[2]) + 1e-5) / r0 if straight else (r0 - slide) / r0
    LEG_M[L] = m
    S = SC(L) @ np.diag([1.0, m, 1.0]); v1 = S @ (J[L + 'lo'] - J[L + 'up']); v2 = S @ (J[L + 'ft'] - J[L + 'lo'])     # the stretched leg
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
    # the stretch S rides on the top bone; the foot undoes it, so the feet keep their size
    Rlo = rx(-A2)
    return {L + 'up': rx(-A1) @ S, L + 'lo': Rlo, L + 'ft': Rlo.T @ np.linalg.inv(S) @ Rlo @ rx(A1 + A2 + pitch) @ rx(fold)}, (A1, A2)
MISS = []
LEG_M = {}
def legset(Rb, Tb, feet, folds=None, pitch=0.0, slides=None, straight=()):
    R = {}
    for L in LEGS:
        r, _ = leg_ik(L, Rb, Tb, feet[L], (folds or {}).get(L, 0.0), pitch, (slides or {}).get(L, 0.0), L in straight); R.update(r)
    return R
HIPS = np.array([0.0, 0.0, -0.275])
def body_frame(pitch=0.0, roll=0.0, yaw=0.0, dz=0.0, dy=0.0, about=None):
    pitch = pitch + ST_PITCH; dy = dy + ST_DY
    Rb = ry(yaw) @ rz(roll) @ up(pitch); c = HIPS if about is None else np.asarray(about, float)
    Tb = c + Rb @ (J['body'] - c) + np.array([0, dy, dz]); return Rb, Tb   # turns about the hips, so the hind legs stay put
def trunk_rot(trunk, side=(0, 0, 0)):
    """the poses give a curl for the trunk's top, middle and bottom third (deg); it is spread over the TN joints as a smoothly
    varying bend per joint (the same total), so the trunk curls in an arc instead of three kinks"""
    k = np.array([0.0, (TN - 1) / 2, TN - 1.0])                # where each third's bend density sits
    per = (TN) / 3.0
    R = {}
    for i, name in enumerate(TRUNK):
        a = np.interp(i, k, np.asarray(trunk, float) / per); s_ = np.interp(i, k, np.asarray(side, float) / per)
        R[name] = rz(s_) @ up(a)
    return R
def frame(P, idx, w0, pitch=0, roll=0, yaw=0, dz=0, dy=0, feet=None, folds=None, slides=None, straight=(), head=0, head_yaw=0, trunk=(0, 0, 0), trunk_side=(0, 0, 0), tail=(0, 0)):
    Rb, Tb = body_frame(pitch, roll, yaw, dz, dy)
    feet = feet or {L: np.array([REST_ANK[L][0], REST_ANK[L][1], STAND_Z[L]]) for L in LEGS}
    R = {'body': Rb}; R.update(legset(Rb, Tb, feet, folds, pitch + ST_PITCH, slides, straight))
    R['chest'] = up(CHEST); R['head'] = ry(head_yaw) @ up(head - CHEST)          # the head keeps its modelled angle
    R['tuskN'] = R['tuskF'] = TUSK_S                                              # longer tusks, grown from the cuffs
    R.update(trunk_rot(trunk, trunk_side))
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
    base = np.array([REST_ANK[L][0], REST_ANK[L][1], J[L + 'up'][2]])   # mid-stance: foot straight under its hip/shoulder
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
    if p < D: return stance(p / D)[0], stance(p / D)[1]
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
GRID = 192
BODY_KEEP = 0.3
def planted(L, u):
    p = (u - OFF[L]) % 1.0; return p < DUTY[L], (p / DUTY[L] if p < DUTY[L] else (p - DUTY[L]) / (1 - DUTY[L]))
def _solve():
    us = np.arange(GRID) / GRID; dy = np.zeros(GRID); pt = np.zeros(GRID)
    FEET = [{L: walk_foot(L, u)[0] for L in LEGS} for u in us]
    for i, u in enumerate(us):                      # body height and pitch that suit the planted legs (faded in/out)
        for _ in range(6):
            Rb, Tb = body_frame(pt[i], dy=dy[i]); acc = {'F': [0, 0], 'H': [0, 0]}
            for L in LEGS:
                on, s_ = planted(L, u)
                if not on: continue
                w = min(1.0, s_ / 0.12, (1 - s_) / 0.12) + 0.05
                sl = straight_slide(L, Rb, Tb, FEET[i][L]); acc[L[1]][0] += w * sl; acc[L[1]][1] += w
            sF = acc['F'][0] / acc['F'][1] if acc['F'][1] else 0.0; sH = acc['H'][0] / acc['H'][1] if acc['H'][1] else 0.0
            dy[i] += sH; pt[i] += np.degrees(np.arctan2(sF - sH, 0.32))
    def smooth(x, k=4):                             # keep the cycle's first k harmonics: an even rise and fall
        X = np.fft.rfft(x); X[k + 1:] = 0; return np.fft.irfft(X, len(x))
    dy, pt = smooth(dy), smooth(pt)
    # Ethan: "lessen the walk bounce for the body and the head": keep only BODY_KEEP of the rise/dip and pitch; the
    # straight legs take up the rest at the hip/shoulder slides
    dy = dy.mean() + BODY_KEEP * (dy - dy.mean()); pt = pt.mean() + BODY_KEEP * (pt - pt.mean())
    SL = np.zeros((GRID, len(LEGS)))
    for i, u in enumerate(us):
        Rb, Tb = body_frame(pt[i], dy=dy[i])
        for j, L in enumerate(LEGS):
            if planted(L, u)[0]: SL[i, j] = straight_slide(L, Rb, Tb, FEET[i][L])
    for j, L in enumerate(LEGS):                     # in the swing the slide eases from lift-off to touch-down
        on = np.array([planted(L, u)[0] for u in us])
        for i in np.nonzero(~on)[0]:
            k0 = i;  k1 = i
            while not on[k0 % GRID]: k0 -= 1
            while not on[k1 % GRID]: k1 += 1
            v = (i - k0) / (k1 - k0); SL[i, j] = SL[k0 % GRID, j] + (SL[k1 % GRID, j] - SL[k0 % GRID, j]) * ease(v)
    return dy, pt, SL
def _ang(L, Rb, Tb, target, slide):
    Rp, Tp, Jp, _ = leg_parent(L, Rb, Tb)
    H = Tp + Rp @ (J[L + 'up'] - Jp + np.array([0, slide, 0])); t = Rp.T @ (np.asarray(target, float) - H)
    return np.degrees(np.arctan2(t[2], -t[1])), np.hypot(t[1], t[2])
def swing_target(L, u, Rb, Tb):
    """swing: the leg stays a near-straight pillar swinging from the hip: kicks back a little past lift-off (the foot
    rises with the angle), swings through with a slight give at the knee, reaches forward to land heel first"""
    dyg, ptg, SL = _BODY; on, v = planted(L, u); j = LEGS.index(L); D = DUTY[L]
    def at(uu):
        i = int(round((uu % 1.0) * GRID)) % GRID; Rb_, Tb_ = body_frame(ptg[i], dy=dyg[i])
        tg, f = walk_foot(L, uu % 1.0); return _ang(L, Rb_, Tb_, tg, 0.0) + (f,)
    th0, d0, f0 = at(OFF[L] + D - 1e-6); th1, d1, f1 = at(OFF[L] + 1.0)
    th = th0 + (th1 - th0) * v                       # v9: steady swing, as fast as the planted feet move back
    Lsw = d0 + (d1 - d0) * v - HIPUP * np.sin(np.pi * v) ** 2       # the leg's length in the swing (a touch shorter)
    dlen = Lsw - BEND * np.sin(np.pi * v) ** 1.5                     # and a slight give at the knee
    Rp, Tp, Jp, _ = leg_parent(L, Rb, Tb)
    H = Tp + Rp @ (J[L + 'up'] - Jp); a_ = np.radians(th)
    tgt = H + Rp @ np.array([0, -np.cos(a_) * dlen, np.sin(a_) * dlen])
    fk = [(0.0, f0), (0.25, CURL[L]), (0.7, 0.0), (1.0, f1)]
    f = np.interp(v, [q[0] for q in fk], [q[1] for q in fk])
    low = max(-fx(f, c)[1] for c in (corner(L, 'toe'), corner(L, 'heel')))
    if tgt[1] < GROUND + low + 0.003 and 0.02 < v < 0.98: tgt[1] = GROUND + low + 0.003   # never through the ground
    return tgt, f, leg_len(L) - Lsw
_BODY = None
def walk(P, idx, w0, u):
    global _BODY
    if _BODY is None: _BODY = _solve()
    dyg, ptg, SL = _BODY; i = int(round(u * GRID)) % GRID
    Rb, Tb = body_frame(ptg[i], dy=dyg[i])
    feet, folds, slides, straight = {}, {}, {}, []
    for j, L in enumerate(LEGS):
        on, v = planted(L, u)
        if on: feet[L], folds[L] = walk_foot(L, u); straight.append(L)
        else: feet[L], folds[L], slides[L] = swing_target(L, u, Rb, Tb)
    w = 2 * np.pi * u
    return frame(P, idx, w0, pitch=ptg[i], dy=dyg[i], feet=feet, folds=folds, slides=slides, straight=straight,
                 head=-1.0 + 0.4 * np.sin(2 * w + 1.0) - 0.7 * (ptg[i] - ptg.mean()), head_yaw=0.8 * np.sin(w),
                 trunk=(4 * np.sin(w - 0.8), 7 * np.sin(w - 1.5), 10 * np.sin(w - 2.2)),
                 trunk_side=(2.5 * np.sin(w - 0.6), 4 * np.sin(w - 1.2), 6 * np.sin(w - 1.8)),
                 tail=(6 * np.sin(w), 12 * np.sin(w + 1.0)))
STAND = dict()
def stand(P, idx, w0): return frame(P, idx, w0, trunk=(0, 0, 0))
def stomp_keys():
    # heads in 17, 20, 21 raised (v10) so the longer tusks stay ~1.3 cm off the ground
    nF0 = np.array([REST_ANK['nF'][0], REST_ANK['nF'][1], STAND_Z['nF']])
    K = [  # pitch, dy, near-front ankle offset (dy, dz), head, trunk(3), tail
        dict(pitch=-2, dy=-0.006, nf=(0, 0), head=3.5, trunk=(-4, -6, -8), tail=(0, 0)),             # 13 weight forward, head down
        dict(pitch=6, dy=0.0, nf=(0.05, 0.025), head=6, trunk=(8, 14, 18), tail=(8, 0)),             # 14 rearing, near foot up
        dict(pitch=10, dy=0.004, nf=(0.10, 0.045), head=12, trunk=(14, 26, 34), tail=(14, 0)),        # 15 top: foot high, trunk up
        dict(pitch=-3, dy=-0.008, nf=(0.0, 0.05), head=6.5, trunk=(-6, -10, -12), tail=(-4, 0)),       # 16 STOMP: foot slammed down ahead
        dict(pitch=-1, dy=-0.004, nf=(0.0, 0.05), head=0, trunk=(2, 4, 6), tail=(2, 0)),             # 17 recoil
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
    # v10: wind-up heads raised (23 +7, 24 +14.5 deg) so the longer tusks skim ~1.4 cm over the ground
    # the tusks almost touch the ground as modelled, so the wind-up dips the head only a little: the body sinks onto
    # its front legs and draws back, then the head sweeps the tusks up hard (the drawn Palaeoloxodon's toss)
    K = [dict(pitch=-2, dy=-0.010, dz=-0.010, head=4, trunk=(-8, -12, -16)),     # 19 sinking, trunk curled back
         dict(pitch=-4, dy=-0.016, dz=-0.018, head=10.5, trunk=(-12, -18, -24)),    # 20 coiled low on the front legs
         dict(pitch=-1, dy=-0.008, dz=0.0, head=6, trunk=(-2, 0, 4)),             # 21 lunging, head starting up
         dict(pitch=4, dy=0.0, dz=0.014, head=26, trunk=(14, 24, 32)),            # 22 TOSS: tusks swept up
         dict(pitch=3, dy=0.0, dz=0.010, head=18, trunk=(10, 16, 22)),            # 23 holding up
         dict(pitch=0, dy=-0.002, dz=0.002, head=4, trunk=(2, 3, 4))]             # 24 settling
    return [frame(P, idx, w0, pitch=k['pitch'], dy=k['dy'], dz=k['dz'], head=k['head'], trunk=k['trunk']) for k in K]
def trumpet(P, idx, w0):
    # War Trumpet (the Mammals' special move): head thrown back, trunk swung up and curled over, tusks raised, tail out;
    # the drawn one's trumpet pose. 29 raising, 30 rising, 31 TRUMPET, 32 trunk tip flicks, 33 lowering
    # trunk (top, middle, bottom third): the base swings it up, the tip curls back tighter (the drawn pose)
    K = [dict(pitch=1.5, head=14, trunk=(38, 12, 12), tail=(10, 0)),
         dict(pitch=3.5, head=34, trunk=(74, 22, 30), tail=(20, 0)),
         dict(pitch=5.0, head=50, trunk=(98, 26, 56), tail=(28, 0)),
         dict(pitch=5.0, head=51, trunk=(100, 30, 72), tail=(30, 4)),
         dict(pitch=2.0, head=18, trunk=(32, 14, 12), tail=(12, 0))]
    return [frame(P, idx, w0, pitch=k['pitch'], head=k['head'], trunk=k['trunk'], tail=k['tail']) for k in K]
TRUMPET_N = 5
def frames(P=None, idx=None, w0=None):
    F = [stand(P, idx, w0)]
    for i in range(RUN_N): F.append(walk(P, idx, w0, i / RUN_N))
    F += stomp(P, idx, w0); F += toss(P, idx, w0); F += trumpet(P, idx, w0)
    return F
