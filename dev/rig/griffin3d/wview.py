import numpy as np, cv2
from rig_g import *
from splat import splat
P = np.load('grif_P.npy').astype(np.float64); idx, w0 = weights(P); np.save('idx.npy', idx); np.save('w0.npy', w0)
PAL = [(200,200,200),(80,200,80),(0,200,255),(180,120,220),(120,60,160),(255,120,0),(0,0,255),(255,200,0),(0,120,255),(40,40,40),(0,160,160),(160,255,160),(255,0,255),(140,0,140),(255,160,255),(0,90,0),(0,255,0),(120,200,0),(90,40,0),(200,120,60),(250,220,180)]
cols = np.array(PAL[:len(ORDER)], float)
c = (cols[idx[:, 0]] * w0[:, None] + cols[idx[:, 1]] * (1 - w0[:, None])).astype(np.uint8)
x = P[:, 0]; nm = x < 0.0; fm = x > 0.0
a = splat(P[nm], c[nm], 'side', S=520); Pf = P[fm].copy(); Pf[:, 0] *= -1; a2 = splat(Pf, c[fm], 'side', S=520); wd = max(a.shape[1], a2.shape[1]); a = np.vstack([np.pad(a, ((0, 0), (0, wd - a.shape[1]), (0, 0)), constant_values=255), np.pad(a2, ((0, 0), (0, wd - a2.shape[1]), (0, 0)), constant_values=255)]); b = splat(P, c, 'front', S=420)
h = max(a.shape[0], b.shape[0]); out = np.hstack([np.pad(a, ((0, h - a.shape[0]), (0, 0), (0, 0)), constant_values=255), np.pad(b, ((0, h - b.shape[0]), (0, 0), (0, 0)), constant_values=255)])
leg = np.full((24 * len(ORDER), 160, 3), 255, np.uint8)
for i, k in enumerate(ORDER): leg[i * 24:i * 24 + 20, :20] = cols[i]; cv2.putText(leg, k, (26, i * 24 + 16), 0, 0.5, (0, 0, 0), 1)
H = max(out.shape[0], leg.shape[0]); out = np.hstack([np.pad(out, ((0, H - out.shape[0]), (0, 0), (0, 0)), constant_values=255), np.pad(leg, ((0, H - leg.shape[0]), (0, 0), (0, 0)), constant_values=255)])
cv2.imwrite('/tmp/w_g.png', out); print(np.bincount(np.where(w0 >= .5, idx[:, 0], idx[:, 1]), minlength=len(ORDER)))
