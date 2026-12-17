# Robot Archer animations, the game's 12 frames: 0 standing | 1-8 run | 9 aimed | 10 firing | 11 recoiling.
# Run: the feet are placed by inverse kinematics while down and move back at one steady speed (STRIDE per cycle), so they
# don't slide; heel strike, roll, push-off on the toes; in the air the ankle follows a spline. Light forward lean, a bob,
# hips and chest twisting against each other; the arms carry the cannons forward at the hip and swing a little against
# the legs. The cannon on each hand is turned to run along its forearm (in the T-pose it sticks out square to it), so
# the arms read as arm-cannons, as on the drawn Archer.
import numpy as np
from rig_a import *
RUN_N, STRIDE, DUTY = 8, 0.62, 0.40
HIP0, BOB, LEAN_P, LEAN_C = 0.378, 0.010, 7, 4
def ik(dz, dy):
    d = min(np.hypot(dz, dy), L1 + L2 - 1e-4); a = np.degrees(np.arctan2(dz, dy))
    b1 = np.degrees(np.arccos(np.clip((L1 ** 2 + d ** 2 - L2 ** 2) / (2 * L1 * d), -1, 1)))
    b2 = np.degrees(np.arccos(np.clip((L2 ** 2 + d ** 2 - L1 ** 2) / (2 * L2 * d), -1, 1)))
    return a + b1, a - b2
def legrot(a): return rx(-a)
def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def catmull(pts, t):
    P = np.array(pts, float); n = len(P) - 1; x = min(t * n, n - 1e-9); i = int(x); f = x - i
    p0 = P[max(i - 1, 0)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(i + 2, n)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)
def pivot_offset(p):
    r = np.radians(abs(p)); c, s_ = np.cos(r), np.sin(r)
    if p >= 0: return -TOE * (c - 1) + SOLE * s_, TOE * s_ + SOLE * (c - 1)
    return HEEL * (c - 1) - SOLE * s_, HEEL * s_ + SOLE * (c - 1)
def foot(u):
    td, to = STRIDE * DUTY * 0.30, -STRIDE * DUTY * 0.70
    if u < DUTY:
        s = u / DUTY; return to + (td - to) * (1 - s), 0.0, -12 * (1 - ease(s / 0.15)) + 28 * ease((s - 0.55) / 0.45) ** 1.3
    v = (u - DUTY) / (1 - DUTY)
    keys = [(to, 0.0, 28), (to - 0.02, 0.05, 34), (-0.06, 0.09, 18), (0.06, 0.075, 0), (td + 0.03, 0.03, -10), (td, 0.0, -12)]
    return tuple(catmull(keys, v))
def armdir(fwd, out, s):   # fwd: degrees forward of straight down; out: degrees out to this arm's side
    f, o = np.radians(fwd), np.radians(out); return np.array([s * np.sin(o), -np.cos(f) * np.cos(o), np.sin(f) * np.cos(o)])
# v6 (Ethan: "adjust where the wrists are they are too far up they need to be brought down the arm so the canons dont
# look bent"): measured from the model (cannon_geo.py). The cannon's true axis (its muzzle disc's normal) is ~60 degrees
# off the forearm, not the ~85 degrees v5 assumed, so v5 left each cannon ~25 degrees off its forearm; and v5's wrist
# (|x| 0.40) sat 3 cm up the cannon, leaving the collar and wrist ring on the forearm at the model's angle. Now the wrist
# is the end of the forearm's rod (|x| 0.38, on the elbow-wrist line, where the cannon's axis meets it), the hand is the
# whole cannon from its collar out, and it is turned (shortest turn, keeping its top up) so its axis runs straight
# along the forearm.
CAN_AX = {'L': nl([-0.5088, -0.0328, 0.8602]), 'R': nl([0.4963, -0.0314, 0.8676])}   # muzzle-disc normals
FA_AX = {k: nl(J['wr' + k] - J['el' + k]) for k in 'LR'}                             # elbow -> wrist
STRAIGHT_HAND = {k: align(CAN_AX[k], FA_AX[k]) for k in 'LR'}
def arm(Rc, k, ua, fa):
    """upper arm and forearm by angles (chest frame); the cannon straight on along the forearm"""
    s = -1 if k == 'L' else 1; du = Rc @ armdir(*ua, s); df = Rc @ armdir(*fa, s)
    up = Rc @ [0, 1.0, 0] if abs(df @ (Rc @ [0, 1.0, 0])) < 0.95 else Rc @ [0, 0, 1.0]
    Wf = frame_rot(FA_AX[k], [0, 1, 0], df, up)
    return {'ua' + k: align([s, 0, 0], du), 'fa' + k: Wf, 'ha' + k: Wf @ STRAIGHT_HAND[k]}
def build(P, lab, feet, hip_h, lean=2, twist=0, arms=None):
    Rp = ry(twist * 0.4) @ rx(lean * 0.6); Rc = ry(twist) @ rx(lean)
    R = {'pelvis': Rp, 'chest': Rc, 'head': ry(-twist * 0.3) @ rx(-lean * 0.4)}
    root_y = GROUND + SOLE + hip_h - J['hipL'][1]
    for k in 'LR':
        z, up, pitch = feet[k]; dz, du = pivot_offset(pitch)
        hipw = np.array([0, root_y, 0]) + PIVOT['pelvis'] + Rp @ (J['hip' + k] - PIVOT['pelvis'])
        th, sh = ik(z + dz - hipw[2] + J['an' + k][2], hipw[1] - (GROUND + SOLE + up + du))
        R['th' + k] = legrot(th); R['shin' + k] = legrot(sh); R['ft' + k] = rx(pitch)
    for k in 'LR': R.update(arm(Rc, k, *arms[k]))
    return pose(P, lab, R, root=(0, root_y, 0))
STAND_FEET = {'L': (-0.045, 0, 0), 'R': (0.045, 0, 0)}
STAND_ARMS = {'L': ((6, 16), (22, 12)), 'R': ((6, 16), (22, 12))}          # arms down, a little out; cannons down and forward
AIM_FEET = {'L': (-0.10, 0, 0), 'R': (0.08, 0, 0)}
AIM = {'L': ((84, 4), (90, 0)), 'R': ((34, 10), (96, -14))}                # near arm straight out at the target, far cannon at the chest
def run(P, lab, u):
    hip_h = HIP0 - BOB * np.cos(4 * np.pi * (u - DUTY / 2)); sw = np.sin(2 * np.pi * (u - DUTY / 2 + 0.25))
    feet = {'L': foot(u % 1), 'R': foot((u + 0.5) % 1)}
    arms = {}
    for k in 'LR':
        a = -sw if k == 'L' else sw                                         # +1 = this arm forward
        ua_f = 10 + 28 * a; arms[k] = ((ua_f + LEAN_P + LEAN_C, 10), (ua_f + 80 + 8 * max(0, -a) + LEAN_P + LEAN_C, -4))
    return build(P, lab, feet, hip_h, lean=LEAN_P + LEAN_C, twist=-8 * sw, arms=arms)
def frames(P, lab):
    F = [build(P, lab, STAND_FEET, 0.392, lean=1, arms=STAND_ARMS)]
    for i in range(RUN_N): F.append(run(P, lab, i / RUN_N))
    F += attack(P, lab)
    return F
# v2 attack (Ethan: "make it so the arms start out bent then alternate straightening out in front of it fire then bend
# back"): 9 frames from frame 9: both arms bent with the cannons forward at the chest | near arm straightens (half,
# straight + shot, flash fading, bending back) | far arm the same. The chest turns a little toward the punching arm.
BENT = ((32, 12), (104, -10))                       # upper arm down-forward, forearm level forward: cannon at the chest
STRAIGHT = ((86, 3), (89, 0)); KICK = ((84, 3), (97, 0))
def mixa(a, b, t): return tuple(tuple(x + (y - x) * t for x, y in zip(p, q)) for p, q in zip(a, b))
ATK = []                                            # (near arm, far arm, twist) per frame
for k in ('L', 'R'):
    tw = 9 if k == 'L' else -9
    for arm_, t in ((mixa(BENT, STRAIGHT, 0.5), 0.5), (KICK, 1.0), (STRAIGHT, 1.0), (mixa(BENT, STRAIGHT, 0.4), 0.4)):
        ATK.append(({'L': arm_, 'R': BENT} if k == 'L' else {'L': BENT, 'R': arm_}, tw * t))
SHOTS = {11: (0, 1.0), 12: (0, 0.55), 15: (1, 1.0), 16: (1, 0.55)}   # frame: (muzzle 0 near / 1 far, flash strength)
def attack(P, lab):
    F = [build(P, lab, AIM_FEET, 0.385, lean=1, twist=0, arms={'L': BENT, 'R': BENT})]
    for arms_, tw in ATK: F.append(build(P, lab, AIM_FEET, 0.385, lean=1, twist=tw, arms=arms_))
    return F
MUZ = {'L': np.array([-0.4677, 0.2447, 0.1041]), 'R': np.array([0.4676, 0.2460, 0.1043])}   # muzzle disc centres, rest pose (v6: fit)
def muzzles(F):
    return np.array([[(MUZ[k] - PIVOT['ha' + k]) @ W['ha' + k].T + T['ha' + k] for k in 'LR'] for _, W, T in F])
