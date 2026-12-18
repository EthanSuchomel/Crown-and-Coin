import numpy as np, cv2, sys
from anim_r import *
from grid import gridview
P = np.load('P.npy').astype(np.float64); I = np.load('I.npy'); idx = np.load('idx.npy'); w0 = np.load('w0.npy')
F = frames()
sel = [int(a) for a in sys.argv[2].split(',')] if len(sys.argv) > 2 else [0, 3, 6, 9, 15, 16, 20, 22]
ims = []
for f in sel:
    W, T = F[f]; Q = skin(P, idx, w0, W, T)
    im = gridview(Q, I, np.ones(len(P), bool), f'/tmp/pv_{f}.png', 'side', S=int(sys.argv[3]) if len(sys.argv) > 3 else 420, step=0.1)
    cv2.putText(im, str(f), (30, 40), 0, 1.0, (0, 0, 0), 2); ims.append(im)
h = max(i.shape[0] for i in ims); w = max(i.shape[1] for i in ims)
cols = 4; rows = (len(ims) + cols - 1) // cols; out = np.full((rows * h, cols * w, 3), 255, np.uint8)
for k, im in enumerate(ims): r, c = divmod(k, cols); out[r * h:r * h + im.shape[0], c * w:c * w + im.shape[1]] = im
cv2.imwrite(sys.argv[1], out)
