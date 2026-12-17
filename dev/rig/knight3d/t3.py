import numpy as np, sys, subprocess, importlib
import anim_k3 as A
P = np.load('P.npy').astype(np.float64); lab = A.parts(P)
from shield_fix import shield_offsets, shield_dx
P1 = P.copy(); P1[:, 1] += shield_offsets(P, lab); P1[:, 0] += shield_dx(P, lab)
fr = A.frames(P1, lab)
S = lab == 'shield'; H = np.isin(lab, ['haL'])
for i, (Q, W, T) in enumerate(fr):
    print(i, 'shield y %.3f..%.3f z %.3f..%.3f x %.3f..%.3f' % (Q[S,1].min()-A.GROUND, Q[S,1].max()-A.GROUND, Q[S,2].min(), Q[S,2].max(), Q[S,0].min(), Q[S,0].max()),
          'sword min y %.3f' % (Q[H,1].min()-A.GROUND), 'feet min %.4f' % (Q[np.isin(lab,['ftL','ftR']),1].min()-A.GROUND),
          'body z %.3f..%.3f' % (Q[lab=='chest',2].min(), Q[lab=='chest',2].max()))
np.save('/tmp/fr.npy', np.array([f[0] for f in fr], np.float32))
A.save_npz('/home/claude/knight/knight_rig.npz', P, lab, fr)
