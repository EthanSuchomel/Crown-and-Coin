# Robot Knight: a taller tower shield (Ethan 2026-12-17: "make the shield a little taller ... so it is closer to the height
# of the robot knight"). 0.464 -> about 0.63 tall. The grip band in the middle (where the hand holds it, y -0.04..0.105)
# stays put; the plain panel above and below it stretches, so the rounded ends and the rim keep their shape.
import numpy as np
TOP_RAMP, BOT_RAMP = (0.105, 0.155), (-0.20, -0.04)
EXTRA = 0.136                                 # added height, split 40% above the grip, 60% below (v5b: 0.544 -> 0.60, nearer the drawn shield)
WIDEN = 1.08                                  # v5b: panel 8% wider (about its centre line, x 0.349)
SHIELD_CX = 0.349
def shield_offsets(P, lab, extra=None):
    e = EXTRA if extra is None else extra; TOP_D, BOT_D = 0.4 * e, 0.6 * e
    S = np.isin(lab, ['faR', 'shield']) & (P[:, 0] > 0.245); y = P[:, 1]; dy = np.zeros(len(P))
    up = np.clip((y - TOP_RAMP[0]) / (TOP_RAMP[1] - TOP_RAMP[0]), 0, 1) * TOP_D
    dn = -np.clip((BOT_RAMP[1] - y) / (BOT_RAMP[1] - BOT_RAMP[0]), 0, 1) * BOT_D
    dy[S] = (up + dn)[S]; return dy
def shield_dx(P, lab, widen=None):
    """v5b (Ethan: "make the shield a little bigger like the original"): widen the panel about its centre line"""
    w = WIDEN if widen is None else widen; dx = np.zeros(len(P)); S = (lab == 'shield')
    dx[S] = (P[S, 0] - SHIELD_CX) * (w - 1); return dx
