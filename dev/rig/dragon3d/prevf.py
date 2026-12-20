import numpy as np, sys, os
os.environ['DRAGON'] = 'C'
import cv2, anim_d as A, grid
from cam import camrot
P = np.load('C_P.npy').astype(float); I = np.load('C_I.npy').reshape(-1, 3); idx = np.load('C_idx.npy'); w0 = np.load('C_w0.npy')
F = A.flight_frames(); ks = [int(v) for v in sys.argv[1].split(',')]; S = int(sys.argv[2]) if len(sys.argv) > 2 else 360; yaw = float(sys.argv[3]) if len(sys.argv) > 3 else 15; ims = []
for k in ks:
    W, T = F[k]; Q = A.skin(P, idx, w0, W, T)
    im = grid.gridview(Q @ camrot(yaw, 10).T, I, np.ones(len(P), bool), '/tmp/a.png', 'side', S=S, step=0.25, tex='C_tex.jpeg', UV='C_UV.npy'); cv2.putText(im, str(k), (5, 20), 0, 0.6, (0, 0, 255), 2); ims.append(im)
h = max(i.shape[0] for i in ims); o = np.full((h, sum(i.shape[1] for i in ims), 3), 255, np.uint8); x = 0
for im in ims: o[:im.shape[0], x:x + im.shape[1]] = im; x += im.shape[1]
cv2.imwrite('/tmp/df.png', o)
