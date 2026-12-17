# Robot Brawler rig, worked in the model's own coordinates (GLB: x across, y up, z = front, the way it faces in the game).
# Rigid: every point belongs to exactly one part, and each part turns about the centre of its ball joint, so nothing
# stretches. Parts and pivots measured from the model (2026-12-17):
import numpy as np
ZC = -0.0150                       # arm and leg rods' centre front-to-back
J = {'neck': (0, 0.228, ZC), 'waist': (0, 0.035, ZC),
     'shL': (-0.095, 0.191, ZC), 'elL': (-0.235, 0.191, ZC), 'wrL': (-0.335, 0.191, ZC),
     'shR': (0.095, 0.191, ZC), 'elR': (0.235, 0.191, ZC), 'wrR': (0.335, 0.191, ZC),
     'hipL': (-0.0635, -0.030, -0.0195), 'knL': (-0.0635, -0.205, -0.0195), 'anL': (-0.0635, -0.380, -0.0195),
     'hipR': (0.0635, -0.030, -0.0195), 'knR': (0.0635, -0.205, -0.0195), 'anR': (0.0635, -0.380, -0.0195)}
J = {k: np.array(v, float) for k, v in J.items()}
PARENT = {'pelvis': None, 'chest': 'pelvis', 'head': 'chest',
          'uaL': 'chest', 'faL': 'uaL', 'haL': 'faL', 'uaR': 'chest', 'faR': 'uaR', 'haR': 'faR',
          'thL': 'pelvis', 'shinL': 'thL', 'ftL': 'shinL', 'thR': 'pelvis', 'shinR': 'thR', 'ftR': 'shinR'}
PIVOT = {'pelvis': J['waist'], 'chest': J['waist'], 'head': J['neck'], 'uaL': J['shL'], 'faL': J['elL'], 'haL': J['wrL'],
         'uaR': J['shR'], 'faR': J['elR'], 'haR': J['wrR'], 'thL': J['hipL'], 'shinL': J['knL'], 'ftL': J['anL'],
         'thR': J['hipR'], 'shinR': J['knR'], 'ftR': J['anR']}
ORDER = ['pelvis', 'chest', 'head', 'uaL', 'faL', 'haL', 'uaR', 'faR', 'haR', 'thL', 'shinL', 'ftL', 'thR', 'shinR', 'ftR']
def parts(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax = np.abs(x); lab = np.full(len(P), 'chest', object)
    arm = (y > 0.12) & (y < 0.27) & (ax > 0.122)
    for s, k in ((-1, 'L'), (1, 'R')):
        side = x * s > 0
        lab[arm & side & (ax <= 0.21)] = 'ua' + k
        lab[arm & side & (ax > 0.21) & (ax <= 0.335)] = 'fa' + k
        lab[arm & side & (ax > 0.335)] = 'ha' + k
        leg = side & (y < -0.045) & (ax < 0.15)
        lab[leg & (y >= -0.18)] = 'th' + k
        lab[leg & (y < -0.18) & (y >= -0.3885)] = 'shin' + k
        lab[leg & (y < -0.3885)] = 'ft' + k
    lab[(y < 0.035) & (y >= -0.045) & (ax < 0.15)] = 'pelvis'
    lab[(y > 0.228) & (ax < 0.12)] = 'head'
    return lab
def rx(a):  # about the across (x) axis: positive turns +y toward +z (tips forward)
    a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a):  # about the vertical axis: positive turns +z toward +x
    a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a):  # about the front (z) axis: positive turns +x toward +y
    a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def align(u, v):   # the smallest rotation taking direction u to v
    u = u / np.linalg.norm(u); v = v / np.linalg.norm(v); w = np.cross(u, v); c = u @ v
    if np.linalg.norm(w) < 1e-9: return np.eye(3) if c > 0 else rz(180)
    K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def dirv(fwd, down, out=0.0):   # a direction from angles: fwd = degrees forward of straight down (toward +z), out = sideways
    a, b = np.radians(fwd), np.radians(out); return np.array([np.sin(b), -np.cos(a) * np.cos(b), np.sin(a) * np.cos(b)])
def pose(P, lab, R, root=(0, 0, 0)):
    """R: part -> world rotation (3x3) of that part. Parts keep their joints joined: each part's pivot lands where its
    parent carries it. root moves the whole robot."""
    W = {}; T = {}
    for p in ORDER:
        par = PARENT[p]; Rw = R.get(p, R.get(par, np.eye(3)) if par else np.eye(3)); W[p] = Rw
        if par is None: T[p] = np.array(root, float) + PIVOT[p]
        else: T[p] = T[par] + W[par] @ (PIVOT[p] - PIVOT[par])
    out = P.copy()
    for p in ORDER:
        m = lab == p; out[m] = (P[m] - PIVOT[p]) @ W[p].T + T[p]
    return out
