import numpy as np, cv2, sys
from cam import *
from anim_b import *
nm = sys.argv[1]; use(nm); P = np.load(nm + '_P.npy').astype(np.float64); I = np.load(nm + '_I.npy')
idx = np.load(nm + '_idx.npy'); w0 = np.load(nm + '_w0.npy')
A = Anim(nm); F = getattr(A, sys.argv[3] if len(sys.argv) > 3 else "frames")()
sel = [int(v) for v in sys.argv[2].split(',')]
ims = []; yaw, pitch = int(__import__('os').environ.get('YAW', 32)), int(__import__('os').environ.get('PITCH', 20))
for f in sel:
    W, T = F[f]; Q = A.r.skin(P, idx, w0, W, T)
    im = camview(Q, I, '/tmp/pv.png', yaw, pitch, S=int(sys.argv[4]) if len(sys.argv) > 4 else 380, step=0.1); cv2.putText(im, str(f), (20, 40), 0, 1, (0, 0, 0), 2); ims.append(im)
h = max(i.shape[0] for i in ims); w = max(i.shape[1] for i in ims); cols = 4; rows = (len(ims) + cols - 1) // cols
out = np.full((rows * h, cols * w, 3), 255, np.uint8)
for k, im in enumerate(ims): r_, c_ = divmod(k, cols); out[r_ * h:r_ * h + im.shape[0], c_ * w:c_ * w + im.shape[1]] = im
cv2.imwrite(f'/tmp/prev_{nm}.png', cv2.resize(out, None, fx=0.7, fy=0.7, interpolation=cv2.INTER_AREA))
