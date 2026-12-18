import numpy as np, cv2
from rig_n import *
from splat import splat
P = np.load('mino_P.npy').astype(np.float64); idx, w0 = weights(P); np.save('idx.npy', idx); np.save('w0.npy', w0)
cols = np.array([[200, 200, 200], [60, 200, 60], [0, 220, 255], [60, 60, 255], [255, 120, 60], [200, 0, 200], [120, 0, 120], [255, 255, 0], [160, 160, 0], [80, 80, 0], [0, 128, 255], [255, 0, 128], [0, 255, 128], [128, 255, 255], [255, 128, 255]], float)
c = (cols[idx[:, 0]] * w0[:, None] + cols[idx[:, 1]] * (1 - w0[:, None])).astype(np.uint8)
a = splat(P, c, 'front', S=700); b = splat(P, c, 'side', S=700)
h = max(a.shape[0], b.shape[0]); out = np.hstack([np.pad(a, ((0, h - a.shape[0]), (0, 0), (0, 0)), constant_values=255), np.pad(b, ((0, h - b.shape[0]), (0, 0), (0, 0)), constant_values=255)])
cv2.imwrite('/tmp/w_n.png', cv2.resize(out, None, fx=0.6, fy=0.6)); print(np.bincount(np.where(w0 >= .5, idx[:, 0], idx[:, 1]), minlength=10))
