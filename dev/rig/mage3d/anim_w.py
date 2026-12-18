# Mage animations: 0 stand | 1-16 walk (two steps under the robe: the body bobs and sways, the hem swings, the staff
# goes forward like a walking stick and is planted) | 17-24 cast (raises the staff high, then thrusts the orb at the
# enemy as the lightning leaves it: the strike on 21; then lowers it).
import numpy as np
from rig_w import *
WALK = dict(bob=0.008, roll=1.5, yaw=3.0, lean=2.5, skirt=5.0, skirt_roll=2.5, staff=9.0, farm=6.0, nod=1.5, stride=0.30)
def frame(roll=0.0, yaw=0.0, lean=0.0, dy=0.0, dz=0.0, sk=0.0, sk_roll=0.0, sarm=0.0, sarm_out=0.0, farm=0.0, head=0.0, tilt=None, twist=0.0):
    R = {'torso': rot((0, 1, 0), twist * 0.35) @ rot((1, 0, 0), lean), 'head': rot((1, 0, 0), head),
         'sarm': rot((1, 0, 0), sarm) @ rot((0, 0, 1), sarm_out), 'staff': rot((1, 0, 0), (-sarm if tilt is not None else 0) + (tilt or 0)), 'farm': rot((1, 0, 0), farm), 'skirt': rot((1, 0, 0), sk) @ rot((0, 0, 1), sk_roll)}
    return pose(R, (0, dy, dz), rot((0, 0, 1), roll) @ rot((0, 1, 0), yaw + twist * 0.65))   # most of the turn is the whole Mage turning toward the enemy (no tearing at the waist)
def stand(): return frame(lean=1.0)
def walk(t):
    a = WALK; p = 2 * np.pi * t
    return frame(roll=a['roll'] * np.sin(p), yaw=a['yaw'] * np.cos(p), lean=a['lean'], dy=a['bob'] * np.cos(2 * p),
                 sk=a['skirt'] * np.sin(2 * p + 1.0), sk_roll=a['skirt_roll'] * np.sin(p + 0.6),
                 sarm=-a['staff'] * np.cos(p), farm=a['farm'] * np.cos(p), head=a['nod'] * np.sin(2 * p))
CAST = [  # staff arm (- = hand up and forward), out to the side, staff tilt (+ = orb forward; the staff is kept upright
    # against the arm's turn), torso lean (+ forward), head (+ down), far arm, hem, twist (+ = the staff shoulder turns
    # toward the enemy, so the staff comes out in front of the body)
    (-14, -2, -2, -2, -3, -0.9, 0, 3), (-30, -3, -6, -5, -7, -2.4, -2, 6), (-42, -4, -10, -6, -9, -3.6, -3, 8), (-48, -4, 16, 5, -3, -2.7, 1, 24),
    (-52, -4, 36, 10, 2, -1.5, 3, 38), (-50, -4, 33, 9, 2, -0.9, 2, 36), (-30, -2, 12, 4, 0, -0.3, 1, 18), (-8, 0, 1, 1.5, 0, 0, 0, 2)]
def cast(i):
    s, so, tl, ln, hd, fa, sk, tw = CAST[i]
    return frame(lean=ln, sarm=s, sarm_out=so, tilt=tl, head=hd - tw * 0.0, farm=fa, sk=sk, twist=tw)
def frames():
    return [stand()] + [walk(i / 16) for i in range(16)] + [cast(i) for i in range(8)]
