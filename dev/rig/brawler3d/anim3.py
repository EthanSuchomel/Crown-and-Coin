# Robot Brawler animations v3 (Ethan: "give it an athletic lean forward and ... more of a natural run with the arm
# movements and the legs"). Frames (sheet of 19): 0 stand | 1-12 run | 13-15 near-arm cross | 16-18 far-arm lead jab.
# Run: real running mechanics. Each foot is down for DUTY of the cycle (less than half: both feet leave the ground
# between steps); while down it is placed by inverse kinematics and moves back at one steady speed (STRIDE per cycle),
# so it never slides. In the air the ankle follows a spline through running key positions: push-off behind, heel kicks
# up under the seat, knee drives up in front, foot reaches forward and lands just ahead of the hip. The body leans
# forward, bobs (low in the middle of each step, high in the air), the hips and chest twist against each other, and the
# arms swing from the shoulders, elbows bent, opposite the legs: hand up to the chin in front, elbow back past the hip.
import numpy as np
from rig import *
from anim2 import GROUND, FOOT_H, L1, L2, ik, armdir, GUARD, PUNCH, mix, arm_rots, STAND
RUN_N = 12
STRIDE, DUTY = 0.66, 0.36
HIP0, BOB = 0.318, 0.012
LEAN_P, LEAN_C = 14, 9             # hips tip forward, chest a little more on top
def legrot(a): return rx(-a)
def catmull(pts, t):
    """closed-free Catmull-Rom through pts (list of (z, up, pitch)), t in 0..1 along it"""
    P = np.array(pts, float); n = len(P) - 1; x = min(t * n, n - 1e-9); i = int(x); f = x - i
    p0 = P[max(i - 1, 0)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(i + 2, n)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)
def foot(u):
    """ankle (z from the hip, height above flat-foot level, foot pitch: + toes down) at cycle share u (0 = touchdown)"""
    td, to = STRIDE * DUTY * 0.22, -STRIDE * DUTY * 0.78             # lands a little ahead of the hip, pushes off further back
    if u < DUTY: return to + (td - to) * (1 - u / DUTY), 0.0, (12 * ((u / DUTY - 0.75) / 0.25) if u / DUTY > 0.75 else 0.0)
    v = (u - DUTY) / (1 - DUTY)
    # v3 (Ethan: "have the feet not go up as high"): heights about 60% of v2's (0.10, 0.19, 0.15, 0.07)
    keys = [(to, 0.0, 12), (to - 0.025, 0.06, 32), (-0.05, 0.11, 22), (0.05, 0.09, 4), (td + 0.03, 0.04, -6), (td, 0.0, 0)]
    return tuple(catmull(keys, v))
def run_pose(P, lab, u):
    hip_h = HIP0 - BOB * np.cos(4 * np.pi * (u - DUTY / 2) )           # lowest mid-stance, highest in the air
    sw = np.sin(2 * np.pi * (u - DUTY / 2 + 0.25))                      # +1 when the near leg is furthest forward
    Rp = ry(6 * sw) @ rx(LEAN_P); Rc = ry(-10 * sw) @ rx(LEAN_P + LEAN_C)
    R = {'pelvis': Rp, 'chest': Rc, 'head': ry(-5 * sw) @ rx(LEAN_P * 0.2)}
    root_y = GROUND + FOOT_H + hip_h - J['hipL'][1]
    for k, o in (('L', 0.0), ('R', 0.5)):
        z, up, pitch = foot((u + o) % 1)
        hipw = np.array([0, root_y, 0]) + PIVOT['pelvis'] + Rp @ (J['hip' + k] - PIVOT['pelvis'])
        up = up + 0.09 * np.sin(np.radians(max(pitch, 0)))              # toes down: the ankle rises so the toe stays on the ground
        dy = hipw[1] - (GROUND + FOOT_H + up); th, sh = ik(z - hipw[2], dy)
        R['th' + k] = legrot(th); R['shin' + k] = legrot(sh); R['ft' + k] = rx(pitch - 0)
    # arms: swing from the shoulder opposite the legs (near leg forward -> near arm back); elbows ~90 degrees
    for k, s in (('L', -1), ('R', 1)):
        a = -sw if k == 'L' else sw                                      # +1 = this arm fully forward
        ua_f = -12 + 50 * a                                              # upper arm: 58 forward .. 38 back (relative to the body)
        fa_f = ua_f + 100 + 16 * max(0, -a)                             # forearm: bent ~90, opens a little behind
        out_u, out_f = 10, -6 - 10 * max(0, a)                           # hands come in toward the middle in front
        R.update(arm_rots(Rc, k, (ua_f + (LEAN_P + LEAN_C), out_u), (fa_f + (LEAN_P + LEAN_C), out_f)))   # leaning the chest forward swings its 'down' back: add the lean back
    hip_back = 0.0
    return pose(P, lab, R, root=(0, root_y, 0))
def frames(P, lab):
    from anim2 import build
    F = [build(P, lab, STAND, 0.322)]
    for i in range(RUN_N): F.append(run_pose(P, lab, i / RUN_N))
    for k, tw in (('L', 26), ('R', -16)):
        for e in (0.55, 1.0, 0.4):
            arms = dict(GUARD); arms[k] = (mix(GUARD[k][0], PUNCH[0], e), mix(GUARD[k][1], PUNCH[1], e))
            F.append(build(P, lab, STAND, 0.322 - 0.01 * e, lean=6 + 6 * e, twist=tw * e, arms=arms))
    return F
