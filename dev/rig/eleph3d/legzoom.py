import numpy as np, cv2, sys
from anim_e import *
from grid import gridview
P = np.load('P.npy').astype(np.float64); I = np.load('I.npy'); idx = np.load('idx.npy'); w0 = np.load('w0.npy')
F = frames(); ims = []
for f in [int(a) for a in sys.argv[2].split(',')]:
    W, T = F[f]; Q = skin(P, idx, w0, W, T)
    m = Q[:, 1] < 0.12
    im = gridview(Q, I, m, '/tmp/lz.png', 'side', S=800, step=0.1); cv2.putText(im, str(f), (30, 60), 0, 1.2, (0, 0, 0), 2); ims.append(im)
h = max(i.shape[0] for i in ims); w = max(i.shape[1] for i in ims); cols = 2; rows = (len(ims) + 1) // 2
out = np.full((rows * h, cols * w, 3), 255, np.uint8)
for k, im in enumerate(ims): r, c = divmod(k, cols); out[r * h:r * h + im.shape[0], c * w:c * w + im.shape[1]] = im
cv2.imwrite(sys.argv[1], out)
