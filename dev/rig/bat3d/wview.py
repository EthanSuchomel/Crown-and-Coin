import numpy as np, cv2, sys
from rig_b import *
from splat import splat
nm = sys.argv[1]; P = np.load(nm + '_P.npy').astype(np.float64)
r = Rig(nm); idx, w0 = r.weights(P); np.save(nm + '_idx.npy', idx); np.save(nm + '_w0.npy', w0)
cols = np.array([[200, 200, 200], [0, 220, 255], [60, 60, 255], [0, 0, 150], [255, 120, 60], [160, 40, 0], [60, 200, 60], [0, 110, 0]], float)  # BGR
c = (cols[idx[:, 0]] * w0[:, None] + cols[idx[:, 1]] * (1 - w0[:, None])).astype(np.uint8)
a = splat(P, c, 'front'); b = splat(P, c, 'side')
h = max(a.shape[0], b.shape[0]); out = np.hstack([np.pad(a, ((0, h - a.shape[0]), (0, 0), (0, 0)), constant_values=255), np.pad(b, ((0, h - b.shape[0]), (0, 0), (0, 0)), constant_values=255)])
cv2.imwrite(f'/tmp/w_{nm}.png', cv2.resize(out, None, fx=0.75, fy=0.75, interpolation=cv2.INTER_AREA))
print('body head narm nhand farm fhand nleg fleg', np.bincount(np.where(w0 >= 0.5, idx[:, 0], idx[:, 1]), minlength=8))
