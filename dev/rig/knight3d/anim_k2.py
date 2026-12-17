# Robot Knight animations v2 (Ethan: "Can you have the legs march behind the shield? Also hold the sword behind the shield
# as well."). Filmed from the SHIELD side (camera on +x, the picture mirrored afterwards so he still faces right): the tower
# shield is its own piece, held upright in front of his near side, face turned to the viewer, so his legs march behind it
# and the sword is held upright behind it (only the blade shows above). Its height is as Ethan set it: a little off the
# ground, top just under the visor. Frames (12, the game's layout): 0 stand | 1-8 march | 9 wind-up | 10 swing | 11 follow.
import numpy as np
from rig_k import *
from anim_k import GROUND, SOLE, FOOT_H, L1, L2, ik, legrot, ease, pivot_offset, armdir, march_foot, STRIDE, DUTY
SHIELD_FACE = (0.80, 0.0, 0.60)                 # toward the viewer (+x) and forward
SHIELD_AT = np.array([0.188, -0.130, 0.050])    # shield centre from the waist, in the chest's frame
def place_arm(R, Rc, root, side, ua_dir, target):
    """upper arm along ua_dir (chest frame); forearm pointed so its end (wrist / grip) lands on target (world)"""
    sh = 'sh' + side; el = 'el' + side; t0 = np.array([-1.0 if side == 'L' else 1.0, 0, 0])
    Ru = align(t0, Rc @ ua_dir); chest_T = np.array(root) + PIVOT['chest']
    elbow = chest_T + Rc @ (J[sh] - PIVOT['chest']) + Ru @ (J[el] - J[sh])
    return Ru, nl(np.asarray(target) - elbow)
def build(P, lab, feet, hip_h, root_z=0.0, lean=4, twist=0, sword_hand=None, blade=(0, 1, 0), sword_ua=(30, -10),
          shield_at=SHIELD_AT, shield_face=SHIELD_FACE, sword_pose=None):
    Rp = ry(twist * 0.35) @ rx(lean * 0.5); Rc = ry(twist) @ rx(lean)
    R = {'pelvis': Rp, 'chest': Rc, 'head': ry(twist * 0.4) @ rx(lean * 0.3)}
    root = np.array([0, GROUND + FOOT_H + hip_h - J['hipL'][1], root_z])
    for k in 'LR':
        z, up, pitch = feet[k]; dz, du = pivot_offset(pitch)
        hipw = root + PIVOT['pelvis'] + Rp @ (J['hip' + k] - PIVOT['pelvis'])
        th, sh = ik(z + dz - hipw[2], hipw[1] - (GROUND + FOOT_H + up + du))
        R['th' + k] = legrot(th); R['shin' + k] = legrot(sh); R['ft' + k] = rx(pitch)
    # shield: its own piece in front of the near side; the near hand on its grip behind it
    R['shield'] = Rc @ frame_rot([0, 0, 1], [0, 1, 0], nl(shield_face), [0, 1, 0])
    waist_w = root + PIVOT['chest']; centre = waist_w + Rc @ shield_at
    grip = centre - R['shield'] @ np.array([0, 0, 0.055])                    # just behind the panel's middle
    Ru, d = place_arm(R, Rc, root, 'R', armdir(18, 14, 1), grip)
    R['uaR'] = Ru; R['faR'] = frame_rot([1, 0, 0], [0, 1, 0], d, [0, 1, 0])
    # sword (far hand): wrist at sword_hand (world offset from the waist), blade along `blade`
    if sword_pose is None:
        wrist = waist_w + Rc @ np.asarray(sword_hand)
        Ru, d = place_arm(R, Rc, root, 'L', armdir(*sword_ua, -1), wrist)
        R['uaL'] = Ru; R['faL'] = frame_rot([-1, 0, 0], [0, 1, 0], d, Rc @ nl(blade))
    else:                                                                    # swing poses: by angles (as v1)
        ua, fa, bl = sword_pose; du = Rc @ armdir(*ua, -1); df = Rc @ armdir(*fa, -1)
        R['uaL'] = align([-1, 0, 0], du); R['faL'] = frame_rot([-1, 0, 0], [0, 1, 0], df, Rc @ nl(bl)); blade = bl
    R['haL'] = frame_rot([0, 1, 0], [-1, 0, 0], Rc @ nl(blade), R['faL'] @ np.array([-1.0, 0, 0]))
    OFF = {'shield': shield_at}
    return pose(P, lab, R, root=root, OFF=OFF)
STANCE = {'L': (-0.075, 0, 0), 'R': (0.06, 0, 0)}
GUARD_HAND = np.array([0.03, 0.02, 0.085])         # sword wrist from the waist: in front of the chest, behind the shield
GUARD_BLADE = (0.0, 1.0, -0.12)
def bladedir(ang, across=0.0): a = np.radians(ang); return nl([across, np.cos(a), np.sin(a)])
def frames(P, lab):
    out = [build(P, lab, STANCE, 0.305, sword_hand=GUARD_HAND, blade=GUARD_BLADE)]
    for i in range(8):
        u = i / 8; sw = np.sin(2 * np.pi * u)
        feet = {'L': march_foot(u), 'R': march_foot((u + 0.5) % 1)}
        hip = 0.307 + 0.006 * np.cos(4 * np.pi * (u - DUTY / 4))
        out.append(build(P, lab, feet, hip, lean=5, twist=3 * sw, sword_hand=GUARD_HAND + np.array([0, 0.006 * sw, 0]),
                         blade=(0.0, 1.0, -0.12 - 0.04 * sw)))
    # the cut: raised back over the shoulder above the shield, then forward past its front edge and down across
    out.append(build(P, lab, STANCE, 0.300, root_z=-0.012, lean=0, twist=24, sword_pose=((168, 18), (215, 10), bladedir(-125, 0.1))))
    out.append(build(P, lab, STANCE, 0.292, root_z=0.028, lean=10, twist=-10, sword_pose=((92, 2), (96, -4), bladedir(96, 0.1)),
                     shield_at=SHIELD_AT + np.array([0, 0, -0.02])))
    out.append(build(P, lab, STANCE, 0.288, root_z=0.036, lean=13, twist=-16, sword_pose=((66, -6), (60, -16), bladedir(118, 0.3)),
                     shield_at=SHIELD_AT + np.array([0, 0, -0.03])))
    return out
