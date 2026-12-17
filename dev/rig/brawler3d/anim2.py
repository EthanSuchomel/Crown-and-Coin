# Robot Brawler animations v2: the legs are placed by inverse kinematics from scripted foot paths, so a planted foot never
# slides (on the ground it moves back at one steady speed: STRIDE per run cycle, which the game uses to match the ground).
# Frames (sheet of 17): 0 stand (fists up) | 1-10 run | 11-13 near-arm cross | 14-16 far-arm lead jab
import numpy as np
from rig import *
GROUND = -0.427; FOOT_H = -0.380 - GROUND        # ankle height above the ground with the foot flat
L1 = np.linalg.norm(J['knL'] - J['hipL']); L2 = np.linalg.norm(J['anL'] - J['knL'])
STRIDE, DUTY, LIFT = 0.58, 0.48, 0.11             # body travel per run cycle (2 steps), share of the cycle a foot is down, foot lift
def legrot(a): return rx(-a)
def nl(v): return v / np.linalg.norm(v)
def ik(dz, dy):
    """ankle at (dz forward, dy down from the hip): thigh and shin angles (degrees forward of straight down), knee forward"""
    d = min(np.hypot(dz, dy), L1 + L2 - 1e-4); a = np.degrees(np.arctan2(dz, dy))
    b1 = np.degrees(np.arccos((L1 ** 2 + d ** 2 - L2 ** 2) / (2 * L1 * d))); b2 = np.degrees(np.arccos((L2 ** 2 + d ** 2 - L1 ** 2) / (2 * L2 * d)))
    return a + b1, a - b2
def armdir(fwd, out, s):
    f, o = np.radians(fwd), np.radians(out); return np.array([s * np.sin(o), -np.cos(f) * np.cos(o), np.sin(f) * np.cos(o)])
GUARD = {'L': ((28, 16), (160, -14)), 'R': ((46, 12), (140, -6))}    # near (L) = rear hand at the chin, far (R) = lead hand out front
PUNCH = ((86, -4), (90, -6))
def mix(a, b, e): return tuple(np.array(a) * (1 - e) + np.array(b) * e)
def arm_rots(Rc, k, ua, fa):
    s = -1 if k == 'L' else 1; t = np.array([s, 0, 0.0]); Ru = align(t, Rc @ armdir(*ua, s)); Rf = align(t, Rc @ armdir(*fa, s))
    return {'ua' + k: Ru, 'fa' + k: Rf, 'ha' + k: Rf}
def build(P, lab, feet, hip_h, lean=6, twist=0, arms=None):
    """feet: {'L': (ankle z from the hip, ankle height above its flat-foot height, foot pitch)}; hip_h: hip above the ankle-flat line"""
    Rc = ry(twist) @ rx(lean); R = {'pelvis': ry(twist * 0.3), 'chest': Rc, 'head': ry(twist * 0.3) @ rx(lean * 0.3)}
    for k in 'LR':
        z, up, pitch = feet[k]; th, sh = ik(z, hip_h - up); R['th' + k] = legrot(th); R['shin' + k] = legrot(sh); R['ft' + k] = rx(pitch)
        ua, fa = (arms or GUARD)[k]; R.update(arm_rots(Rc, k, ua, fa))
    root_y = GROUND + FOOT_H + hip_h - J['hipL'][1]
    return pose(P, lab, R, root=(0, root_y, 0))
STAND = {'L': (-0.085, 0, 0), 'R': (0.075, 0, 0)}
def foot_path(u):
    """u: 0..1 through the cycle; down for the first DUTY share, moving back steadily; then up and forward in an arc"""
    half = STRIDE * DUTY / 2
    if u < DUTY: return half - STRIDE * u, 0.0, 0.0            # back at STRIDE per cycle (the body's speed)
    v = (u - DUTY) / (1 - DUTY); s = 0.5 - 0.5 * np.cos(np.pi * v)
    return -half + 2 * half * s, LIFT * np.sin(np.pi * v), 24 * np.sin(np.pi * v) * (1 - v)   # toes dip after lift-off
def frames(P, lab):
    F = [build(P, lab, STAND, 0.322)]
    for i in range(10):
        u = i / 10; feet = {'L': foot_path(u % 1), 'R': foot_path((u + 0.5) % 1)}
        hip = 0.312 - 0.012 * np.cos(4 * np.pi * (u - 0.14))          # dips just after each foot lands
        sw = np.sin(2 * np.pi * (u - DUTY / 2))                     # near leg forward -> far arm forward
        armL = mix(((14, 14), (128, -8)), ((58, 14), (168, -8)), 0.5 - 0.5 * sw)
        armR = mix(((14, 14), (128, -10)), ((58, 14), (168, -10)), 0.5 + 0.5 * sw)
        F.append(build(P, lab, feet, hip, lean=12, twist=-8 * sw, arms={'L': armL, 'R': armR}))
    for k, tw in (('L', 26), ('R', -16)):
        for e in (0.55, 1.0, 0.4):
            arms = dict(GUARD); arms[k] = (mix(GUARD[k][0], PUNCH[0], e), mix(GUARD[k][1], PUNCH[1], e))
            F.append(build(P, lab, STAND, 0.322 - 0.01 * e, lean=6 + 6 * e, twist=tw * e, arms=arms))
    return F
