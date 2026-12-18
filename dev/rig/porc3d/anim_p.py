# Porcupine animations, 23 frames: 0 standing | 1-16 walk (a quick waddling trot) | 17-22 quill shot (the shot on 20).
# The same machinery as the Rhino and the Palaeoloxodon: planted legs straight, each foot down half the step and swinging
# at the speed planted feet move back, all legs landing and lifting the same distance from their hip/shoulder, feet by
# 2-bone IK in each leg's side plane. The quill fan is its own bone: it bristles (puffs up), flicks, and lags a little
# behind the body's bounce and sway. Pitch: + = nose up.
import numpy as np
from rig_p import *
RUN_N = 16
SOLE = {'nH': 0.030, 'fH': 0.030, 'nF': 0.030, 'fF': 0.030}   # ankle to sole; toe/heel from the ankle (measured)
TOE, HEELZ = 0.100, -0.045
# gaits: body travel per cycle, share of the cycle each foot is down, when each foot lands, swing lift and shape
# the walk: a waddling trot (diagonal pairs a touch apart), the short-legged body rolling and swaying from side to side
WALK = dict(name='walk', stride=0.30, duty=0.5, off={'nH': 0.0, 'fF': 0.04, 'fH': 0.5, 'nF': 0.54},
            curl=30.0, roll=16.0, heel=-6.0, bend=0.010, hipup=0.004, keep=0.6, susp=0.0, flex=0.0, flex_at=0.0, sway=4.0, yaw=2.5)
def up(a): return rx(-a)                       # pitch nose-up by a degrees
REST_ANK = {L: J[L + 'ft'] for L in LEGS}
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
        top = J[L + 'up'][1] + ST_DY
        if L[1] == 'F':
            sh = J[L + 'up'] - J['chest']; a = np.radians(CHEST); top += sh[2] * np.sin(a) + sh[1] * (np.cos(a) - 1)
        need = top - REST_ANK[L][1]; lo, hi = 0.5, 1.5
        for _ in range(40):
            mid = (lo + hi) / 2; lo, hi = (mid, hi) if _len_with(L, mid) < need else (lo, mid)
        LEG_S[L] = (lo + hi) / 2
set_stance(0.0, 0.0)
XCHEST = [0.0]   # extra mid-back bend for the frame being built (the gallop's flexing spine)
def leg_parent(L, Rb, Tb):
    if L[1] == 'F': c = CHEST + XCHEST[0]; return Rb @ up(c), Tb + Rb @ (J['chest'] - J['body']), J['chest'], c
    return Rb, Tb, J['body'], 0.0
def SC(L): return np.diag([1.0, LEG_S[L], 1.0])
STAND_Z = {L: J[L + 'up'][2] for L in LEGS}      # stand: each foot straight under its hip/shoulder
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
    th1 = a_t + a1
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
HIPS = np.array([0.0, -0.19, -0.07]); SPAN = 0.28        # hip to shoulder
SPAN_CH = 0.11                                             # mid-back joint to shoulder
def body_frame(pitch=0.0, roll=0.0, yaw=0.0, dz=0.0, dy=0.0, about=None):
    pitch = pitch + ST_PITCH; dy = dy + ST_DY
    Rb = ry(yaw) @ rz(roll) @ up(pitch); c = HIPS if about is None else np.asarray(about, float)
    Tb = c + Rb @ (J['body'] - c) + np.array([0, dy, dz]); return Rb, Tb
def frame(P, idx, w0, pitch=0, roll=0, yaw=0, dz=0, dy=0, feet=None, folds=None, slides=None, straight=tuple(LEGS),
          head=0, head_yaw=0, head_roll=0, quills=(0.0, 0.0, 0.0, 0.0), chest=0.0, tips=0.0):
    XCHEST[0] = chest
    Rb, Tb = body_frame(pitch, roll, yaw, dz, dy)
    feet = feet or {L: np.array([REST_ANK[L][0], REST_ANK[L][1], STAND_Z[L]]) for L in LEGS}
    R = {'body': Rb}; R.update(legset(Rb, Tb, feet, folds, pitch + ST_PITCH, slides, straight))
    R['chest'] = up(CHEST + chest); R['head'] = ry(head_yaw) @ rz(head_roll) @ up(head - CHEST - chest); XCHEST[0] = 0.0
    # lift: the fan's back end up (deg); puff: bristling (taller, a little wider); sway: yaw; lean: the fan leans forward
    # (+) or back (-), each quill by its height above the fan's root, so the low quills by the ground hardly move
    lift, puff, sway, lean = (tuple(quills) + (0.0,))[:4]
    R['quills'] = ry(sway) @ up(-lift) @ np.array([[1, 0, 0], [0, 1, 0], [0, lean, 1]]) @ np.diag([1 + 0.35 * puff, 1 + puff, 1 + 0.3 * puff])
    R['tips'] = up(-tips)   # + = the quill tips jerk forward (degrees about a pivot 1 m below: ~2 cm per degree)
    W, T = pose(R, root=(0, 0, 0)); d = Tb - T['body']
    for k in T: T[k] = T[k] + d
    return W, T
# ---------------- gaits ----------------
def ease(t): t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)
def fx(a, v): return rx(a) @ np.asarray(v, float)
def corner(L, which): return np.array([0.0, -SOLE[L], TOE if which == 'toe' else HEELZ])
def planted(L, u, G):
    p = (u - G['off'][L]) % 1.0; D = G['duty']; return p < D, (p / D if p < D else (p - D) / (1 - D))
def foot(L, u, G):
    """planted-foot ankle target (world, the body moving along +z) and foot fold at gait phase u"""
    D = G['duty']; E = G['stride'] * D / 2; on, s = planted(L, u, G)
    if not on: s = 1.0 - 1e-9 if s < 0.5 else 0.0
    A = np.array([REST_ANK[L][0], REST_ANK[L][1], J[L + 'up'][2]]) + np.array([0, 0, E - 2 * E * s])
    toe, heel = corner(L, 'toe'), corner(L, 'heel')
    if s < 0.12: f = G['heel'] * (1 - s / 0.12) ** 1.5; return A + heel - fx(f, heel), f
    if s > 0.78: f = G['roll'] * ((s - 0.78) / 0.22) ** 1.6; return A + toe - fx(f, toe), f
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
                if not on: continue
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
    dlen = Lsw - G['bend'] * np.sin(np.pi * v) ** 1.5
    Rp, Tp, Jp, _ = leg_parent(L, Rb, Tb); a_ = np.radians(th)
    tgt = Tp + Rp @ (J[L + 'up'] - Jp) + Rp @ np.array([0, -np.cos(a_) * dlen, np.sin(a_) * dlen])
    fk = [(0.0, f0), (0.25, G['curl']), (0.7, 0.0), (1.0, f1)]
    f = np.interp(v, [q[0] for q in fk], [q[1] for q in fk])
    low = max(-fx(f, c)[1] for c in (corner(L, 'toe'), corner(L, 'heel')))
    if tgt[1] < GROUND + low + 0.003 and 0.02 < v < 0.98: tgt[1] = GROUND + low + 0.003
    return tgt, f, leg_len(L) - Lsw
def cycle(P, idx, w0, u, G, head=0.0, nod=1.5):
    dyg, ptg = solve(G); i = int(round(u * GRID)) % GRID
    Rb, Tb = body_frame(ptg[i], dy=dyg[i])
    feet, folds, slides, straight = {}, {}, {}, []
    for L in LEGS:
        on, v = planted(L, u, G)
        if on: feet[L], folds[L] = foot(L, u, G); straight.append(L)
        else: feet[L], folds[L], slides[L] = swing(L, u, Rb, Tb, G)
    w = 2 * np.pi * u
    roll = G['sway'] * np.sin(w + 0.6); yaw = G['yaw'] * np.sin(w + 1.4)
    # the quill fan lags the body: it dips after each footfall (twice a cycle in a trot) and swings after the sway
    ql = 2.2 * np.sin(2 * w - 0.9); qs = -0.8 * yaw + 1.2 * np.sin(w + 0.2)
    return frame(P, idx, w0, pitch=ptg[i], roll=roll, yaw=yaw, dy=dyg[i], feet=feet, folds=folds, slides=slides,
                 straight=straight, head=head + nod * np.sin(2 * w + 1.0) - 0.7 * (ptg[i] - ptg.mean()),
                 head_yaw=1.5 * np.sin(w) - 0.6 * yaw, head_roll=-0.5 * roll, quills=(ql, 0.0, qs, 0.0))
# ---------------- the frames ----------------
def stand(P, idx, w0): return frame(P, idx, w0)
SHOT_STEPS = [0.12, 0.25, 0.38, 0.55, 0.75]   # the game's lunge (0.32 s, strike at 0.14 s = 44%) lands on frame 20
def shoot(P, idx, w0):
    # quill shot: it hunches and bristles (the fan puffs up and rises), draws back, then snaps forward and flicks the fan
    # (the quill flies), and settles
    # q = (lift, puff, sway, lean): the fan bristles and leans back as it winds up, then whips forward on the shot
    K = [dict(pitch=-1.0, dy=-0.004, dz=-0.006, head=-4, q=(0, 0.08, 0, -0.08), tips=-0.5),   # 17 hunch, quills rising
         dict(pitch=-1.5, dy=-0.007, dz=-0.014, head=-7, q=(0, 0.18, 0, -0.16), tips=-1.2),   # 18 fully bristled, leaning back
         dict(pitch=-0.5, dy=-0.004, dz=-0.004, head=-4, q=(0, 0.16, 0, -0.04), tips=-1.8),   # 19 the whip starts: tips lag
         dict(pitch=1.0, dy=0.002, dz=0.014, head=2, q=(0, 0.10, 0, 0.20), tips=3.2),         # 20 SHOT: every tip jerks forward
         dict(pitch=0.6, dy=0.001, dz=0.008, head=1, q=(0, 0.05, 0, 0.09), tips=-0.8),        # 21 the tips spring back past
         dict(pitch=0.1, dy=0.0, dz=0.002, head=0, q=(0, 0.01, 0, -0.01), tips=0.3)]          # 22 settle
    return [frame(P, idx, w0, pitch=k['pitch'], dy=k['dy'], dz=k['dz'], head=k['head'], quills=k['q'], tips=k['tips']) for k in K]
def frames(P=None, idx=None, w0=None):
    F = [stand(P, idx, w0)]
    for i in range(RUN_N): F.append(cycle(P, idx, w0, i / RUN_N, WALK))
    F += shoot(P, idx, w0)
    return F
