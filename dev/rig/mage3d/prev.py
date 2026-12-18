import numpy as np, cv2, sys, shutil
from cam import camview
from anim_w import *
shutil.copy('wiz_UV.npy', 'UV.npy'); shutil.copy('wiz_tex.png', 'tex.png')
P = np.load('wiz_P.npy').astype(np.float64); I = np.load('wiz_I.npy'); idx = np.load('idx.npy'); w0 = np.load('w0.npy')
F = frames(); sel = [int(v) for v in sys.argv[1].split(',')]; ims = []
for f in sel:
    W, T = F[f]; Q = skin(P, idx, w0, W, T)
    I3 = I.reshape(-1, 3); L0 = np.stack([np.linalg.norm(P[I3[:, a]] - P[I3[:, b]], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], 1)
    L = np.stack([np.linalg.norm(Q[I3[:, a]] - Q[I3[:, b]], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], 1)
    torn = ((L > 1.8 * L0) & (L - L0 > 0.02)).any(1); Ik = I3[~torn].reshape(I.shape) if I.ndim == 1 else I3[~torn]
    im = camview(Q, Ik.reshape(-1) if I.ndim == 1 else Ik, '/tmp/pv.png', 30, 8, S=int(sys.argv[2]) if len(sys.argv) > 2 else 300, step=0.25); cv2.putText(im, str(f), (10, 30), 0, 1, (0, 0, 255), 2); ims.append(im)
h = max(i.shape[0] for i in ims); w = max(i.shape[1] for i in ims); cols = 6; rows = (len(ims) + cols - 1) // cols
out = np.full((rows * h, cols * w, 3), 255, np.uint8)
for k, im in enumerate(ims): r_, c_ = divmod(k, cols); out[r_ * h:r_ * h + im.shape[0], c_ * w:c_ * w + im.shape[1]] = im
cv2.imwrite('/tmp/prev_w.png', cv2.resize(out, None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA))
