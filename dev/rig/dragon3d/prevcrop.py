# close-up of the front of model B for chosen frames: python3 prevcrop.py <frames> <S>
import numpy as np, sys, os
os.environ['DRAGON'] = 'B'
import cv2, anim_d as A, grid
from cam import camrot
P = np.load('B_P.npy').astype(float); I = np.load('B_I.npy').reshape(-1, 3); idx = np.load('B_idx.npy'); w0 = np.load('B_w0.npy')
F = A.frames(); ks = [int(v) for v in sys.argv[1].split(',')]; S = int(sys.argv[2]); ims = []
C = camrot(15, 10)
for k in ks:
    W, T = F[k]; Q = A.skin(P, idx, w0, W, T) @ C.T
    # fixed window around the chest: camera-space across 0.05..0.55, up -0.25..0.25 (rows from top)
    m = (Q[:, 2] > 0.02) & (Q[:, 2] < 0.6) & (Q[:, 1] > -0.26) & (Q[:, 1] < 0.3)
    im = grid.gridview(Q, I, np.ones(len(P), bool), '/tmp/a.png', 'side', S=S, step=1.0, tex='B_tex.jpeg', UV='B_UV.npy')
    h, w = im.shape[:2]; c = np.ascontiguousarray(im[:int(h * 0.92), int(w * 0.5):, :3]); cv2.putText(c, str(k), (5, 20), 0, 0.6, (0, 0, 255), 2); ims.append(c)
cv2.imwrite('/tmp/crop.png', cv2.hconcat([cv2.resize(c, (240, 250)) for c in ims]))
