# Gorilla animations, 23 frames: 0 standing | 1-16 knuckle walk | 17-22 smash (the hit on 20).
# The same machinery as the other mammals: feet by 2-bone IK in each limb's side plane, each foot down part of the step
# and swinging at the speed planted feet move back, all limbs landing and lifting the same distance from their own
# hip/shoulder. A gorilla's way: the long arms stay straight when planted (they set the body's pitch), the short legs
# stay bent at their own length (the knees take the motion). Pitch: + = nose up.
import numpy as np
from rig_a import *
RUN_N = 16
SOLE = {'nH': 0.087, 'fH': 0.097, 'nF': 0.137, 'fF': 0.130}   # ankle/wrist to sole/knuckles; toe/heel from it (measured)
REACH = {'nH': 0.0, 'fH': 0.04, 'nF': 0.06, 'fF': 0.15}   # a gorilla plants its fists a little ahead of the shoulders (the
# far arm is posed reaching well forward: planting it under the shoulder twisted it far from its pose and tore the fur)
TOE = {'nH': 0.175, 'fH': 0.22, 'nF': 0.08, 'fF': 0.12}; HEELZ = {'nH': -0.09, 'fH': -0.06, 'nF': -0.05, 'fF': -0.01}
# gaits: body travel per cycle, share of the cycle each foot is down, when each foot lands, swing lift and shape
# the walk: a knuckle walk in lateral sequence (a leg, then the arm on its side), the shoulders rolling and swaying
WALK = dict(name='walk', stride=0.48, duty=0.55, off={'nH': 0.0, 'nF': 0.2, 'fH': 0.5, 'fF': 0.7}, bent=('nH', 'fH'),
            curl=18.0, roll=14.0, heel=-5.0, bend=0.03, hipup=0.012, keep=0.7, susp=0.0, flex=0.0, flex_at=0.0, sway=3.0, yaw=2.2)
def up(a): return rx(-a)                       # pitch nose-up by a degrees
REST_ANK = {L: np.array([J[L + 'ft'][0], GROUND + SOLE[L], J[L + 'ft'][2]]) for L in LEGS}   # planted: sole on the ground (the far fist is posed up off it)
# stance knobs (as the Palaeoloxodon): CHEST lifts the front half at the mid-back joint, front legs stretched to match
ST_PITCH, ST_DY, CHEST = 0.0, 0.0, 0.0
LEG_S = {L: 1.0 for L in LEGS}
def _len_with(L, s):
    S = np.diag([1.0, s, 1.0]); v1 = S @ (J[L + 'lo'] - J[L + 'up']); v2 = S @ (J[L + 'ft'] - J[L + 'lo'])
    return np.hypot(v1[1], v1[2]) + np.hypot(v2[1], v2[2])
def set_stance(chest=None, dy=None):
    """each leg gets the length that stands it straight with its foot under its own hip/shoulder (the model stands
    mid-stride, its legs at different angles, so their straight lengths differ): all four then start at the same give"""
    global CHEST, ST_DY
    if chest is not None: CHEST = chest
    if dy is not None: ST_DY = dy
    for L in LEGS:
        if L[1] == 'H': continue        # the legs keep their own length (they stay bent)
        top = J[L + 'up'][1] + ST_DY
        if L[1] == 'F':
            sh = J[L + 'up'] - J['chest']; a = np.radians(CHEST); top += sh[2] * np.sin(a) + sh[1] * (np.cos(a) - 1)
        need = np.hypot(top - REST_ANK[L][1], REACH[L]); lo, hi = 0.5, 1.5
        for _ in range(40):
            mid = (lo + hi) / 2; lo, hi = (mid, hi) if _len_with(L, mid) < need else (lo, mid)
        LEG_S[L] = (lo + hi) / 2
set_stance(0.0, 0.0)
XCHEST = [0.0]   # extra mid-back bend for the frame being built (the gallop's flexing spine)
SHR = {'nF': 0.0, 'fF': 0.0}   # the shoulders' share of a big arm lift, for the frame being built (degrees, + = forward/up)
def leg_parent(L, Rb, Tb):
    if L[1] == 'F':
        c = CHEST + XCHEST[0]; Rc = Rb @ up(c); Tc = Tb + Rb @ (J['chest'] - J['body'])
        Rs = Rc @ up(SHR[L]); Ts = Tc + Rc @ (J[L + 'sh'] - J['chest'])
        return Rs, Ts, J[L + 'sh'], c + SHR[L]
    return Rb, Tb, J['body'], 0.0
def SC(L): return np.diag([1.0, LEG_S[L], 1.0])
STAND_Z = {L: J[L + 'up'][2] + REACH[L] for L in LEGS}      # stand: each foot under its hip / fist ahead of its shoulder
def leg_len(L):
    v1 = SC(L) @ (J[L + 'lo'] - J[L + 'up']); v2 = SC(L) @ (J[L + 'ft'] - J[L + 'lo']); return np.hypot(v1[1], v1[2]) + np.hypot(v2[1], v2[2])
def straight_slide(L, Rb, Tb, target):
    Rp, Tp, Jp, _ = leg_parent(L, Rb, Tb)
    H = Tp + Rp @ (J[L + 'up'] - Jp); t = Rp.T @ (np.asarray(target, float) - H); r = leg_len(L) - 2e-5
    return t[1] + np.sqrt(max(r * r - t[2] * t[2], 0.0))
MISS = []; LEG_M = {}
def leg_ik(L, Rb, Tb, target, fold=0.0, pitch=0.0, slide=0.0, straight=False):
    """rotations (up, lo, ft) about x so leg L's ankle reaches `target`; `straight`: the leg exactly as long as the
    hip-ankle distance; else `slide` = how much shorter (the change spread along the leg, the hip never slides)"""
    Rp, Tp, Jp, pc = leg_parent(L, Rb, Tb); pitch = pitch + pc
    H = Tp + Rp @ (J[L + 'up'] - Jp); t = Rp.T @ (np.asarray(target, float) - H)
    r0 = leg_len(L); m = (np.hypot(t[1], t[2]) + 1e-5) / r0 if straight else (r0 - slide) / r0
    LEG_M[L] = m
    S = SC(L) @ np.diag([1.0, m, 1.0]); v1 = S @ (J[L + 'lo'] - J[L + 'up']); v2 = S @ (J[L + 'ft'] - J[L + 'lo'])
    l1, l2 = np.hypot(v1[1], v1[2]), np.hypot(v2[1], v2[2])
    ty, tz = t[1], t[2]; D = min(np.hypot(ty, tz), l1 + l2 - 1e-6); D = max(D, abs(l1 - l2) + 1e-6)
    a_t = np.arctan2(tz, -ty)
    a1 = np.arccos(np.clip((l1 ** 2 + D ** 2 - l2 ** 2) / (2 * l1 * D), -1, 1))
    th1 = a_t + BEND[L] * a1                    # knees bend forward, elbows back
    kn = np.array([-np.cos(th1) * l1, np.sin(th1) * l1]); an = np.array([-np.cos(a_t) * D, np.sin(a_t) * D])
    r1 = np.arctan2(v1[2], -v1[1]); r2 = np.arctan2(v2[2], -v2[1])
    th2 = np.arctan2(an[1] - kn[1], -(an[0] - kn[0]))
    A1 = np.degrees(th1 - r1); A2 = np.degrees(th2 - r2) - A1
    MISS.append(max(0.0, np.hypot(ty, tz) - (l1 + l2)))
    Rlo = rx(-A2)
    return {L + 'up': rx(-A1) @ S, L + 'lo': Rlo, L + 'ft': Rlo.T @ np.linalg.inv(S) @ Rlo @ rx(A1 + A2 + pitch) @ rx(fold)}, (A1, A2)
def legset(Rb, Tb, feet, folds=None, pitch=0.0, slides=None, straight=()):
    R = {}
    for L in LEGS:
        r, _ = leg_ik(L, Rb, Tb, feet[L], (folds or {}).get(L, 0.0), pitch, (slides or {}).get(L, 0.0), L in straight); R.update(r)
    return R
HIPS = np.array([0.0, -0.03, -0.17]); SPAN = 0.26        # hip to shoulder
SPAN_CH = 0.11                                             # mid-back joint to shoulder
ARMS = ('nF', 'fF')
BEND = {'nH': 1, 'fH': 1, 'nF': -1, 'fF': -1}
FOOTK = {'nH': 0.3, 'fH': 0.3, 'nF': 1.0, 'fF': 1.0}   # the long hind feet lift nearly flat (a big toe-roll flipped the
# heel up and back between the legs); the fists roll over their knuckles
def body_frame(pitch=0.0, roll=0.0, yaw=0.0, dz=0.0, dy=0.0, about=None):
    pitch = pitch + ST_PITCH; dy = dy + ST_DY
    Rb = ry(yaw) @ rz(roll) @ up(pitch); c = HIPS if about is None else np.asarray(about, float)
    Tb = c + Rb @ (J['body'] - c) + np.array([0, dy, dz]); return Rb, Tb
def frame(P, idx, w0, pitch=0, roll=0, yaw=0, dz=0, dy=0, feet=None, folds=None, slides=None, straight=ARMS,
          head=0, head_yaw=0, head_roll=0, chest=0.0, shoulders=(0.0, 0.0)):
    XCHEST[0] = chest; SHR['nF'], SHR['fF'] = shoulders
    Rb, Tb = body_frame(pitch, roll, yaw, dz, dy)
    feet = feet or {L: np.array([REST_ANK[L][0], REST_ANK[L][1], STAND_Z[L]]) for L in LEGS}
    R = {'body': Rb}; R.update(legset(Rb, Tb, feet, folds, pitch + ST_PITCH, slides, straight))
    R['chest'] = up(CHEST + chest); R['head'] = ry(head_yaw) @ rz(head_roll) @ up(head - CHEST - chest); XCHEST[0] = 0.0
    R['nFsh'] = up(SHR['nF']); R['fFsh'] = up(SHR['fF']); SHR['nF'] = SHR['fF'] = 0.0
    W, T = pose(R, root=(0, 0, 0)); d = Tb - T['body']
    for k in T: T[k] = T[k] + d
    return W, T
# ---------------- gaits ----------------
def ease(t): t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)
def fx(a, v): return rx(a) @ np.asarray(v, float)
def corner(L, which): return np.array([0.0, -SOLE[L], TOE[L] if which == 'toe' else HEELZ[L]])
def planted(L, u, G):
    p = (u - G['off'][L]) % 1.0; D = G['duty']; return p < D, (p / D if p < D else (p - D) / (1 - D))
def foot(L, u, G):
    """planted-foot ankle target (world, the body moving along +z) and foot fold at gait phase u"""
    D = G['duty']; E = G['stride'] * D / 2; on, s = planted(L, u, G)
    if not on: s = 1.0 - 1e-9 if s < 0.5 else 0.0
    A = np.array([REST_ANK[L][0], REST_ANK[L][1], STAND_Z[L]]) + np.array([0, 0, E - 2 * E * s])
    toe, heel = corner(L, 'toe'), corner(L, 'heel')
    if s < 0.12: f = G['heel'] * (1 - s / 0.12) ** 1.5; return A + heel - fx(f, heel), f
    if s > 0.78: f = G['roll'] * FOOTK[L] * ((s - 0.78) / 0.22) ** 1.6; return A + toe - fx(f, toe), f
    return A, 0.0
GRID = 192
def smooth(x, k=4):
    X = np.fft.rfft(x); X[k + 1:] = 0; return np.fft.irfft(X, len(x))
_BODY = {}
def solve(G):
    """per gait: body height and pitch that suit the planted straight legs, smoothed, keeping G['keep'] of the motion"""
    if G['name'] in _BODY: return _BODY[G['name']]
    us = np.arange(GRID) / GRID; dy = np.zeros(GRID); pt = np.zeros(GRID)
    FEET = [{L: foot(L, u, G)[0] for L in LEGS} for u in us]
    for i, u in enumerate(us):
        for _ in range(6):
            Rb, Tb = body_frame(pt[i], dy=dy[i]); acc = {'F': [0, 0], 'H': [0, 0]}
            for L in LEGS:
                on, s_ = planted(L, u, G)
                if not on or L in G.get('bent', ()): continue
                w = min(1.0, s_ / 0.12, (1 - s_) / 0.12) + 0.05
                acc[L[1]][0] += w * straight_slide(L, Rb, Tb, FEET[i][L]); acc[L[1]][1] += w
            sF = acc['F'][0] / acc['F'][1] if acc['F'][1] else 0.0; sH = acc['H'][0] / acc['H'][1] if acc['H'][1] else 0.0
            dy[i] += sH; pt[i] += np.degrees(np.arctan2(sF - sH, SPAN))
    dy, pt = smooth(dy), smooth(pt); k = G['keep']
    dy = dy.mean() + k * (dy - dy.mean()); pt = pt.mean() + k * (pt - pt.mean())
    if G['susp']:   # a gallop rises when all four feet are off the ground (the hind pair's push)
        nd = np.array([sum(planted(L, u, G)[0] for L in LEGS) for u in us]); dy = dy + G['susp'] * smooth((nd == 0).astype(float), 3)
    _BODY[G['name']] = (dy, pt); return dy, pt
def swing(L, u, Rb, Tb, G):
    """swing: a near-straight pillar from the hip, steady from lift-off to touch-down, a touch shorter mid-swing"""
    dyg, ptg = solve(G); on, v = planted(L, u, G); D = G['duty']
    def at(uu):
        i = int(round((uu % 1.0) * GRID)) % GRID; Rb_, Tb_ = body_frame(ptg[i], dy=dyg[i])
        Rp, Tp, Jp, _ = leg_parent(L, Rb_, Tb_); tg, f = foot(L, uu % 1.0, G)
        t = Rp.T @ (tg - (Tp + Rp @ (J[L + 'up'] - Jp))); return np.degrees(np.arctan2(t[2], -t[1])), np.hypot(t[1], t[2]), f
    th0, d0, f0 = at(G['off'][L] + D - 1e-6); th1, d1, f1 = at(G['off'][L] + 1.0)
    th = th0 + (th1 - th0) * v
    Lsw = d0 + (d1 - d0) * v - G['hipup'] * np.sin(np.pi * v) ** 2
    dlen = Lsw - G['bend'] * (0.55 if L in G.get('bent', ()) else 1.0) * np.sin(np.pi * v) ** 1.5   # bent legs: a lower, tucked step
    Rp, Tp, Jp, _ = leg_parent(L, Rb, Tb); a_ = np.radians(th)
    tgt = Tp + Rp @ (J[L + 'up'] - Jp) + Rp @ np.array([0, -np.cos(a_) * dlen, np.sin(a_) * dlen])
    fk = [(0.0, f0), (0.25, G['curl'] * FOOTK[L]), (0.7, 0.0), (1.0, f1)]
    f = np.interp(v, [q[0] for q in fk], [q[1] for q in fk])
    low = max(-fx(f, c)[1] for c in (corner(L, 'toe'), corner(L, 'heel')))
    clear = 0.003 + (0.012 if G.get('sway') else 0.0)   # the body's roll lowers a hip a little: more room under the foot
    if tgt[1] < GROUND + low + clear and 0.02 < v < 0.98: tgt[1] = GROUND + low + clear
    if L in G.get('bent', ()): return tgt, f, 0.0      # a bent leg swings at its own length: the knee lifts the foot
    return tgt, f, leg_len(L) - Lsw
def cycle(P, idx, w0, u, G, head=0.0, nod=1.2):
    dyg, ptg = solve(G); i = int(round(u * GRID)) % GRID
    Rb, Tb = body_frame(ptg[i], dy=dyg[i])
    feet, folds, slides, straight = {}, {}, {}, []
    for L in LEGS:
        on, v = planted(L, u, G)
        if on:
            feet[L], folds[L] = foot(L, u, G)
            if L in G.get('bent', ()): slides[L] = 0.0     # bent legs: their own length, the knee takes it
            else: straight.append(L)
        else: feet[L], folds[L], slides[L] = swing(L, u, Rb, Tb, G)
    w = 2 * np.pi * u
    roll = G['sway'] * np.sin(w + 0.6); yaw = G['yaw'] * np.sin(w + 1.4)
    return frame(P, idx, w0, pitch=ptg[i], roll=roll, yaw=yaw, dy=dyg[i], feet=feet, folds=folds, slides=slides,
                 straight=straight, head=head + nod * np.sin(2 * w + 1.0) - 0.8 * (ptg[i] - ptg.mean()),
                 head_yaw=-0.7 * yaw, head_roll=-0.6 * roll)
# ---------------- the frames ----------------
SMASH_STEPS = [0.12, 0.25, 0.38, 0.55, 0.75]   # the game's lunge (0.32 s, strike at 0.14 s = 44%) lands on frame 20
def arm_at(L, Rb, Tb, th, frac):
    """a fist target off the ground: th degrees from straight down (forward +) at frac of the arm's length"""
    Rp, Tp, Jp, _ = leg_parent(L, Rb, Tb); sh = Tp + Rp @ (J[L + 'up'] - Jp); d = frac * leg_len(L); a = np.radians(th)
    return sh + Rp @ np.array([0, -np.cos(a) * d, np.sin(a) * d])
def smash(P, idx, w0):
    # the gorilla's ground pound: it rocks back on its legs and lifts both fists in front of its chest, then drops forward
    # and slams both fists into the ground in front of it (the hit), the weight coming down on them; then settles back.
    # (An overhead swing tore the shoulders: the arms stay in front, below the shoulders.)
    # (both arms up over the head; the shoulders take part of the lift so the armour and deltoids roll with the arms)
    K = [dict(pitch=8, dz=-0.010, head=-2, nF=(85, 0.84), fF=(75, 0.86), fold=(30, 25), sh=(18, 15)),       # 17 rising, arms swinging up
         dict(pitch=16, dz=-0.020, head=6, nF=(148, 0.82), fF=(142, 0.82), fold=(75, 65), sh=(50, 45)),     # 18 reared up, fists over the head
         dict(pitch=10, dz=-0.004, head=1, nF=(110, 0.85), fF=(100, 0.86), fold=(40, 35), sh=(28, 24)),     # 19 swinging down
         dict(pitch=-5, dz=0.032, head=-8, nF=0.14, fF=0.08, fold=(0, 0), sh=(0, 0)),                        # 20 SLAM: both fists hit the ground
         dict(pitch=-3, dz=0.028, head=-5, nF=0.14, fF=0.08, fold=(0, 0), sh=(0, 0)),                        # 21 the weight on the fists
         dict(pitch=-1, dz=0.010, head=-1, nF=0.04, fF=0.02, fold=(0, 0), sh=(0, 0))]                        # 22 settling back
    out = []
    for k in K:
        Rb, Tb = body_frame(k['pitch'], dz=k['dz']); SHR['nF'], SHR['fF'] = k['sh']   # arm targets from the raised shoulders
        feet = {L: np.array([REST_ANK[L][0], REST_ANK[L][1], STAND_Z[L]]) for L in ('nH', 'fH')}
        slides = {'nH': 0.0, 'fH': 0.0}; straight = []; folds = {}
        for L, fo in zip(ARMS, k['fold']):
            v = k[L]
            if isinstance(v, tuple): feet[L] = arm_at(L, Rb, Tb, *v); slides[L] = 0.0; folds[L] = fo
            else: feet[L] = np.array([REST_ANK[L][0], REST_ANK[L][1], STAND_Z[L] + v]); straight.append(L); folds[L] = 0.0
        out.append(frame(P, idx, w0, pitch=k['pitch'], dz=k['dz'], feet=feet, folds=folds, slides=slides, straight=straight, head=k['head'], shoulders=k['sh']))
    return out
def stand(P, idx, w0):
    feet = {L: np.array([REST_ANK[L][0], REST_ANK[L][1], STAND_Z[L]]) for L in LEGS}
    return frame(P, idx, w0, feet=feet, slides={'nH': 0.0, 'fH': 0.0}, straight=ARMS)
def frames(P=None, idx=None, w0=None):
    F = [stand(P, idx, w0)]
    for i in range(RUN_N): F.append(cycle(P, idx, w0, i / RUN_N, WALK))
    F += smash(P, idx, w0)
    return F
