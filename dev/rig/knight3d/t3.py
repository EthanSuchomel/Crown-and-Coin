import numpy as np, sys, subprocess, importlib
import anim_k3 as A
P = np.load('P.npy').astype(np.float64); lab = A.parts(P)
from shield_fix import shield_offsets, shield_dx
P1 = P.copy(); P1[:, 1] += shield_offsets(P, lab); P1[:, 0] += shield_dx(P, lab)
fr = A.frames(P1, lab)
S = lab == 'shield'; H = np.isin(lab, ['haL'])
for i, (Q, W, T) in enumerate(fr):
    fa = W['faL'] @ np.array([-1.0,0,0]); bl = W['haL'] @ np.array([0,1.0,0]); ang = np.degrees(np.arccos(np.clip(fa@bl,-1,1)))
    print(i, 'wrist %.0f' % ang, 'shield y %.3f..%.3f z %.3f..%.3f x %.3f..%.3f' % (Q[S,1].min()-A.GROUND, Q[S,1].max()-A.GROUND, Q[S,2].min(), Q[S,2].max(), Q[S,0].min(), Q[S,0].max()),
          'sword min y %.3f' % (Q[H,1].min()-A.GROUND), 'feet min %.4f' % (Q[np.isin(lab,['ftL','ftR']),1].min()-A.GROUND),
          'body z %.3f..%.3f' % (Q[lab=='chest',2].min(), Q[lab=='chest',2].max()))
np.save('/tmp/fr.npy', np.array([f[0] for f in fr], np.float32))
cc, cs = A.card_track(lab, fr); print('card size', cs, 'centre f0', cc[0])
A.save_npz('/home/claude/knight/knight_rig.npz', P, lab, fr, extra={'card_c': cc, 'card_size': cs, 'hide': np.array([list(A.ORDER).index('shield')]), 'hide_to': np.array(list(A.ORDER).index('faR'))})
n = np.array([-np.cos(np.radians(12)), 0, np.sin(np.radians(12))])
for i, (Q, W, T) in enumerate(fr):
    c = cc[i]; dist = lambda m: (Q[m] - c) @ n
    far = np.isin(lab, ['faR', 'uaR']); near = np.isin(lab, ['faL', 'haL', 'uaL'])
    vis = lambda m: m & (np.abs((Q - c) @ np.array([n[2], 0, -n[0]])) < cs[0] / 2) & (np.abs(Q[:, 1] - c[1]) < cs[1] / 2)   # within the card's outline on screen
    fv = vis(far); nv = vis(near); lg = vis(np.isin(lab, ['thL','shinL','ftL','thR','shinR','ftR']))
    print(i, 'far arm max %.3f' % (dist(fv).max() if fv.any() else -9), 'near arm min %.3f' % (dist(nv).min() if nv.any() else 9),
          'legs in front max %.3f' % (dist(lg).max() if lg.any() else -9))
