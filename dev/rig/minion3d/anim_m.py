# Minion animations: 0 stand | 1-16 waddle (two steps: the body rocks onto one foot, lifting the other, turns a little
# with each step, flippers held out for balance) | 17-22 peck (rears back, then jabs the beak forward; the hit on 20).
import numpy as np
from rig_m import *
WALK = dict(roll=5.0, yaw=3.0, lean=3.0, flip_out=12.0, flip_flap=5.0, foot=8.0, head_k=0.55, stride=0.90)   # ground covered per waddle cycle (two steps): about 3 steps a second at the game's speed
def frame(roll=0.0, yaw=0.0, lean=0.0, fz=0.0, head_pitch=0.0, head_roll=0.0, fl_n=0.0, fl_f=0.0, fl_back=0.0, ft_n=0.0, ft_f=0.0):
    R = {'head': rot((1, 0, 0), head_pitch) @ rot((0, 0, 1), head_roll),
         'nfl': rot((0, 0, 1), -fl_n) @ rot((1, 0, 0), -fl_back), 'ffl': rot((0, 0, 1), fl_f) @ rot((1, 0, 0), -fl_back),
         'nft': rot((1, 0, 0), -ft_n), 'fft': rot((1, 0, 0), -ft_f)}
    px = -0.2 if roll > 0 else 0.2   # rock about the edge of the foot it leans onto
    Rr = rot((0, 0, 1), roll) @ rot((1, 0, 0), lean) @ rot((0, 1, 0), yaw)
    return pose(R, (0, 0, fz), Rr, (px, GROUND, 0.12))
def stand(): return frame(lean=1.0, fl_n=6, fl_f=6)
def waddle(t):
    a = WALK; p = 2 * np.pi * t; s = np.sin(p)
    roll = a['roll'] * s                      # + leans onto the near foot (lifting the far one)
    return frame(roll=roll, yaw=a['yaw'] * np.cos(p), lean=a['lean'], head_roll=-roll * a['head_k'], head_pitch=1.5 * np.sin(2 * p),
                 fl_n=a['flip_out'] + a['flip_flap'] * max(0, -s), fl_f=a['flip_out'] + a['flip_flap'] * max(0, s),
                 ft_n=a['foot'] * max(0, -s), ft_f=a['foot'] * max(0, s))
PECK = [  # lean (+ forward), forward z, head pitch (+ down), flippers out, flippers back
    (-7, -0.01, -12, 20, 18), (2, 0.0, -4, 16, 10), (12, 0.035, 14, 22, -6), (18, 0.06, 20, 28, -14), (10, 0.035, 10, 20, -6), (3, 0.01, 2, 10, 0)]
def peck(i):
    ln, fz, hp, fo, fb = PECK[i]
    return frame(lean=ln, fz=fz, head_pitch=hp, fl_n=fo, fl_f=fo, fl_back=fb)
def frames():
    return [stand()] + [waddle(i / 16) for i in range(16)] + [peck(i) for i in range(6)]
