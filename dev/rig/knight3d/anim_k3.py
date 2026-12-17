# Robot Knight animations v5 (Ethan: "The shield should be held out in front of it a little further I like the distance of
# the original shield in comparison to the robot body. Also can you move the shield back into the other hand and the sword
# to the other. I really liked the 2d stance if you could try and replicate that the best you can 1:1").
# Matched to the game's drawn Knight (old/knight_blue.png): filmed from the SWORD side again (camera on -x, no mirror), so
# the near hand holds the sword and the far hand the tower shield. The shield is held well out in front of the body, upright,
# face to the viewer (its centre about 0.29 ahead of the torso, as in the drawing); the sword fist sits in front of the chest
# at waist height just behind the shield's back edge, blade straight up. Wide stance, shield-side (far) foot forward.
# Frames (12, the game's layout): 0 stand | 1-8 march | 9 wind-up | 10 hit | 11 follow-through.
import numpy as np
from rig_k import *
from anim_k import GROUND, SOLE, FOOT_H, L1, L2, ik, legrot, ease, pivot_offset, armdir, march_foot, STRIDE, DUTY
SHIELD_FACE = (-0.93, 0.0, 0.36)               # toward the viewer (-x), a little forward
SHIELD_AT = np.array([0.05, -0.089, 0.25])     # shield centre from the waist, in the chest's frame
SHIELD_UA = (70, -8)                           # far (shield) upper arm: reaching forward
GUARD_HAND = np.array([-0.06, 0.015, 0.09])    # sword wrist from the waist: fist in front of the chest, behind the shield edge
GUARD_BLADE = (0.0, 1.0, -0.05)
GUARD_UA = (22, 8)
STANCE = {'L': (-0.15, 0, 0), 'R': (0.10, 0, 0)}   # near (sword) foot back, far (shield) foot forward
def place_arm(R, Rc, root, side, ua_dir, target):
    """upper arm along ua_dir (chest frame); forearm pointed so its end (wrist / grip) lands on target (world)"""
    sh = 'sh' + side; el = 'el' + side; t0 = np.array([-1.0 if side == 'L' else 1.0, 0, 0])
    Ru = align(t0, Rc @ ua_dir); chest_T = np.array(root) + PIVOT['chest']
    elbow = chest_T + Rc @ (J[sh] - PIVOT['chest']) + Ru @ (J[el] - J[sh])
    return Ru, nl(np.asarray(target) - elbow)
def build(P, lab, feet, hip_h, root_z=0.0, lean=3, twist=0, sword_hand=GUARD_HAND, blade=GUARD_BLADE, sword_ua=GUARD_UA,
          shield_at=SHIELD_AT, shield_face=SHIELD_FACE, sword_pose=None):
    Rp = ry(twist * 0.35) @ rx(lean * 0.5); Rc = ry(twist) @ rx(lean)
    R = {'pelvis': Rp, 'chest': Rc, 'head': ry(twist * 0.4) @ rx(lean * 0.3)}
    root = np.array([0, GROUND + FOOT_H + hip_h - J['hipL'][1], root_z])
    for k in 'LR':
        z, up, pitch = feet[k]; dz, du = pivot_offset(pitch)
        hipw = root + PIVOT['pelvis'] + Rp @ (J['hip' + k] - PIVOT['pelvis'])
        th, sh = ik(z + dz - hipw[2], hipw[1] - (GROUND + FOOT_H + up + du))
        R['th' + k] = legrot(th); R['shin' + k] = legrot(sh); R['ft' + k] = rx(pitch)
    # shield (far hand): its own piece well out in front; the far arm reaches forward to the grip behind it
    Rs = ry(twist * 0.5)                         # held upright: the body's lean doesn't tip it (only half its turn)
    R['shield'] = Rs @ frame_rot([0, 0, 1], [0, 1, 0], nl(shield_face), [0, 1, 0])
    waist_w = root + PIVOT['chest']; centre = waist_w + Rs @ shield_at
    grip = centre - R['shield'] @ np.array([0, 0, 0.055])
    Ru, d = place_arm(R, Rc, root, 'R', armdir(*SHIELD_UA, 1), grip)
    R['uaR'] = Ru; R['faR'] = frame_rot([1, 0, 0], [0, 1, 0], d, [0, 1, 0])
    # sword (near hand)
    if sword_pose is None:
        wrist = waist_w + Rc @ np.asarray(sword_hand)
        Ru, d = place_arm(R, Rc, root, 'L', armdir(*sword_ua, -1), wrist)
        R['uaL'] = Ru; R['faL'] = frame_rot([-1, 0, 0], [0, 1, 0], d, Rc @ nl(blade))
    else:
        ua, fa, bl = sword_pose; du = Rc @ armdir(*ua, -1); df = Rc @ armdir(*fa, -1)
        R['uaL'] = align([-1, 0, 0], du); R['faL'] = frame_rot([-1, 0, 0], [0, 1, 0], df, Rc @ nl(bl)); blade = bl
    R['haL'] = frame_rot([0, 1, 0], [-1, 0, 0], Rc @ nl(blade), R['faL'] @ np.array([-1.0, 0, 0]))
    return pose(P, lab, R, root=root, OFF={'shield': Rc.T @ Rs @ shield_at})
def bladedir(ang, across=0.0): a = np.radians(ang); return nl([across, np.cos(a), np.sin(a)])
def frames(P, lab):
    out = [build(P, lab, STANCE, 0.290)]
    for i in range(8):
        u = i / 8; sw = np.sin(2 * np.pi * u)
        feet = {'L': march_foot(u), 'R': march_foot((u + 0.5) % 1)}
        hip = 0.307 + 0.006 * np.cos(4 * np.pi * (u - DUTY / 4))
        out.append(build(P, lab, feet, hip, lean=4, twist=2 * sw, sword_hand=GUARD_HAND + np.array([0, 0.006 * sw, 0]),
                         blade=(0.0, 1.0, -0.05 - 0.03 * sw)))
    out += attack(P, lab)
    return out
# v8 (Ethan: "make the sword attack more fluid instead of choppy? it also ends with the wrist in a weird position"):
# the cut is 9 frames instead of 3 (frames 9-17) and runs from his guard back to his guard: raise up and back over the
# head (key at 0.3), cut forward (the hit, 0.5), follow through low (0.7), recover to guard (1.0). Arm, wrist and body are
# joined by a smooth spline (no stops at the keys; at rest at both ends).
# Wrist: the hand holds the blade square to the forearm (as modelled) and is rigid, so the blade is set by its angle back
# from the forearm line (d, degrees, in the side view: blade = forearm - d) and d is kept between about 40 and 95 at every
# frame (40 = wrist bent fully down, 95 = cocked back). The old hit and follow-through had the blade past the forearm line
# on the other side (d of -20 to -30), which bent the hand backwards at the wrist.
ATK_N = 9
def to_angles(Rc, R, blade_w):
    """a pose -> upper arm (fwd, out), forearm (fwd, out), d, across: in the chest frame, as sword_pose uses"""
    def arm(v): v = Rc.T @ v; return [np.degrees(np.arctan2(v[2], -v[1])), np.degrees(np.arcsin(np.clip(-v[0], -1, 1)))]
    b = Rc.T @ blade_w; ua = arm(R['uaL'] @ [-1.0, 0, 0]); fa = arm(R['faL'] @ [-1.0, 0, 0])
    return ua + fa + [(180 - fa[0]) - np.degrees(np.arctan2(b[2], b[1])), b[0] / np.hypot(b[1], b[2])]
def attack(P, lab):
    from scipy.interpolate import CubicSpline
    lean0, twist0 = 3, 0; Rc0 = ry(twist0) @ rx(lean0)
    g = build(P, lab, STANCE, 0.290)                                   # the guard (frame 0)
    gA = to_angles(Rc0, g[1], g[1]['haL'] @ [0, 1.0, 0])
    #            ua fwd, out | fa fwd, out | d, across | twist, lean, root_z, hip
    K = {0.0: gA + [twist0, lean0, 0.0, 0.290],
         0.3: [150, 10, 165, 6, 95, 0.0, 4, 0, -0.008, 0.290],         # wind-up: fist over the head, blade back
         0.5: [72, 2, 52, 0, 53, 0.04, -6, 6, 0.016, 0.286],           # the hit: arms out and down, blade level forward
         0.7: [36, 2, 30, 0, 52, 0.05, -8, 7, 0.020, 0.284],           # follow-through: fists low in front, blade forward-down
         1.0: gA + [twist0, lean0, 0.0, 0.290]}
    ts = sorted(K); V = np.array([K[t] for t in ts], float)
    sp = CubicSpline(ts, V, axis=0, bc_type='clamped')
    out = []
    for i in range(1, ATK_N + 1):
        u = i / (ATK_N + 1); v = sp(u)
        out.append(build(P, lab, STANCE, v[9], root_z=v[8], lean=v[7], twist=v[6],
                         sword_pose=((v[0], v[1]), (v[2], v[3]), bladedir((180 - v[2]) - v[4], v[5]))))
    return out
def save_npz(path, P0, lab, fr, extra=None):
    from shield_fix import shield_offsets, shield_dx
    names = list(ORDER); li = np.array([names.index(p) for p in lab], np.uint8)
    W = np.array([[f[1][p] for p in names] for f in fr], np.float32); T = np.array([[f[2][p] for p in names] for f in fr], np.float32)
    piv = np.array([PIVOT[p] for p in names], np.float32); dy = shield_offsets(P0, lab); dx = shield_dx(P0, lab)
    idx = np.nonzero((dy != 0) | (dx != 0))[0]
    np.savez_compressed(path, lab=li, W=W, T=T, piv=piv, names=np.array(names), fix_idx=idx.astype(np.int32),
                        fix_dy=dy[idx].astype(np.float32), fix_dx=dx[idx].astype(np.float32), **(extra or {}))
# v7 (Ethan: "take the shield from the original and use it in the 3d model"): the drawn shield, cut from the game's sprite
# (drawn_shield.png, 52x163 px of a 258x243 frame where the Knight stands 180 px), goes on a flat card facing the camera
# where the 3D shield was; the model's own shield panel is collapsed away. Sizes from the drawing at 0.721 / 180 units/px.
CARD_PX = (52, 164); BODY_PX = 180; BODY_H = 0.721; CARD_LIFT = 0         # px above the feet in the drawing (v7b: its bottom-left corner reaches the ground line)
def card_track(lab, fr):
    u = BODY_H / BODY_PX; w, h = CARD_PX[0] * u, CARD_PX[1] * u; S = lab == 'shield'; C = []
    mids = [(Q[S].min(0) + Q[S].max(0)) / 2 for Q, W, T in fr]
    low = min(m[1] for m in mids[1:9])                                    # v7c: in the march the shield rides up and down
    for i, mid in enumerate(mids):                                        # with him (his hip bob), from the ground up
        bob = mid[1] - low if 1 <= i <= 8 else 0.0
        C.append([mid[0], GROUND + CARD_LIFT * u + h / 2 + bob, mid[2]])
    return np.array(C, np.float32), np.array([w, h], np.float32)
def hide_part(W, T, names, part):
    k = names.index(part); W = W.copy(); W[:, k] = 0; return W
