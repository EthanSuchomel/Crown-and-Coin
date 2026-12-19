# fit the fold's settings so the shoulder, wrist, tip and the top of the folded feathers land on Ethan's dots
import numpy as np, json, sys
from scipy.optimize import minimize
import rig_g
from rig_g import *
P = np.load('grif_P.npy').astype(float); lab = np.load('grif_comp.npy'); cnt = np.bincount(lab)
TG = json.loads(sys.argv[1])   # {'SHOULDER': [z, y], ...}
s = 'n'; S = SH[s]; w = wing_w(P, s)
piece = (np.bincount(lab, weights=w, minlength=len(cnt)) / np.maximum(cnt, 1)) >= 0.5
m = np.nonzero(piece[lab])[0]; d = P[m] - S; a, b = d @ WU[s], d @ WV[s]; q = np.stack([-a, b], 1)
f1 = np.array([-(np.array(FOLD1[s]) - S) @ WU[s], (np.array(FOLD1[s]) - S) @ WV[s]])
wr = np.array([-(np.array(WRIST[s]) - S) @ WU[s], (np.array(WRIST[s]) - S) @ WV[s]])
tip = np.array([-(np.array(WINGJ[s]['tip']) - S) @ WU[s], (np.array(WINGJ[s]['tip']) - S) @ WV[s]])
na = (wr - f1) / np.linalg.norm(wr - f1); beyond = (q - wr) @ na
hp = (np.bincount(lab[m], weights=beyond, minlength=len(cnt)) / np.maximum(np.bincount(lab[m], minlength=len(cnt)), 1)) > 0
hand = hp[lab[m]]
def r2(v, deg): t = np.radians(deg); c, s_ = np.cos(t), np.sin(t); return np.stack([c * v[..., 0] - s_ * v[..., 1], s_ * v[..., 0] + c * v[..., 1]], -1)
def mapq(J, qq, hh):
    F1t = np.array([FOLD1['n'][2] + J['dz'], FOLD1['n'][1] + J['dy']]); sc = J['s']; out = np.zeros((len(qq), 2))
    A = ~hh; out[A] = F1t + sc * r2(qq[A] - f1, J['arm_rot'])
    Wt = F1t + sc * r2((wr - f1)[None], J['arm_rot'])[0]
    hd = tip - wr; v = qq[hh] - wr; rr = np.hypot(v[:, 0], v[:, 1]); h0 = np.arctan2(hd[1], hd[0])
    ph = (np.arctan2(v[:, 1], v[:, 0]) - h0 + np.pi) % (2 * np.pi) - np.pi
    BW = 0.11; ctr = (np.floor(ph / BW) + 0.5) * BW; ph2 = ph + (J['K'] - 1) * ctr
    th = h0 + np.radians(J['arm_rot'] + J['hand_rot']) + ph2
    out[hh] = Wt + sc * J['hand_s'] * rr[:, None] * np.stack([np.cos(th), np.sin(th)], 1)
    return out, Wt
# reference points: the shoulder and wrist are the marked joints themselves; the tip is the wing's farthest point
iT = int(np.argmax(-q[:, 0] * 0 + np.hypot(*(q - f1).T)))
sub = np.arange(0, len(m), 7)
names = ['s', 'arm_rot', 'hand_rot', 'K', 'dy', 'dz', 'hand_s']
def unpack(x): return dict(zip(names, x))
def cost(x):
    J = unpack(x); o, Wt = mapq(J, q[sub], hand[sub]); e = 0
    F1t = np.array([FOLD1['n'][2] + J['dz'], FOLD1['n'][1] + J['dy']])
    e += np.sum((F1t - TG['SHOULDER']) ** 2) + np.sum((Wt - TG['WRIST']) ** 2)
    ot, _ = mapq(J, q[[iT]], hand[[iT]]); e += np.sum((ot[0] - TG['TIP']) ** 2)
    hz = o[hand[sub]]; near_ = np.abs(hz[:, 0] - TG['FEATHER TOP'][0]) < 0.02
    if near_.any(): e += (hz[near_, 1].max() - TG['FEATHER TOP'][1]) ** 2
    else: e += 0.05
    e += 0.002 * ((J['s'] - 0.72) ** 2 + (J['hand_s'] - 1) ** 2)
    if not 0.05 < J['K'] < 1: e += 1
    return e
x0 = np.array([rig_g.JF['s'], rig_g.JF['arm_rot'], rig_g.JF['hand_rot'], rig_g.JF['K'], rig_g.JF['dy'], 0.0, 1.0])
best = None
for st in [x0, x0 + [0, 10, -10, 0, 0, 0, 0], x0 + [0, -10, 10, 0, 0.02, 0, 0]]:
    r = minimize(cost, st, method='Nelder-Mead', options=dict(maxiter=3000, xatol=1e-4, fatol=1e-9))
    if best is None or r.fun < best.fun: best = r
J = unpack(best.x); print(json.dumps({k: round(float(v), 4) for k, v in J.items()}), 'err', round(float(np.sqrt(best.fun)), 4))
o, Wt = mapq(J, q[[iT]], hand[[iT]])
print('shoulder', [J['dz'] + FOLD1['n'][2], J['dy'] + FOLD1['n'][1]], 'wrist', Wt.round(3), 'tip', o[0].round(3))
