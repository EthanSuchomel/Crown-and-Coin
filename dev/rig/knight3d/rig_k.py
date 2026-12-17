# Robot Knight rig (Ethan's Hi3D model, 2026-12-17), in the model's GLB coords (x across, y up, z = front, +z).
# Rigid: every point belongs to one part, each part turns about its joint (joint lights measured from the texture's blue).
# The model sits 0.018 to -x. Sword in the -x hand (blade +y), tower shield on the +x forearm (face +z).
import numpy as np
CX = -0.018
LX = {'L': -0.080, 'R': 0.047}                       # leg centres (L = -x side = sword side = near the camera)
J = {'neck': (CX, 0.105, -0.017), 'waist': (CX, -0.040, -0.017),
     'shL': (-0.110, 0.030, -0.017), 'elL': (-0.241, 0.040, -0.023), 'wrL': (-0.345, 0.040, -0.023),
     'shR': (0.080, 0.030, -0.017), 'elR': (0.205, 0.040, -0.024), 'wrR': (0.310, 0.040, -0.024),
     'hipL': (LX['L'], -0.115, -0.020), 'knL': (LX['L'], -0.262, -0.022), 'anL': (LX['L'], -0.433, -0.015),
     'hipR': (LX['R'], -0.115, -0.020), 'knR': (LX['R'], -0.262, -0.022), 'anR': (LX['R'], -0.433, -0.015)}
J = {k: np.array(v, float) for k, v in J.items()}
PARENT = {'pelvis': None, 'chest': 'pelvis', 'head': 'chest', 'uaL': 'chest', 'faL': 'uaL', 'haL': 'faL',
          'uaR': 'chest', 'faR': 'uaR', 'shield': 'chest', 'thL': 'pelvis', 'shinL': 'thL', 'ftL': 'shinL', 'thR': 'pelvis', 'shinR': 'thR', 'ftR': 'shinR'}
PIVOT = {'pelvis': J['waist'], 'chest': J['waist'], 'head': J['neck'], 'uaL': J['shL'], 'faL': J['elL'], 'haL': J['wrL'],
         'uaR': J['shR'], 'faR': J['elR'], 'shield': np.array([0.349, -0.027, 0.021]), 'thL': J['hipL'], 'shinL': J['knL'], 'ftL': J['anL'], 'thR': J['hipR'], 'shinR': J['knR'], 'ftR': J['anR']}
ORDER = ['pelvis', 'chest', 'head', 'uaL', 'faL', 'haL', 'uaR', 'faR', 'shield', 'thL', 'shinL', 'ftL', 'thR', 'shinR', 'ftR']
NAMES = ORDER
def parts(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; dx = x - CX; lab = np.full(len(P), 'chest', object)
    lab[y < -0.040] = 'pelvis'
    for k, s in (('L', -1), ('R', 1)):
        leg = (y < -0.115) & (np.abs(x - LX[k]) < 0.085) & (dx * s > 0)
        lab[leg & (y >= -0.262)] = 'th' + k
        lab[leg & (y < -0.262) & (y >= -0.440)] = 'shin' + k
        lab[leg & (y < -0.440)] = 'ft' + k
    lab[(y > 0.105) & (np.abs(dx) < 0.085)] = 'head'
    # arms: out from the shoulder joint (|dx| > 0.092); sword side has a wrist, shield side's forearm carries hand + shield
    arm = np.abs(dx) > 0.092
    L = arm & (dx < 0) & ((y > -0.03) | (x < -0.338)); R = arm & (dx > 0) & ((y > -0.03) | (x > 0.24))   # not the hip armour below the arms
    lab[L & (x > -0.223)] = 'uaL'; lab[L & (x <= -0.223) & (x > -0.338)] = 'faL'; lab[L & (x <= -0.338)] = 'haL'
    lab[R & (x < 0.187)] = 'uaR'; lab[R & (x >= 0.187)] = 'faR'
    # v2 (Ethan: march and hold the sword behind the shield): the shield panel is its own piece, placed in front of him;
    # the hand on its grip (behind the panel) stays with the forearm
    hand = (z < -0.021) & (y > -0.02) & (y < 0.10)
    lab[(lab == 'faR') & (x > 0.245) & ~hand] = 'shield'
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
    """rotation taking direction a0 to a1 and (as near as possible) b0 to b1"""
    def basis(a, b):
        a = nl(a); b = nl(np.asarray(b, float) - (np.asarray(b, float) @ a) * a); return np.stack([a, b, np.cross(a, b)], 1)
    return basis(a1, b1) @ basis(a0, b0).T
def pose(P, lab, R, root=(0, 0, 0), OFF=None):
    """OFF: part -> its pivot's place in its parent's frame (from the parent's pivot), when not where the model has it"""
    W = {}; T = {}; OFF = OFF or {}
    for p in ORDER:
        par = PARENT[p]; Rw = R.get(p, W[par] if par else np.eye(3)); W[p] = Rw
        T[p] = (np.array(root, float) + PIVOT[p]) if par is None else T[par] + W[par] @ OFF.get(p, PIVOT[p] - PIVOT[par])
    out = P.copy()
    for p in ORDER:
        m = lab == p; out[m] = (P[m] - PIVOT[p]) @ W[p].T + T[p]
    return out, W, T
