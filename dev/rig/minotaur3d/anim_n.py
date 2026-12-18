# Minotaur animations: 0 stand | 1-16 walk (two steps: each hoof planted and carried back, then lifted and swung
# forward; the hips bob and sway, the upper body turns against them, the hammer rides along) | 17-22 hammer slam
# (raises the hammer up over its shoulder, then brings it down in front with its whole weight: the hit on 20).
import numpy as np
from rig_n import *
LEN = {}
for s in 'nf':
    H, K, A, F = (np.array(LEGJ[s][k], float) for k in ('hip', 'knee', 'hock', 'hoof'))
    LEN[s] = (np.hypot(*(K - H)[1:]), np.hypot(*(A - K)[1:]), A - F)
def ang(v): return np.arctan2(v[2], -v[1])   # direction in the leg's side plane: 0 straight down, + forward
def leg_ik(s, Rb, Tb, hoof, pitch=0.0):
    """thigh, shin and hoof rotations so leg s's hoof lands at `hoof` (world), the hoof pitched `pitch` (+ toe up)"""
    H0, K0, A0 = J[s + 'up'], J[s + 'lo'], J[s + 'ft']; l1, l2, AF = LEN[s]
    hockT = np.asarray(hoof, float) + rx(-pitch) @ AF
    Hw = Tb + Rb @ (H0 - J['body']); t = Rb.T @ (hockT - Hw)
    D = np.clip(np.hypot(t[1], t[2]), abs(l1 - l2) + 1e-6, l1 + l2 - 1e-6); a_t = np.arctan2(t[2], -t[1])
    a1 = np.arccos(np.clip((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D), -1, 1))
    th1 = a_t + a1                                   # the knee bends forward
    kn = np.array([-np.cos(th1) * l1, np.sin(th1) * l1]); an = np.array([-np.cos(a_t) * D, np.sin(a_t) * D])
    th2 = np.arctan2(an[1] - kn[1], -(an[0] - kn[0]))
    r1, r2 = ang(K0 - H0), ang(A0 - K0)
    d1 = np.degrees(th1 - r1); d2 = np.degrees(th2 - r2)
    Rup = rx(-d1); Rlo = rx(-(d2 - d1)); Wft = Rb @ Rup @ Rlo
    return {s + 'up': Rup, s + 'lo': Rlo, s + 'ft': Wft.T @ rx(-pitch)}
REST_HOOF = {s: np.array(LEGJ[s]['hoof'], float) for s in 'nf'}
STAND_Z = {s: REST_HOOF[s][2] for s in 'nf'}
STAND_Z['n'] += 0.06; STAND_Z['f'] -= 0.06     # stand with the hooves a little closer under the hips
_HU = (HANDLE[1] - HANDLE[0]) / np.linalg.norm(HANDLE[1] - HANDLE[0])
def vrot(a, b):
    """the smallest rotation taking direction a to direction b"""
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); s = np.linalg.norm(v); c = a @ b
    if s < 1e-9: return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]) / s; t = np.arctan2(s, c)
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def ik2(S, E, H, Ht):
    """2-bone arm IK in the chest's rest frame: shoulder S, elbow E, wrist H (rest) reaching for Ht. The elbow keeps
    its rest bend plane; when the arm is too short the shoulder reaches forward. -> upper arm rotation (in the chest),
    forearm rotation (in the upper arm), shoulder offset"""
    l1 = np.linalg.norm(E - S); l2 = np.linalg.norm(H - E)
    d = Ht - S; D = np.linalg.norm(d); reach = 0.96 * (l1 + l2); Sn = S + d / D * max(0.0, D - reach); d = Ht - Sn
    D = np.clip(np.linalg.norm(d), abs(l1 - l2) + 1e-4, reach); dn = d / np.linalg.norm(d)
    pole = (E - S) - ((E - S) @ dn) * dn
    if np.linalg.norm(pole) < 1e-6: pole = np.array([-1.0, 0, 0]) - (-dn[0]) * dn
    pole /= np.linalg.norm(pole); a = (l1 * l1 + D * D - l2 * l2) / (2 * D); h = np.sqrt(max(l1 * l1 - a * a, 0.0))
    En = Sn + a * dn + h * pole
    R1 = vrot(E - S, En - Sn); R2 = vrot(R1 @ (H - E), Ht - En) @ R1
    return R1, R1.T @ R2, Sn - S
def arms_ik(R, O, W, T, ik=1, slide=0.0):
    """both arms hang from the chest. ik=1: each reaches for its fist on the handle by 2-bone IK from its own shoulder,
    the elbow bent out the way it is at rest (the down swing and the slam). ik=0: the arms move with the hammer as
    one piece about the shoulder line, the far one still reaching for its sliding fist (the lift: lifting the arms
    away from the body by IK tears the fur they are fused into)"""
    Wc, Tc = W['chest'], T['chest']; loc = lambda X: J['chest'] + Wc.T @ (X - Tc); Wa, Ta = W['arms'], T['arms']
    def put(u, f, Wu, Tu, Rf):   # upper arm u at world Wu, Tu; forearm f turned Rf in it
        R[u] = Wc.T @ Wu; O[u] = Wc.T @ (Tu - Tc) - (J[u] - J['chest']); R[f] = Rf
    if ik:
        Hn = Ta + Wa @ (np.array(ARMJ['n']['hand'], float) - J['arms'])
        for s, (u, f, h) in (('n', ('nua', 'nfa', Hn)), ('f', ('fua', 'ffa', T['fhd']))):
            R1, R2, off = ik2(J[u], J[f], np.array(ARMJ[s]['hand'], float), loc(h)); R[u] = R1; R[f] = R2; O[u] = off
    else:
        put('nua', 'nfa', Wa, Ta + Wa @ (J['nua'] - J['arms']), np.eye(3))
        R1, R2, off = ik2(J['fua'], J['ffa'], J['fhd'], J['fhd'] - slide * _HU)   # in the hammer's own frame
        put('fua', 'ffa', Wa @ R1, Ta + Wa @ (J['fua'] - J['arms'] + off), R2)
def frame(feet=None, pitches=None, dy=0.0, dz=0.0, roll=0.0, yaw=0.0, pitch=0.0, chest=0.0, chest_yaw=0.0, arms=0.0, arms_roll=0.0, head=0.0, slide=0.0, ik=1):
    Rb = rot((0, 1, 0), yaw) @ rot((0, 0, 1), roll) @ rx(pitch)
    piv = J['body']; Tb = piv + np.array([0, dy, dz])
    feet = feet or {s: np.array([REST_HOOF[s][0], GROUND + 0.01, STAND_Z[s]]) for s in 'nf'}
    R = {'body': Rb, 'chest': rot((0, 1, 0), chest_yaw) @ rx(chest), 'head': rx(head - chest - pitch), 'arms': rx(arms) @ rot((0, 0, 1), arms_roll)}
    for s in 'nf': R.update(leg_ik(s, Rb, Tb, feet[s], (pitches or {}).get(s, 0.0)))
    O = {'fhd': -slide * _HU}; W, T = pose(R, O=O); arms_ik(R, O, W, T, ik, slide)
    W, T = pose(R, O=O); d = Tb - T['body']
    for k in T: T[k] = T[k] + d
    return W, T
def stand(): return frame(dy=-0.005)
WALK = dict(stride=0.30, duty=0.62, lift=0.06, bob=0.012, roll=3.0, yaw=4.0, cyaw=-5.0, arms=5.0, toe=18.0)
def walk(t):
    a = WALK; feet = {}; pit = {}; E = a['stride'] * a['duty'] / 2
    for s, off in (('n', 0.0), ('f', 0.5)):
        p = (t - off) % 1.0
        if p < a['duty']: u = p / a['duty']; zf = E - 2 * E * u; lift = 0.0; pc = a['toe'] * max(0, (u - 0.8) / 0.2)   # planted, carried back
        else:
            u = (p - a['duty']) / (1 - a['duty']); e = u * u * (3 - 2 * u); zf = -E + 2 * E * e; lift = a['lift'] * np.sin(np.pi * u); pc = a['toe'] * (1 - u) * 0.6
        feet[s] = np.array([REST_HOOF[s][0], GROUND + 0.01 + lift, STAND_Z[s] + zf]); pit[s] = pc
    ph = 2 * np.pi * t
    return frame(feet, pit, dy=-0.005 - a['bob'] * (0.5 + 0.5 * np.cos(2 * ph)), roll=a['roll'] * np.sin(ph), yaw=a['yaw'] * np.cos(ph),
                 chest_yaw=a['cyaw'] * np.cos(ph), arms=a['arms'] * np.sin(ph), pitch=2.0, head=-2.0)
SLAM = [  # arms pitch (- = up and back), arms roll (+ = hammer head up over the head, - = down in front: the hammer is held
    # across the body, so the roll is what swings it in the picture), chest bend, hips down, hip hinge, head (+ down), and how
    # far the far hand has slid down the handle (it slides down to just above the near hand on the wind-up, stays there
    # through the slam, and goes back up on the reset)
    # and whether the arms reach for the fists by IK (1) or move with the hammer as one piece (0)
    (-35, 40, -4, 0.01, -4, -10, 0.09, 0), (-62, 72, -8, 0.025, -8, -14, 0.175, 0), (-22, 28, 2, -0.02, 8, -10, 0.175, 0), (5, -30, 0, -0.07, 18, -14, 0.175, 1),
    (5, -28, 0, -0.065, 17, -13, 0.175, 1), (0, -5, 2, -0.02, 4, -4, 0.07, 1)]
def slam(i):
    ar, rl, ch, dy, pt, hd, sl, ik = SLAM[i]
    return frame(dy=dy, pitch=pt, chest=ch, arms=ar, arms_roll=rl, head=hd, slide=sl, ik=ik)
def frames():
    return [stand()] + [walk(i / 16) for i in range(16)] + [slam(i) for i in range(6)]
