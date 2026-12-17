# Robot Knight animations (12 frames, the game's layout): 0 stand (guard) | 1-8 march | 9 wind-up | 10 swing (the hit) |
# 11 follow-through. Guard: tower shield held out in front on the far arm (face forward, turned a little toward the
# camera so it reads), sword upright in the near hand. March: a heavy armoured walk; feet placed by inverse kinematics
# and planted (each foot tips about its heel or toe edge, so the contact never slides). Swing: the sword is raised back
# over the shoulder, then cuts forward and down across the body as the chest turns into it and the weight shifts forward.
import numpy as np
from rig_k import *
GROUND = -0.4975; SOLE = 0.0671; TOE, HEEL = 0.1045, 0.0507; FOOT_H = SOLE
L1 = np.linalg.norm(J['knL'] - J['hipL']); L2 = np.linalg.norm(J['anL'] - J['knL'])
HIP0 = J['hipL'][1] - J['anL'][1]                       # 0.318: hip above the ankle with straight legs
def ik(dz, dy):
    d = min(np.hypot(dz, dy), L1 + L2 - 1e-4); a = np.degrees(np.arctan2(dz, dy))
    b1 = np.degrees(np.arccos(np.clip((L1 ** 2 + d ** 2 - L2 ** 2) / (2 * L1 * d), -1, 1)))
    b2 = np.degrees(np.arccos(np.clip((L2 ** 2 + d ** 2 - L1 ** 2) / (2 * L2 * d), -1, 1)))
    return a + b1, a - b2
def legrot(a): return rx(-a)
def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def pivot_offset(p):
    r = np.radians(abs(p)); c, s_ = np.cos(r), np.sin(r)
    if p >= 0: return -TOE * (c - 1) + SOLE * s_, TOE * s_ + SOLE * (c - 1)
    return HEEL * (c - 1) - SOLE * s_, HEEL * s_ + SOLE * (c - 1)
def armdir(fwd, out, s):
    f, o = np.radians(fwd), np.radians(out); return np.array([s * np.sin(o), -np.cos(f) * np.cos(o), np.sin(f) * np.cos(o)])
def bladedir(ang, across=0.0):   # ang: degrees from straight up toward the front; across > 0 leans it toward +x (across the body)
    a = np.radians(ang); return nl([across, np.cos(a), np.sin(a)])
def sword_rots(Rc, ua, fa, blade):
    du = Rc @ armdir(*ua, -1); df = Rc @ armdir(*fa, -1); b = Rc @ blade
    return {'uaL': align([-1, 0, 0], du), 'faL': frame_rot([-1, 0, 0], [0, 1, 0], df, b), 'haL': frame_rot([0, 1, 0], [-1, 0, 0], b, df)}
def shield_rots(Rc, ua, face, up=(0, 1, 0)):
    du = Rc @ armdir(*ua, 1); n = Rc @ nl(face); u = Rc @ nl(up)
    return {'uaR': align([1, 0, 0], du), 'faR': frame_rot([0, 0, 1], [0, 1, 0], n, u)}
GUARD_SWORD = ((22, 12), (108, -14), bladedir(-12))
GUARD_SHIELD = ((14, 8), (-0.55, 0, 0.84))    # Ethan: a little off the ground, and he can just see over it
def build(P, lab, feet, hip_h, root_z=0.0, lean=4, twist=0, sword=GUARD_SWORD, shield=GUARD_SHIELD):
    """feet: {'L'/'R': (ankle z on the ground (world, flat-foot), ankle height, pitch)}"""
    Rp = ry(twist * 0.35) @ rx(lean * 0.5); Rc = ry(twist) @ rx(lean)
    R = {'pelvis': Rp, 'chest': Rc, 'head': ry(twist * 0.4) @ rx(lean * 0.3)}
    root = np.array([0, GROUND + FOOT_H + hip_h - J['hipL'][1], root_z])
    for k in 'LR':
        z, up, pitch = feet[k]; dz, du = pivot_offset(pitch)
        hipw = root + PIVOT['pelvis'] + Rp @ (J['hip' + k] - PIVOT['pelvis'])
        th, sh = ik(z + dz - hipw[2], hipw[1] - (GROUND + FOOT_H + up + du))
        R['th' + k] = legrot(th); R['shin' + k] = legrot(sh); R['ft' + k] = rx(pitch)
    R.update(sword_rots(Rc, *sword)); R.update(shield_rots(Rc, *shield))
    return pose(P, lab, R, root=root)
STANCE = {'L': (-0.085, 0, 0), 'R': (0.075, 0, 0)}     # near (sword-side) foot back, shield-side foot forward
STRIDE, DUTY, LIFT = 0.40, 0.62, 0.05
def march_foot(u):
    td, to = STRIDE * DUTY * 0.5, -STRIDE * DUTY * 0.5
    if u < DUTY:
        s = u / DUTY; return td + (to - td) * s, 0.0, -10 * (1 - ease(s / 0.18)) + 20 * ease((s - 0.62) / 0.38)
    v = (u - DUTY) / (1 - DUTY); s = 0.5 - 0.5 * np.cos(np.pi * v)
    return to + (td - to) * s, LIFT * np.sin(np.pi * v), 20 * (1 - v) ** 2 - 10 * ease((v - 0.55) / 0.45)
def frames(P, lab):
    out = [build(P, lab, STANCE, 0.305)]
    for i in range(8):
        u = i / 8; sw = np.sin(2 * np.pi * u)
        feet = {'L': march_foot(u), 'R': march_foot((u + 0.5) % 1)}
        hip = 0.307 + 0.006 * np.cos(4 * np.pi * (u - DUTY / 4))
        s_ = ((22 - 6 * sw, 12), (108 - 5 * sw, -14), bladedir(-12 - 3 * sw))
        out.append(build(P, lab, feet, hip, lean=5, twist=4 * sw, sword=s_))
    # swing: feet planted in the stance; the weight shifts forward as it cuts
    out.append(build(P, lab, STANCE, 0.300, root_z=-0.012, lean=0, twist=-26,
                     sword=((168, 22), (215, 10), bladedir(-125, -0.1)), shield=((14, 6), (-0.6, 0, 0.8))))
    out.append(build(P, lab, STANCE, 0.292, root_z=0.028, lean=10, twist=14,
                     sword=((92, 4), (96, -6), bladedir(96, 0.35)), shield=((24, 10), (-0.5, 0, 0.87))))
    out.append(build(P, lab, STANCE, 0.288, root_z=0.036, lean=13, twist=18,
                     sword=((62, -14), (48, -30), bladedir(148, 0.55)), shield=((28, 12), (-0.5, 0, 0.87))))
    return out
