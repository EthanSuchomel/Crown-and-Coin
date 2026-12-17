# Robot Archer rig (GLB coords: x across the arms, y up, z = front; it faces right in the game). Rigid parts, each turning
# about its joint's centre; joints from the blue joint lights (cluster centres), 2026-12-17.
import numpy as np
ZC = -0.040
J = {'neck': (0, 0.290, ZC), 'waist': (0, 0.060, ZC),
     'shL': (-0.1275, 0.257, ZC), 'elL': (-0.304, 0.254, ZC), 'wrL': (-0.3802, 0.2503, -0.0439),
     'shR': (0.1275, 0.257, ZC), 'elR': (0.304, 0.254, ZC), 'wrR': (0.3823, 0.2514, -0.0449),
     'hipL': (-0.080, 0.048, ZC), 'knL': (-0.079, -0.157, ZC), 'anL': (-0.080, -0.350, ZC),
     'hipR': (0.080, 0.048, ZC), 'knR': (0.079, -0.157, ZC), 'anR': (0.080, -0.350, ZC)}
J = {k: np.array(v, float) for k, v in J.items()}
PARENT = {'pelvis': None, 'chest': 'pelvis', 'head': 'chest', 'uaL': 'chest', 'faL': 'uaL', 'haL': 'faL',
          'uaR': 'chest', 'faR': 'uaR', 'haR': 'faR', 'thL': 'pelvis', 'shinL': 'thL', 'ftL': 'shinL', 'thR': 'pelvis', 'shinR': 'thR', 'ftR': 'shinR'}
PIVOT = {'pelvis': J['waist'], 'chest': J['waist'], 'head': J['neck'], 'uaL': J['shL'], 'faL': J['elL'], 'haL': J['wrL'],
         'uaR': J['shR'], 'faR': J['elR'], 'haR': J['wrR'], 'thL': J['hipL'], 'shinL': J['knL'], 'ftL': J['anL'],
         'thR': J['hipR'], 'shinR': J['knR'], 'ftR': J['anR']}
ORDER = ['pelvis', 'chest', 'head', 'uaL', 'faL', 'haL', 'uaR', 'faR', 'haR', 'thL', 'shinL', 'ftL', 'thR', 'shinR', 'ftR']
GROUND, SOLE, TOE, HEEL = -0.446, 0.096, 0.077, 0.061   # foot: sole below the ankle, toe tip ahead, heel behind
L1 = np.linalg.norm(J['hipL'] - J['knL']); L2 = np.linalg.norm(J['knL'] - J['anL'])
def parts(P, hand=None):
    """hand: per side, the cannon's points (collar + wrist ring + taper + barrel, from cannon_geo.measure); v6"""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax = np.abs(x); lab = np.full(len(P), 'chest', object)
    for s, k in ((-1, 'L'), (1, 'R')):
        side = x * s > 0
        arm = side & (ax > 0.1275) & (y > 0.19) & (y < 0.31)
        if hand is None:   # v5: hand = everything past |x| 0.420 (the wrist ring and collar stayed on the forearm)
            lab[arm & (ax <= 0.304)] = 'ua' + k; lab[arm & (ax > 0.304) & (ax < 0.420)] = 'fa' + k; lab[arm & (ax >= 0.420)] = 'ha' + k
        else:              # v6: the hand is the whole cannon, from the end of the forearm's rod (the wrist, |x| 0.38) out
            lab[arm & (ax <= 0.304)] = 'ua' + k; lab[arm & (ax > 0.304)] = 'fa' + k; lab[hand[k]] = 'ha' + k
        leg = side & (ax < 0.135) & (y < 0.030)
        lab[leg & (y >= -0.157)] = 'th' + k; lab[leg & (y < -0.157) & (y >= -0.350)] = 'shin' + k; lab[leg & (y < -0.350)] = 'ft' + k
    lab[(y < 0.075) & (y >= 0.030) & (ax < 0.135)] = 'pelvis'
    lab[(y < 0.030) & (y > -0.05) & (ax < 0.04)] = 'pelvis'      # the crotch only (the feet's inner edges reach |x| 0.027)
    lab[(y > 0.290) & (ax < 0.12)] = 'head'
    return lab
def rx(a): a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def nl(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def align(u, v):
    u = nl(u); v = nl(v); w = np.cross(u, v); c = u @ v
    if np.linalg.norm(w) < 1e-9: return np.eye(3) if c > 0 else rz(180)
    K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def frame_rot(a0, b0, a1, b1):
    def basis(a, b):
        a = nl(a); b = nl(np.asarray(b, float) - (np.asarray(b, float) @ a) * a); return np.stack([a, b, np.cross(a, b)], 1)
    return basis(a1, b1) @ basis(a0, b0).T
def pose(P, lab, R, root=(0, 0, 0), SH=None):
    W = {}; T = {}; SH = SH or {}
    for p in ORDER:
        par = PARENT[p]; Rw = R.get(p, W[par] if par else np.eye(3)); W[p] = Rw
        T[p] = ((np.array(root, float) + PIVOT[p]) if par is None else T[par] + W[par] @ (PIVOT[p] - PIVOT[par])) + SH.get(p, 0)
    out = P.copy()
    for p in ORDER:
        m = lab == p; out[m] = (P[m] - PIVOT[p]) @ W[p].T + T[p]
    return out, W, T
