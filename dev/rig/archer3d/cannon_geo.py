# Robot Archer v6: where each cannon really joins the arm, measured from the model (2026-12-17).
# - The cannon's axis is the normal of its glowing muzzle disc (a plane fit to the disc's light-blue points). It points
#   ~60 degrees off the forearm (30 degrees out from straight ahead), not straight ahead as v5 assumed: that 25-degree
#   error is what made the cannons look bent against the forearms.
# - Behind the barrel, the collar and blue wrist ring sit on the same axis, ending 0.172 behind the muzzle disc at a
#   point that is exactly the end of the forearm's rod (|x| 0.380, on the elbow-to-wrist line). That point is the wrist:
#   lower down the arm than v5's pivot (|x| 0.400, 3 cm up the cannon), and the hand is collar + ring + cannon (v5 left
#   the collar and ring on the forearm, sticking out at the model's 60 degrees).
import numpy as np
def nl(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
ELBOW = {'L': np.array([-0.304, 0.254, -0.040]), 'R': np.array([0.304, 0.254, -0.040])}
TAPER = 0.172          # muzzle disc to the back of the collar, along the cannon's axis
def measure(P, col):
    x, y, z = P.T; c = col.astype(float); out = {}
    for k, s in (('L', -1), ('R', 1)):
        arm = (x * s > 0.30) & (y > 0.19) & (y < 0.31)
        disc = arm & (c[:, 2] > 200) & (c[:, 1] > 170) & (z > 0.06)
        q = P[disc]; M = q.mean(0); a = np.linalg.svd(q - M, full_matrices=False)[2][2]
        if a[2] < 0: a = -a
        t = (P - M) @ a; r = np.linalg.norm((P - M) - np.outer(t, a), axis=1)
        rod = (x * s < 0.382) & (np.hypot(y - 0.2525, z + 0.039) < 0.0165)   # the forearm's rod runs into the collar
        hand = arm & (x * s > 0.34) & (t > -TAPER - 0.023) & (r < 0.055) & ~rod
        WR = M - TAPER * a
        out[k] = dict(axis=a, muzzle=M, wr=WR, fa_axis=nl(WR - ELBOW[k]), mask=hand,
                      bend=float(np.degrees(np.arccos(a @ nl(WR - ELBOW[k])))))
    return out
def straight_rest(P, g):
    """the model with each hand turned onto its forearm's line about the wrist (for looking at the join)"""
    from rig_a import align
    Q = P.copy()
    for k in 'LR':
        v = g[k]; R = align(v['axis'], v['fa_axis']); m = v['mask']
        Q[m] = (P[m] - v['wr']) @ R.T + v['wr']
    return Q
if __name__ == '__main__':
    P = np.load('P.npy').astype(float); g = measure(P, np.load('col.npy'))
    for k, v in g.items(): print(k, {kk: (np.round(vv, 4).tolist() if isinstance(vv, np.ndarray) and vv.ndim == 1 else vv) for kk, vv in v.items() if kk != 'mask'}, 'n', int(v['mask'].sum()))
